import fnmatch
import re
import shlex
from datetime import date
from pathlib import PureWindowsPath
from typing import NamedTuple

LOG_PATH = "docs/ENGINEERING_LOG.md"
KICKOFF_DOCS = ("docs/KICKOFF/DESIGN.md", "docs/KICKOFF/PLAN.md")
ALWAYS_PROTECTED = ("docs/KICKOFF/BRAINSTORM.md", "docs/KICKOFF/HANDOFF.md")
PLAN_CHANGING_TYPES = ("PLAN_CHANGE", "DEVIATION", "SPIKE")

SOURCE_EXTENSIONS = (
    ".py", ".js", ".jsx", ".ts", ".tsx", ".cs", ".razor", ".java", ".go", ".rs", ".sh", ".rb", ".php",
    ".kt", ".swift", ".c", ".h", ".cpp", ".hpp", ".m", ".scala", ".ps1",
)
EXCLUDED_DIRECTORIES = {"node_modules", "vendor", "bin", "obj", "dist", "build", "target", ".git", ".harness", "docs"}
TEST_DIRECTORIES = {"tests", "test", "__tests__"}
TEST_DIRECTORY_SUFFIXES = (".Tests", ".Test")
TEST_NAME_GLOBS = ("test_*", "*_test.*", "*Tests.*", "*Test.*", "*.spec.*", "*.test.*")
RATIO_LIMIT = 0.35
RATIO_FAILING_STAGES = ("4", "6b")

FIELDS = ("Date", "Stage", "Type", "What", "Why", "Basis", "Evidence", "Traces", "Status")
ENUM_FIELDS = ("Stage", "Type", "Basis")
PROPOSAL_STATUSES = ("open", "accepted", "rejected")
PLACEHOLDERS = {"", "tbd", "todo", "n/a", "none", "-", "...", "…"}
ENTRY_HEADING = re.compile(r"^## (L-\d{3}) ")
FIELD_LINE = re.compile(rf"^({'|'.join(FIELDS)}):\s*(.*?)\s*$")
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
CODE_SPAN = re.compile(r"`[^`]*`")
SENTENCE_END = re.compile(r"""[.!?](?=\s+[A-Z0-9"'`(]|\s*$)""")
TRACE_ID = re.compile(r"\b(?:R|RD|D|SP|S|L)-\d{3}\b")


class Schema(NamedTuple):
    header_prefixes: list
    allowed: dict  # field name -> allowed values


class Entry(NamedTuple):
    id: str
    fields: dict


class ReviewStage(NamedTuple):
    rule: str
    folder: str
    close_out_paths: tuple


REVIEW_STAGES = {
    "5a": ReviewStage("TR1", "docs/trim", (LOG_PATH, "docs/CLOSE-OUT.md", "README.md")),
    "6a": ReviewStage("FR1", "docs/followup", (LOG_PATH, "docs/CLOSE-OUT.md")),
}


def _within(path, folder):
    return path == folder or path.startswith(folder + "/")


def _protected_in_stage(stage, log_gained_entry):
    if stage == "4":
        return ("SPEC.md",) + (() if log_gained_entry else KICKOFF_DOCS)
    if stage == "5b":
        return ("SPEC.md",) + KICKOFF_DOCS
    return ()


def _writable_in_review(review, close_out, path):
    return _within(path, review.folder) or (close_out and path in review.close_out_paths)


def boundary(stage, close_out, rel_paths, log_gained_entry, prompts_rel):
    """One `RULE path: message` line per project-relative path outside the stage's write boundary (DC-05)."""
    protected = ALWAYS_PROTECTED + _protected_in_stage(stage, log_gained_entry)
    review = REVIEW_STAGES.get(stage)
    violations = []
    for path in rel_paths:
        if _within(path, ".harness"):
            continue
        if path in protected or (prompts_rel and _within(path, prompts_rel)):
            rule = "BOUNDARY"
        elif review and not _writable_in_review(review, close_out, path):
            rule = review.rule
        else:
            continue
        violations.append(f"{rule} {path}: not writable in Stage {stage}")
    return violations


def classify(path, harness_rel):
    """"test", "impl", or None for a file that the B12 count skips (DC-07)."""
    *directories, name = path.split("/")
    skipped = (
        not name.endswith(SOURCE_EXTENSIONS)
        or EXCLUDED_DIRECTORIES.intersection(directories)
        or (harness_rel and _within(path, harness_rel))
    )
    if skipped:
        return None
    in_test_directory = any(d in TEST_DIRECTORIES or d.endswith(TEST_DIRECTORY_SUFFIXES) for d in directories)
    if in_test_directory or any(fnmatch.fnmatchcase(name, glob) for glob in TEST_NAME_GLOBS):
        return "test"
    return "impl"


def _b12_deviation(log_text):
    return any(
        entry.fields.get("Type") == "DEVIATION"
        and entry.fields.get("Status") == "active"
        and re.search(r"\bB12\b", entry.fields.get("What", "") + " " + entry.fields.get("Why", ""))
        for entry in parse_log(log_text or "")[1]
    )


