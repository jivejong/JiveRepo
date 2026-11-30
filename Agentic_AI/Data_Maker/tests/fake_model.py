from data_maker.model import QuotaRefused


class FakeModel:
    def __init__(self, rows, verdicts=(), refused_call=None):
        self.rows = rows
        # One per row, in the order rows are judged; rows past the end pass.
        self.verdicts = list(verdicts)
        self.refused_call = refused_call
        self.calls = 0
        self.judged_rows = []

    def generate(self, description, fields, n):
        self.count_call()
        return self.rows

    def judge(self, description, fields, rows):
        self.count_call()
        start = len(self.judged_rows)
        self.judged_rows += rows
        scripted = self.verdicts[start : start + len(rows)]
        return scripted + [[]] * (len(rows) - len(scripted))

    def count_call(self):
        self.calls += 1
        if self.calls == self.refused_call:
            raise QuotaRefused
