import os
import unittest

from data_maker.core import parse_schema, passes_schema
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

    def test_r033_a_request_reports_the_tokens_it_used(self):
        counted = []
        service = GeminiService(os.environ["GEMINI_API_KEY"]).metered(counted.append)
        service.generate("adult residents of Ohio", FIELDS, 2)
        self.assertEqual(len(counted), 1)
        usage = counted[0]
        self.assertGreater(usage.input_tokens, 0)
        self.assertGreater(usage.output_tokens, 0)
        self.assertGreaterEqual(usage.total_tokens, usage.input_tokens)

    def test_r017_suggested_schema_for_a_fictional_census_parses(self):
        service = GeminiService(os.environ["GEMINI_API_KEY"])
        suggestion = service.suggest_schema("census of Minas Tirith residents")
        # parse_schema raises on a repeated name or a type outside DC-01.
        self.assertTrue(parse_schema(suggestion), suggestion)
