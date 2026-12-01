from data_maker.model import QuotaRefused


class FakeModel:
    def __init__(
        self, rows, verdicts=(), refused_call=None, repairs=(), suggestion=""
    ):
        self.rows = rows
        self.suggestion = suggestion
        # One per row, in the order rows are judged; rows past the end pass.
        self.verdicts = list(verdicts)
        # One per repair request, in order; requests past the end get a failing row.
        self.repairs = list(repairs)
        self.refused_call = refused_call
        self.calls = 0
        self.judged_rows = []
        self.repair_requests = []

    def generate(self, description, fields, n):
        self.count_call()
        return self.rows

    def judge(self, description, fields, rows):
        self.count_call()
        start = len(self.judged_rows)
        self.judged_rows += rows
        scripted = self.verdicts[start : start + len(rows)]
        return scripted + [[]] * (len(rows) - len(scripted))

    def repair(self, description, fields, row, failed_checks):
        self.count_call()
        self.repair_requests.append((row, failed_checks))
        return self.repairs.pop(0) if self.repairs else {}

    def suggest_schema(self, description):
        self.count_call()
        return self.suggestion

    def count_call(self):
        self.calls += 1
        if self.calls == self.refused_call:
            raise QuotaRefused