def ratio_findings(stage, test_lines, impl_lines, log_text):
    """(violations, warnings) of the B12 ratio gate (R-003)."""
    exceeded = test_lines > 0 if impl_lines == 0 else test_lines / impl_lines > RATIO_LIMIT
    if not exceeded:
        return [], []
    percent = f"{100 * test_lines / impl_lines:.1f}%" if impl_lines else "n/a"
    line = f"B12 ratio: {test_lines} test / {impl_lines} impl = {percent}"
    if stage in RATIO_FAILING_STAGES and not _b12_deviation(log_text):
        return [line], []
    return [], ["WARN " + line]


def gained_entry(log_text, head_log_text):
    """True when the log holds a PLAN_CHANGE, DEVIATION, or SPIKE entry that the HEAD log lacks (DC-05)."""
    head_ids = {entry.id for entry in parse_log(head_log_text or "")[1]}
    return any(
        entry.fields.get("Type") in PLAN_CHANGING_TYPES and entry.id not in head_ids
        for entry in parse_log(log_text or "")[1]
    )


def _block(text, tag):
    match = re.search(rf"<{tag}>(.*?)</{tag}>", text, re.S)
    if not match:
        raise SystemExit(f"LOG-SCHEMA <{tag}>: cannot parse")
    return match.group(1)


def parse_schema(standard_text):
    header = _block(standard_text, "header_schema")
    prefixes = [line.split("{")[0] for line in header.splitlines() if line.strip()]
    entry = _block(standard_text, "entry_schema")
    allowed = {}
    for name in ENUM_FIELDS:
        match = re.search(rf"^{name}: \{{(.*)\}}\s*$", entry, re.M)
        if not match:
            raise SystemExit(f"LOG-SCHEMA {name}: cannot parse")
        allowed[name] = [item.strip() for item in re.split(r",|\bor\b", match.group(1)) if item.strip()]
    return Schema(prefixes, allowed)


def parse_log(text):
    header, entries = [], []
    for line in text.splitlines():
        heading = ENTRY_HEADING.match(line)
        field = FIELD_LINE.match(line)
        if heading:
            entries.append(Entry(heading.group(1), {}))
        elif entries and field:
            entries[-1].fields[field.group(1)] = field.group(2)
        elif not entries and line.strip():
            header.append(line)
    return header, entries


def trace_ids(spec, derived, design, plan):
    """Every ID a log entry may trace to; each argument is a file's text or None when absent."""
    ids = set(re.findall(r'\bid="([^"]+)"', spec or ""))
    if spec is None:
        ids |= set(re.findall(r"^\|\s*(RD-\d{3})", derived or "", re.M))
    ids |= set(re.findall(r"^### ((?:D|SP)-\d{3})\b", design or "", re.M))
    ids |= set(re.findall(r"^(?:\|\s*|##\s+)(S-\d{3})\b", plan or "", re.M))
    return ids


def _rule_3(schema, fields):
    problems = [f"missing {name}" for name in FIELDS if name not in fields]
    for name in ENUM_FIELDS:
        if name in fields and fields[name] not in schema.allowed[name]:
            problems.append(f"{name} {fields[name]!r} is not allowed")
    status = fields.get("Status", "")
    if fields.get("Type") == "PROPOSAL":
        status_ok = status in PROPOSAL_STATUSES
    else:
        status_ok = re.fullmatch(r"active|superseded by L-\d{3}", status)
    if "Status" in fields and not status_ok:
        problems.append(f"Status {status!r} is not valid for Type {fields.get('Type')}")
    return ["; ".join(problems)] if problems else []


def _rule_5(fields):
    speculative = fields.get("Basis") == "SPECULATIVE" and fields.get("Type") != "PROPOSAL"
    return ["SPECULATIVE is allowed only on PROPOSAL"] if speculative else []


def _rule_6(fields):
    if "Evidence" not in fields:
        return []
    evidence = fields["Evidence"].strip()
    placeholder = evidence.lower() in PLACEHOLDERS or re.fullmatch(r"\{.*\}", evidence)
    return ["Evidence is empty or a placeholder"] if placeholder else []


def _rule_7(fields):
    long_fields = [
        name for name, value in fields.items()
        if len(SENTENCE_END.findall(CODE_SPAN.sub("", value))) > 2
    ]
    return [f"{', '.join(long_fields)} run past two sentences"] if long_fields else []


def _rule_9(known_ids, index, fields):
    traces = fields.get("Traces", "").strip()
    if traces.lower() == "none":
        return [] if index == 0 and fields.get("Type") == "CLOSE" else ['"none" is valid only on a first CLOSE entry']
    unresolved = [trace for trace in TRACE_ID.findall(traces) if trace not in known_ids]
    return [f"unresolved {', '.join(unresolved)}"] if unresolved else []


