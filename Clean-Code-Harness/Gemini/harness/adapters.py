import json
from pathlib import Path
import re
import shlex
import sys

from harness.gates import check_path_write_boundary, run_read_only_gates
from harness.state import (
    HarnessError,
    ProjectContext,
    compute_tree_fingerprint,
    load_state,
    resolve_project,
    run_git,
    state_path,
)

PRE_COMMIT_MARKER = "# clean-code-harness-pre-commit"
FILE_EDIT_TOOLS = frozenset({
    "edit_file",
    "write_file",
    "write_to_file",
    "replace_file_content",
    "multi_replace_file_content",
})
SHELL_TOOLS = frozenset({"run_command", "bash", "execute_command", "shell"})
HUMAN_ONLY_COMMANDS = frozenset({"approve", "reset", "new-session"})
PAUSE_STATUSES = frozenset({"HANDOFF_REQUIRED", "APPROVAL_REQUIRED", "ESCALATED"})
PATH_INPUT_KEYS = ("Path", "path", "TargetFile", "target_file", "file_path", "filePath")
CMD_INPUT_KEYS = ("CommandLine", "command_line", "command", "cmd")
COMMIT_VALUE_FLAGS = frozenset({
    "-m", "-F", "-C", "-c", "-t",
    "--message", "--file", "--reuse-message", "--reedit-message", "--template", "--author", "--date",
})
HARNESS_VALUE_FLAGS = frozenset({"--project", "--repo", "--prompt-dir", "--stage", "--session-id"})
PRE_PROMPT_PREFIX_RE = re.compile(r"^!harness(?:\s|$)", re.I)


def install_pre_commit_hook(git_dir: Path) -> Path:
    hook_path = git_dir / "hooks" / "pre-commit"
    if hook_path.exists():
        content = hook_path.read_text(encoding="utf-8", errors="replace")
        if PRE_COMMIT_MARKER not in content:
            raise HarnessError(f"R-006: refusing to overwrite unrecognized existing hook: {hook_path}")
    hook_path.parent.mkdir(parents=True, exist_ok=True)
    package_root = Path(__file__).resolve().parents[1].as_posix()
    py_exe = Path(sys.executable).resolve().as_posix()
    shim = (
        f"#!{py_exe}\n"
        f"{PRE_COMMIT_MARKER}\n"
        "import sys\n"
        f"sys.path.insert(0, {package_root!r})\n"
        "from harness.cli import main\n"
        "raise SystemExit(main(['pre-commit', *sys.argv[1:]]))\n"
    )
    hook_path.write_text(shim, encoding="utf-8", newline="\n")
    try:
        hook_path.chmod(0o755)
    except OSError:
        pass
    return hook_path


def _find_project_for_path(repo_root: Path, rel_path: str) -> Path | None:
    cur = (repo_root / rel_path).parent
    while True:
        if (cur / ".harness" / "state.json").is_file():
            return cur
        if cur == repo_root or cur.parent == cur:
            return None
        cur = cur.parent


