"""The characters on the web page: their panels, remarks, and reports (D-011).

Every remark is written here, so none needs a model request.
"""

import html
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass

from .core import (
    RunResult,
    csv_values,
    format_report,
    is_rejection,
    model_fields,
    repair_problem,
)
from .model import Field, ModelService, Usage

# A character's name and the file of its image.
STAN_LEE = ("Stan Lee", "stanLee.png")
COMIC_BOOK_GUY = ("Comic Book Guy", "comicBookGuy.png")
MR_BURNS = ("Mr. Burns", "Mr_Burns.png")
CHARACTERS = (STAN_LEE, COMIC_BOOK_GUY, MR_BURNS)
# R-030: how many rejected rows the retcon report lists.
LISTED_ROWS = 20
# R-033: the steps that tokens are counted under, and the token report's columns,
# each a title and the name it is counted by.
STEPS = ("Generating", "Judging", "Repairing")
TOKEN_COLUMNS = (
    ("Requests", "requests"),
    ("Input", "input_tokens"),
    ("Output", "output_tokens"),
    ("Thinking", "thinking_tokens"),
    ("Total", "total_tokens"),
)
CHECK_NAMES = {"a": "(a) ranges", "b": "(b) consistency", "c": "(c) vocabulary"}
CHECK_COMPLAINTS = {
    "a": "Such a thing is not canon in any universe I recognize.",
    "b": "The continuity error is so glaring that I have drafted a letter.",
    "c": "No true native of this domain would ever put it that way.",
}
# R-032: what a character says when their request stops a run. The second part of
# each key says whether a quota refusal was the reason.
STOP_REMARKS = {
    (STAN_LEE, False): "Hold the presses, true believer! Something went haywire in "
    "the bullpen, and this issue stops right here!",
    (STAN_LEE, True): "Whoa there, true believer! We have blown through our print "
    "run. Come back for the next thrilling installment!",
    (COMIC_BOOK_GUY, False): "My review has been cut short by a technical failure. "
    "Worst. Interruption. Ever.",
    (COMIC_BOOK_GUY, True): "We have exceeded our quota. I respect a limited print "
    "run, but not when it limits me.",
}


def speaker(character: tuple[str, str], words: str) -> str:
    """Shows a character with a speech bubble; words are placed in the page as HTML."""
    name, image = character
    return (
        f'<div class="speaker"><img src="/images/{image}" alt="{name}">'
        f'<p class="bubble">{words}</p></div>\n'
    )


def step_panel(character: tuple[str, str], action: str) -> str:
    words = f"{character[0]} is {action}..."
    return f'<section class="panel">\n{speaker(character, words)}</section>\n'


# R-028: what the page shows once a run reaches each kind of request.
GENERATING = step_panel(STAN_LEE, "generating rows")
JUDGING = step_panel(COMIC_BOOK_GUY, "judging the rows")
REPAIRING = step_panel(COMIC_BOOK_GUY, "retconning rejected rows")


@dataclass
class Rejection:
    row: dict
    failed_checks: list[str] | None  # None: the judge returned no verdict
    repaired: dict | None = None  # the answer to the repair request, once it arrives
    problem: str | None = None  # why that repair is not kept