def _parse_date(text):
    try:
        return date.fromisoformat(text) if ISO_DATE.fullmatch(text) else None
    except ValueError:
        return None


def _rule_4(entries):
    problems, previous = [], None
    for entry in entries:
        text = entry.fields.get("Date", "")
        when = _parse_date(text)
        if when is None:
            problems.append((4, entry.id, f"{text!r} is not an ISO date"))
        elif previous and when < previous:
            problems.append((4, entry.id, f"{text} is earlier than the previous entry"))
        previous = when or previous
    return problems


def _rule_2(entries):
    problems, previous = [], 0
    for entry in entries:
        number = int(entry.id[2:])
        if number != previous + 1:
            problems.append((2, entry.id, f"expected L-{previous + 1:03d} here"))
        previous = number
    return problems


def _rule_8(entries, head_entries):
    now = {entry.id: entry.fields for entry in entries}
    problems = []
    for head in head_entries:
        if head.id not in now:
            problems.append((8, head.id, "entry removed since HEAD"))
            continue
        edited = [name for name in FIELDS if name != "Status" and head.fields.get(name) != now[head.id].get(name)]
        if edited:
            problems.append((8, head.id, f"{', '.join(edited)} edited since HEAD"))
    return problems


def lint_log(schema, log_text, head_log_text, known_ids):
    """Rules 1 to 9 of the log standard as `LOG-<n> <subject>: <message>` lines (DC-04)."""
    header, entries = parse_log(log_text)
    known_ids = known_ids | {entry.id for entry in entries}
    problems = [
        (1, "header", f'no line starts with "{prefix}"')
        for prefix in schema.header_prefixes
        if not any(line.startswith(prefix) for line in header)
    ]
    problems += _rule_2(entries) + _rule_4(entries)
    for index, entry in enumerate(entries):
        fields = entry.fields
        by_rule = {
            3: _rule_3(schema, fields), 5: _rule_5(fields), 6: _rule_6(fields),
            7: _rule_7(fields), 9: _rule_9(known_ids, index, fields),
        }
        problems += [(rule, entry.id, message) for rule, messages in by_rule.items() for message in messages]
    if head_log_text is not None:
        problems += _rule_8(entries, parse_log(head_log_text)[1])
    return [f"LOG-{rule} {subject}: {message}" for rule, subject, message in sorted(problems, key=lambda p: p[0])]


HUMAN_ONLY_COMMANDS = ("approve", "reset", "new-session")
SHELL_PUNCTUATION = set("();<>|&")
SHORT_FLAGS = re.compile(r"-[A-Za-z]+")
VALUE_FLAGS = "mFCc"  # short `git commit` flags whose next token is a value


def _command_segments(command):
    """Token lists of a shell command, cut at && || ; | and newlines. Raises ValueError on a bad quote."""
    segments = []
    for line in command.splitlines():
        lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        segment = []
        for token in lexer:
            if set(token) <= SHELL_PUNCTUATION:
                segments.append(segment)
                segment = []
            else:
                segment.append(token)
        segments.append(segment)
    return [segment for segment in segments if segment]


def _git_violations(tokens):
    """GUARD lines for a git call that moves core.hooksPath or a `git commit` that skips the hooks (D-005)."""
    violations, index = [], 1
    while index < len(tokens) and tokens[index].startswith("-"):
        if tokens[index] == "-c" and tokens[index + 1:index + 2] and tokens[index + 1].lower().startswith("core.hookspath"):
            violations.append("GUARD git -c: core.hooksPath moves the git hooks")
        index += 2 if tokens[index] in ("-c", "-C") else 1
    if tokens[index:index + 1] != ["commit"]:
        return violations
    arguments = iter(tokens[index + 1:])
    for argument in arguments:
        is_cluster = SHORT_FLAGS.fullmatch(argument)
        if argument == "--no-verify" or (is_cluster and "n" in argument):
            violations.append(f"GUARD git commit {argument}: skips the pre-commit hook")
        elif is_cluster and argument[-1] in VALUE_FLAGS:
            next(arguments, None)
    return violations


def _human_only_violations(tokens):
    """GUARD lines when a harness invocation (`-m harness` or a path ending in harness) runs a human-only command."""
    for index, token in enumerate(tokens):
        path = PureWindowsPath(token)  # reads / and \ alike
        if path.name == "harness" or (path.name == "__main__.py" and path.parent.name == "harness"):
            following = tokens[index + 1:index + 2]
            return [f"GUARD {following[0]}: human-only command"] if following and following[0] in HUMAN_ONLY_COMMANDS else []
    return []


def shell_guard(command):
    """GUARD violations in an agent's shell command: hook bypasses and human-only harness commands (D-005)."""
    try:
        segments = _command_segments(command)
    except ValueError as error:
        return [f"GUARD command: cannot parse it ({error})"]
    violations = []
    for tokens in segments:
        if tokens[0] == "git":
            violations += _git_violations(tokens)
        violations += _human_only_violations(tokens)
    return violations
