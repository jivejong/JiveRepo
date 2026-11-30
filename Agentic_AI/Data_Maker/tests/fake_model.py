class FakeModel:
    def __init__(self, rows, verdicts=()):
        self.rows = rows
        # One per row, in the order rows are judged; rows past the end pass.
        self.verdicts = list(verdicts)
        self.judged_rows = []

    def generate(self, description, fields, n):
        return self.rows

    def judge(self, description, fields, rows):
        start = len(self.judged_rows)
        self.judged_rows += rows
        scripted = self.verdicts[start : start + len(rows)]
        return scripted + [[]] * (len(rows) - len(scripted))