class NarratedModel:
    """Passes one run's requests to a model, noting what the page needs to tell."""

    def __init__(self, model: ModelService, show: Callable[[str], None]):
        self.model = model.metered(self.count_tokens)
        self.show = show
        self.shown = set()
        self.character = STAN_LEE  # whose request was made last
        self.step = STEPS[0]  # the step of that request
        self.usage = {step: Counter() for step in STEPS}
        self.listed: list[Rejection] = []  # the first rejected rows
        self.example: Rejection | None = None  # the first with a failed check
        self.retconned = 0

    def start_step(self, step: str, character: tuple[str, str], panel: str) -> None:
        self.step = step
        self.usage[step]["requests"] += 1
        self.character = character
        if panel not in self.shown:
            self.show(panel)
            self.shown.add(panel)

    def count_tokens(self, usage: Usage) -> None:
        self.usage[self.step].update(asdict(usage))

    def generate(self, description: str, fields: list[Field], n: int) -> list[dict]:
        self.start_step("Generating", STAN_LEE, GENERATING)
        return self.model.generate(description, fields, n)

    def judge(
        self, description: str, fields: list[Field], rows: list[dict]
    ) -> list[list[str] | None]:
        self.start_step("Judging", COMIC_BOOK_GUY, JUDGING)
        verdicts = self.model.judge(description, fields, rows)
        for row, verdict in zip(rows, verdicts):
            if is_rejection(verdict):
                self.note_rejection(Rejection(row, verdict))
        return verdicts

    def note_rejection(self, rejection: Rejection) -> None:
        if self.example is None and rejection.failed_checks:
            self.example = rejection
        if len(self.listed) < LISTED_ROWS:
            self.listed.append(rejection)

    def repair(
        self,
        description: str,
        fields: list[Field],
        row: dict,
        failed_checks: list[str],
    ) -> dict:
        self.start_step("Repairing", COMIC_BOOK_GUY, REPAIRING)
        repaired = self.model.repair(description, fields, row, failed_checks)
        problem = repair_problem(row, repaired, fields)
        if problem is None:
            self.retconned += 1
        self.note_repair(row, repaired, problem)
        return repaired

    def note_repair(self, row: dict, repaired: dict, problem: str | None) -> None:
        # Rows past the listed ones have no entry to update.
        for rejection in self.listed:
            if rejection.row is row and rejection.repaired is None:
                rejection.repaired, rejection.problem = repaired, problem
                return


def count_rows(number: int) -> str:
    return f"{number} row" if number == 1 else f"{number} rows"


def generation_remark(result: RunResult) -> str:
    tally = (
        f"You asked for {count_rows(result.requested)} and "
        f"{count_rows(result.delivered)} made it to print."
    )
    if result.delivered == 0:
        return f"Great Scott! {tally} Even legends have an off issue!"
    if result.delivered < result.requested:
        return f"Face front, true believer! {tally} 'Nuff said!"
    return f"Excelsior, true believer! {tally} Every last one!"


def quality_remark(
    result: RunResult, example: Rejection | None, fields: list[Field]
) -> str:
    judged = f"I have judged {count_rows(result.judged)}"
    if result.judged == 0:
        return f"{judged} and rejected none. A flawless and meaningless record."
    if result.rejected == 0:
        return (
            f"{judged} and rejected none. I searched with a thoroughness you "
            "cannot possibly appreciate, and I am frankly disappointed."
        )
    verdict = f"{judged} and rejected {count_rows(result.rejected)}."
    if example is None:
        return f"{verdict} Not one of them even merited a verdict."
    check = min(example.failed_checks)
    value = csv_values(example.row, fields)[0]
    return (
        f'{verdict} Observe the row whose {fields[0].name} is "{value}": it fails '
        f"check {CHECK_NAMES[check]}. {CHECK_COMPLAINTS[check]}"
    )


def retcon_remark(rejected: int, retconned: int) -> str:
    if rejected == 0:
        return "Nothing to fix. Savor this moment; it will not happen again."
    if retconned == rejected:
        return (
            "Oh, splendid. Every rejected row has been retconned, and we are all "
            "to pretend it was always that way. I will remember."
        )
    if retconned == 0:
        return "Not one rejected row survived the rewrite. Worst. Retcon. Ever."
    return (
        "Some rows rewritten, others erased from continuity. A reboot worthy of "
        "a summer crossover event. I give it a C-minus."
    )


def report_section(
    heading: str, character: tuple[str, str], remark: str, body: str = ""
) -> str:
    # A remark can quote a row value, so it is escaped.
    return (
        f'<section class="panel">\n<h2>{heading}</h2>\n'
        f"{speaker(character, html.escape(remark))}{body}</section>\n"
    )


def row_text(row: dict, fields: list[Field]) -> str:
    values = zip(fields, csv_values(row, fields))
    return ", ".join(f"{field.name}: {value}" for field, value in values)


def changed_values(row: dict, repaired: dict, fields: list[Field]) -> str:
    """Shows the old and new value of each field the repair changed."""
    values = zip(fields, csv_values(row, fields), csv_values(repaired, fields))
    return "".join(
        f"<p>{html.escape(field.name)}: <del>{html.escape(old)}</del> &rarr; "
        f"<ins>{html.escape(new)}</ins></p>\n"
        for field, old, new in values
        if old != new
    )


