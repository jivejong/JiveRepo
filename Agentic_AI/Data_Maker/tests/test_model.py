import unittest

from data_maker.model import Field, GeminiService, ModelFailure
from data_maker.web import run_form
from tests.test_web import FORM_INPUT

FIELDS = [Field("name", "string")]


class ScriptedService(GeminiService):
    """The real service, except that every request gets the same reply text."""

    def __init__(self, reply):
        self.reply = reply

    def request_text(self, prompt, item_schema):
        return self.reply


def request(service, method):
    arguments = {
        "generate": ("a domain", FIELDS, 1),
        "judge": ("a domain", FIELDS, [{"name": "Ada"}]),
        "repair": ("a domain", FIELDS, {"name": "Ada"}, ["a"]),
        "suggest_schema": ("a domain",),
    }
    return getattr(service, method)(*arguments[method])


class ModelReplyTest(unittest.TestCase):
    def test_r023_an_unreadable_reply_is_a_model_failure(self):
        shapeless = ["not JSON", '[{"name": "Ada"', '{"name": "Ada"}', '["Ada"]']
        cases = {
            "generate": shapeless,
            "repair": shapeless,
            "judge": shapeless
            + [
                '[{"failed_checks": []}]',
                '[{"row": "1", "failed_checks": []}]',
                '[{"row": 1}]',
                '[{"row": 1, "failed_checks": "a"}]',
                '[{"row": 1, "failed_checks": ["d"]}]',
                '[{"row": 1, "failed_checks": [["a"]]}]',
            ],
            "suggest_schema": shapeless
            + ['[{"name": "age"}]', '[{"type": "integer"}]'],
        }
        for method, replies in cases.items():
            for reply in replies:
                with self.subTest(method=method, reply=reply):
                    with self.assertRaisesRegex(ModelFailure, "model response"):
                        request(ScriptedService(reply), method)

    def test_r023_a_readable_reply_is_returned(self):
        cases = [
            ("generate", '[{"name": "Bo"}]', [{"name": "Bo"}]),
            ("judge", '[{"row": 1, "failed_checks": ["b"]}]', [["b"]]),
            ("judge", "[]", [None]),
            ("repair", '[{"name": "Bo"}]', {"name": "Bo"}),
            ("repair", "[]", {}),
            ("suggest_schema", '[{"name": "age", "type": "integer"}]', "age:integer"),
        ]
        for method, reply, expected in cases:
            with self.subTest(method=method, reply=reply):
                self.assertEqual(request(ScriptedService(reply), method), expected)

    def test_r023_r032_a_web_run_with_an_unreadable_reply_still_reports(self):
        service = ScriptedService("not JSON")
        page, csv_text = run_form(FORM_INPUT, service, lambda part: None)
        self.assertIn("<h2>The Run Stopped</h2>", page)
        self.assertIn("error: model response is not valid JSON", page)
        self.assertIn("<h2>Data Quality Report</h2>", page)
        self.assertIn('href="/download"', page)
        self.assertIsNotNone(csv_text)
