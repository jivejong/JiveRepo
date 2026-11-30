import os
import unittest

from data_maker.model import Field, GeminiService

FIELDS = [Field("name", "string"), Field("age", "integer"), Field("city", "string")]


@unittest.skipUnless(os.environ.get("GEMINI_API_KEY"), "GEMINI_API_KEY is not set")
class LiveModelTest(unittest.TestCase):
    def test_r012_unstated_age_range_comes_from_the_models_knowledge(self):
        service = GeminiService(os.environ["GEMINI_API_KEY"])
        rows = [
            {"name": "Dana Miller", "age": age, "city": "Columbus"}
            for age in ("-5", "42")
        ]
        negative, adult = service.judge("adult residents of Ohio", FIELDS, rows)
        self.assertIn("a", negative)
        self.assertNotIn("a", adult)