def outcome(rejection: Rejection, fields: list[Field]) -> str:
    """Says what became of a rejected row."""
    if rejection.failed_checks is None:
        reason = "the judge returned no verdict"
    elif rejection.repaired is None:
        reason = "the run stopped before its repair"
    else:
        reason = rejection.problem
    if reason:
        return f"<p><strong>Dropped: {reason}</strong></p>\n"
    changes = changed_values(rejection.row, rejection.repaired, fields)
    return f"<p><strong>Retconned</strong></p>\n{changes}"


def retcon_entry(rejection: Rejection, fields: list[Field]) -> str:
    failed = sorted(set(rejection.failed_checks or ()))
    checks = ", ".join(CHECK_NAMES[check] for check in failed)
    return (
        f"<li><p>{html.escape(row_text(rejection.row, fields))}</p>\n"
        f"<p>Failed checks: {checks or 'none given'}</p>\n"
        f"{outcome(rejection, fields)}</li>\n"
    )


def retcon_list(
    result: RunResult, narrator: NarratedModel, fields: list[Field]
) -> str:
    if result.rejected == 0:
        return "<p>There is nothing to retcon.</p>\n"
    entries = "".join(retcon_entry(entry, fields) for entry in narrator.listed)
    body = (
        f"<p>Rows retconned: {narrator.retconned}<br>\n"
        f"Rows dropped: {result.rejected - narrator.retconned}</p>\n"
        f'<ol class="retcon">\n{entries}</ol>\n'
    )
    unlisted = result.rejected - len(narrator.listed)
    if unlisted:
        body += f"<p>Rejected rows not listed here: {unlisted}</p>\n"
    return body


def token_remark(total: int, delivered: int) -> str:
    if total == 0:
        return (
            f"{total} tokens on the ledger. Either this run was free or my "
            "accountants are asleep. Smithers, find out which."
        )
    if delivered == 0:
        return (
            f"{total:,} tokens spent and not a single row to show for it. "
            "Smithers, release the hounds."
        )
    return (
        f"Excellent. {total:,} tokens spent to deliver {count_rows(delivered)}. "
        "Smithers, see that it never costs me a token more."
    )


def token_table(usage: dict[str, Counter]) -> str:
    """Shows what each step used, and what the run used in all."""
    lines = [*usage.items(), ("Run total", sum(usage.values(), Counter()))]
    titles = "".join(f'<th scope="col">{title}</th>' for title, _ in TOKEN_COLUMNS)
    body = ""
    for name, counts in lines:
        cells = "".join(f"<td>{counts[key]:,}</td>" for _, key in TOKEN_COLUMNS)
        body += f'<tr><th scope="row">{name}</th>{cells}</tr>\n'
    return (
        f'<div class="tokens">\n<table>\n<tr><td></td>{titles}</tr>\n'
        f"{body}</table>\n</div>\n"
    )


def stop_report(result: RunResult, narrator: NarratedModel, cause: str) -> str:
    """Returns the message of the character whose request stopped the run (R-032)."""
    remark = STOP_REMARKS[narrator.character, result.stopped_by_quota]
    return report_section("The Run Stopped", narrator.character, remark, cause)


def reports(result: RunResult, narrator: NarratedModel, fields: list[Field]) -> str:
    """Returns the report sections of a finished run (R-029 to R-031, R-033)."""
    shown_fields = model_fields(fields)
    generation = report_section(
        "Generation Report", STAN_LEE, generation_remark(result)
    )
    quality = report_section(
        "Data Quality Report",
        COMIC_BOOK_GUY,
        quality_remark(result, narrator.example, shown_fields),
        f"<pre>{format_report(result)}</pre>\n",
    )
    retcon = report_section(
        "Retcon Report",
        COMIC_BOOK_GUY,
        retcon_remark(result.rejected, narrator.retconned),
        retcon_list(result, narrator, shown_fields),
    )
    total = sum(counts["total_tokens"] for counts in narrator.usage.values())
    tokens = report_section(
        "Token Usage Report",
        MR_BURNS,
        token_remark(total, result.delivered),
        token_table(narrator.usage),
    )
    return generation + quality + retcon + tokens
