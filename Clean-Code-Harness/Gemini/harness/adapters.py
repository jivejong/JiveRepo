from pathlib import Path
import sys

from harness.state import HarnessError

PRE_COMMIT_MARKER = "# clean-code-harness-pre-commit"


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
        "#!/bin/sh\n"
        f"{PRE_COMMIT_MARKER}\n"
        f'PYTHONPATH="{package_root}${{PYTHONPATH:+:$PYTHONPATH}}" exec "{py_exe}" -m harness pre-commit "$@"\n'
    )
    hook_path.write_text(shim, encoding="utf-8", newline="\n")
    try:
        hook_path.chmod(0o755)
    except OSError:
        pass
    return hook_path
