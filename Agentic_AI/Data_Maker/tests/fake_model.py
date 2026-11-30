class FakeModel:
    def __init__(self, rows):
        self.rows = rows

    def generate(self, description, fields, n):
        return self.rows