def run_pre_commit_dispatch(cwd: Path) -> int:
    repo_root = Path(run_git(cwd, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
    staged = [p.strip() for p in run_git(repo_root, "-c", "core.quotepath=false", "diff", "--cached", "--name-only").stdout.splitlines() if p.strip()]
    if not staged:
        return 0
    buckets = {_find_project_for_path(repo_root, rel) for rel in staged}
    armed: dict[Path, dict] = {}
    for proj in buckets:
        if proj is None:
            continue
        state = load_state(proj)
        if state.get("status") != "IDLE" and state.get("active_stage"):
            armed[proj] = state
    if not armed:
        return 0
    if len(buckets) > 1:
        print("R-006: refusing mixed commit spanning multiple projects while armed", file=sys.stderr)
        return 1
    proj, state = next(iter(armed.items()))
    ctx = resolve_project(str(proj), state.get("prompt_dir"))
    violations, warnings, _, _ = run_read_only_gates(ctx, state["active_stage"], state)
    for warning in warnings:
        print(warning, file=sys.stderr)
    for err in violations:
        print(err, file=sys.stderr)
    return 1 if violations else 0


def _read_stdin_json() -> dict:
    raw = sys.stdin.read().strip()
    if not raw:
        return {}
    try:
        loaded = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    return loaded if isinstance(loaded, dict) else {}


def _resolve_edit_target(ctx: ProjectContext, raw_path: str) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path.resolve()
    norm = raw_path.replace("\\", "/")
    if ctx.project_rel and norm.startswith(ctx.project_rel_prefix):
        return (ctx.repo_root / norm).resolve()
    if ctx.project_rel and not (ctx.project_root / norm).exists():
        top = norm.split("/", 1)[0]
        if (ctx.repo_root / norm).exists() or (top != ctx.project_root.name and (ctx.repo_root / top).is_dir()):
            return (ctx.repo_root / norm).resolve()
    return (ctx.project_root / norm).resolve()


def _check_file_edit_tool(ctx: ProjectContext, tool_input: dict) -> dict:
    state = load_state(ctx.project_root)
    if state["status"] == "IDLE" or not state.get("active_stage"):
        return {"decision": "allow"}
    raw_path = next((str(tool_input[k]) for k in PATH_INPUT_KEYS if tool_input.get(k)), "")
    if not raw_path:
        return {"decision": "allow"}
    target = _resolve_edit_target(ctx, raw_path)
    try:
        rel = target.relative_to(ctx.project_root).as_posix()
    except ValueError:
        scope_name = ctx.project_rel or ctx.project_root.name
        return {"decision": "deny", "reason": f"R-007: edit target outside active project ({scope_name}): {raw_path}"}
    err = check_path_write_boundary(ctx, state["active_stage"], bool(state.get("close_out")), rel)
    return {"decision": "deny", "reason": err} if err else {"decision": "allow"}


def _split_shell_segments(cmd: str) -> list[list[str]]:
    segments: list[list[str]] = []
    for part in re.split(r"(?:&&|\|\||[;|\n])", cmd):
        stripped = part.strip()
        if not stripped:
            continue
        try:
            tokens = shlex.split(stripped, posix=True)
        except ValueError:
            tokens = stripped.split()
        if tokens:
            segments.append(tokens)
    return segments


def _short_flag_has_n(tok: str) -> bool:
    for ch in tok[1:]:
        if ch == "n":
            return True
        if ch in "mFCctuS":
            return False
    return False


def _check_git_bypass_segment(tokens: list[str]) -> str | None:
    git_idx = next((i for i, tok in enumerate(tokens) if Path(tok).stem.lower() == "git"), None)
    if git_idx is None:
        return None
    rest = tokens[git_idx + 1 :]
    if any("core.hookspath" in tok.lower() for tok in rest):
        return "R-006: git core.hooksPath override is blocked"
    if "commit" not in rest:
        return None
    skip_next = False
    for tok in rest[rest.index("commit") + 1 :]:
        if skip_next:
            skip_next = False
            continue
        if tok == "--":
            break
        if tok == "--no-verify":
            return "R-006: git commit --no-verify is blocked"
        if tok in COMMIT_VALUE_FLAGS:
            skip_next = True
            continue
        if tok.startswith("-") and not tok.startswith("--") and _short_flag_has_n(tok):
            return "R-006: git commit -n/--no-verify is blocked"
    return None


def _extract_harness_subcommand(tokens: list[str], start: int = 0) -> str | None:
    idx = start
    while idx < len(tokens):
        tok = tokens[idx]
        if tok in HARNESS_VALUE_FLAGS:
            idx += 2
            continue
        if tok.startswith("-"):
            idx += 1
            continue
        return tok
    return None


def _terminate_error(message: str) -> dict:
    return {"terminationBehavior": "terminate", "errorMessage": {"userMessage": message}}


def _check_human_only_segment(tokens: list[str]) -> str | None:
    idx = next(
        (i + 2 for i in range(len(tokens) - 1) if tokens[i] == "-m" and tokens[i + 1] in ("harness", "harness.cli")),
        None,
    )
    if idx is None:
        idx = next((i + 1 for i, tok in enumerate(tokens) if Path(tok).stem.lower() == "harness"), None)
    if idx is None:
        return None
    subcmd = _extract_harness_subcommand(tokens, idx)
    if subcmd in HUMAN_ONLY_COMMANDS:
        return f"R-009: human-only command '{subcmd}' is blocked in agent tool calls"
    return None


def _check_shell_tool(tool_input: dict) -> dict:
    cmd = next((str(tool_input[k]) for k in CMD_INPUT_KEYS if tool_input.get(k)), "")
    if not cmd:
        return {"decision": "allow"}
    for tokens in _split_shell_segments(cmd):
        hit = _check_git_bypass_segment(tokens) or _check_human_only_segment(tokens)
        if hit:
            return {"decision": "deny", "reason": hit}
    return {"decision": "allow"}


def _handle_pre_tool(ctx: ProjectContext, payload: dict) -> dict:
    tool_name = str(payload.get("tool_name") or payload.get("toolName") or payload.get("tool") or "").strip().lower()
    tool_input = payload.get("tool_input") or payload.get("toolInput") or payload.get("input") or {}
    if not isinstance(tool_input, dict):
        tool_input = {}
    if tool_name in FILE_EDIT_TOOLS:
        return _check_file_edit_tool(ctx, tool_input)
    if tool_name in SHELL_TOOLS:
        return _check_shell_tool(tool_input)
    return {"decision": "allow"}


def _format_pause_banner(state: dict, fallback: str = "") -> str:
    status = state.get("status", "PAUSED")
    stage = state.get("active_stage") or "-"
    target = state.get("target_id") or "-"
    detail = state.get("last_error") or fallback or status
    return f"{status} (stage={stage}, target={target}): {detail}"


def _handle_session_start(ctx: ProjectContext, payload: dict, new_session_fn) -> dict:
    source = str(payload.get("source") or payload.get("reason") or "").lower()
    if source in ("resume", "compact") or payload.get("isResume") or payload.get("isCompacted"):
        return {}
    if state_path(ctx.project_root).is_file():
        session_id = payload.get("session_id") or payload.get("sessionId") or payload.get("conversationId")
        new_session_fn(ctx, session_id)
    return {}


def _handle_post_invocation(ctx: ProjectContext) -> dict:
    state = load_state(ctx.project_root)
    if state["status"] in PAUSE_STATUSES:
        return _terminate_error(_format_pause_banner(state))
    return {}


def _handle_pre_prompt(ctx: ProjectContext, payload: dict, run_cli_fn) -> dict:
    inv_num = payload["invocationNum"] if "invocationNum" in payload else payload.get("invocation_num", 0)
    if inv_num != 0:
        return {}
    raw_input = str(payload.get("lastUserInput") or payload.get("last_user_input") or "").strip()
    if not PRE_PROMPT_PREFIX_RE.match(raw_input):
        return {}
    try:
        tokens = shlex.split(raw_input, posix=True)[1:]
    except ValueError as exc:
        return _terminate_error(f"R-009: invalid !harness command syntax: {exc}")
    subcmd = _extract_harness_subcommand(tokens)
    if subcmd not in HUMAN_ONLY_COMMANDS:
        allowed = ", ".join(sorted(HUMAN_ONLY_COMMANDS))
        return _terminate_error(f"R-009: !harness accepts only {allowed} (got '{subcmd or ''}')")
    rc, output = run_cli_fn(ctx, tokens)
    if rc != 0:
        return _terminate_error(output or f"R-009: !harness {subcmd} failed (exit {rc})")
    return {"terminationBehavior": "terminate", "systemMessage": {"systemMessage": output or f"Completed !harness {subcmd}"}}


def _handle_stop(ctx: ProjectContext, payload: dict, run_check_fn) -> dict:
    term_reason = str(payload.get("terminationReason") or payload.get("termination_reason") or "")
    if term_reason and term_reason != "NO_TOOL_CALL":
        return {"decision": "allow"}
    before = load_state(ctx.project_root)
    if before["status"] == "IDLE" or not before.get("active_stage"):
        return {"decision": "allow"}
    if before["status"] in PAUSE_STATUSES:
        return {"decision": "allow", "reason": _format_pause_banner(before)}
    prev_fp = before.get("tree_fingerprint", "")
    curr_fp = compute_tree_fingerprint(ctx)
    rc, err_out = run_check_fn(ctx)
    after = load_state(ctx.project_root)
    if rc == 2 or after["status"] in PAUSE_STATUSES:
        return {"decision": "allow", "reason": _format_pause_banner(after, err_out)}
    if rc == 0:
        return {"decision": "allow"}
    if curr_fp == prev_fp:
        stage = after.get("active_stage") or "-"
        target = after.get("target_id") or "-"
        return {"decision": "allow", "reason": f"{after['status']} (stage={stage}, target={target}, unchanged tree): {err_out}"}
    strikes = after.get("consecutive_failures", 0)
    target = after.get("target_id") or "-"
    return {"decision": "continue", "reason": f"Strike {strikes}/3 ({target}): {err_out}"}


def run_hook_event(ctx: ProjectContext, event: str, run_check_fn, new_session_fn, run_cli_fn) -> int:
    payload = _read_stdin_json()
    if event == "pre-tool":
        result = _handle_pre_tool(ctx, payload)
    elif event == "pre-prompt":
        result = _handle_pre_prompt(ctx, payload, run_cli_fn)
    elif event == "session-start":
        result = _handle_session_start(ctx, payload, new_session_fn)
    elif event == "post-invocation":
        result = _handle_post_invocation(ctx)
    else:
        result = _handle_stop(ctx, payload, run_check_fn)
    print(json.dumps(result))
    return 0
