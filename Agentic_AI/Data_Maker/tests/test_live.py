import os
import unittest

from data_maker.core import passes_schema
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

    def test_r013_r014_repair_of_a_negative_age_passes_the_schema_check(self):
        service = GeminiService(os.environ["GEMINI_API_KEY"])
        row = {"name": "Dana Miller", "age": "-5", "city": "Columbus"}
        repaired = service.repair("adult residents of Ohio", FIELDS, row, ["a"])
        self.assertTrue(passes_schema(repaired, FIELDS), repaired)
        self.assertNotEqual(repaired["age"], "-5")
