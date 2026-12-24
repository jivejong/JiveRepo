from data_maker.model import ModelFailure, QuotaRefused


class FakeModel:
    def __init__(
        self,
        rows,
        verdicts=(),
        refused_call=None,
        repairs=(),
        suggestion="",
        failed_calls=(),
        batches=(),
        usages=(),
    ):
        self.rows = rows
        # One per request, in order; None, or a request past the end, has no count.
        self.usages = list(usages)
        self.on_usage = None
        # One per generate request, in order; requests past the end get rows.
        self.batches = list(batches)
        self.requested_counts = []
        self.failed_calls = failed_calls
        self.suggestion = suggestion
        # One per row, in the order rows are judged; rows past the end pass.
        self.verdicts = list(verdicts)
        # One per repair request, in order; requests past the end get a failing row.
        self.repairs = list(repairs)
        self.refused_call = refused_call
        self.calls = 0
        self.judged_rows = []
        self.repair_requests = []
        self.generate_fields = []
        self.judge_fields = []
        self.repair_fields = []

    def generate(self, description, fields, n):
        self.count_call()
        self.requested_counts.append(n)
        self.generate_fields.append(fields)
        return self.batches.pop(0) if self.batches else self.rows

    def judge(self, description, fields, rows):
        self.count_call()
        self.judge_fields.append(fields)
        start = len(self.judged_rows)
        self.judged_rows += rows
        scripted = self.verdicts[start : start + len(rows)]
        return scripted + [[]] * (len(rows) - len(scripted))

    def repair(self, description, fields, row, failed_checks):
        self.count_call()
        self.repair_fields.append(fields)
        self.repair_requests.append((row, failed_checks))
        return self.repairs.pop(0) if self.repairs else {}

    def suggest_schema(self, description):
        self.count_call()
        return self.suggestion

    def metered(self, on_usage):
        self.on_usage = on_usage
        return self

    def count_call(self):
        self.calls += 1
        usage = self.usages.pop(0) if self.usages else None
        # Reported before any scripted failure, as for a reply found unusable.
        if usage and self.on_usage:
            self.on_usage(usage)
        if self.calls == self.refused_call:
            raise QuotaRefused
        if self.calls in self.failed_calls:
            raise ModelFailure("scripted model failure")
