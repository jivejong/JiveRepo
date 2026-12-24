import unittest

from google.genai import types

from data_maker.model import Field, GeminiService, ModelFailure, Usage, VALUE_FORMAT
from data_maker.web import run_form
from tests.test_web import FORM_INPUT

FIELDS = [Field("name", "string")]
COUNTS = types.GenerateContentResponseUsageMetadata(
    prompt_token_count=7, candidates_token_count=5, total_token_count=12
)
# The reply omits the thinking count, which is then 0.
USAGE = Usage(7, 5, 0, 12)


def reply(finish_reason=types.FinishReason.STOP, text="[]", counts=COUNTS):
    """Builds a reply as the client library returns it."""
    content = types.Content(parts=[types.Part(text=text)])
    candidate = types.Candidate(finish_reason=finish_reason, content=content)
    return types.GenerateContentResponse(candidates=[candidate], usage_metadata=counts)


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
            (
                "suggest_schema",
                '[{"name": "id", "type": "primary_key"}, '
                '{"name": "ts", "type": "datetime"}]',
                "id:primary_key, ts:datetime",
            ),
        ]
        for method, reply, expected in cases:
            with self.subTest(method=method, reply=reply):
                self.assertEqual(request(ScriptedService(reply), method), expected)

    def test_r005_generate_prompt_includes_datetime_format(self):
        captured = []

        class CapturingService(ScriptedService):
            def request_text(self, prompt, item_schema):
                captured.append(prompt)
                return self.reply

        CapturingService("[]").generate("events", FIELDS, 1)
        self.assertIn(VALUE_FORMAT, captured[0])
        self.assertIn("YYYY-MM-DDTHH:MM:SS", captured[0])

    def test_r023_r032_a_web_run_with_an_unreadable_reply_still_reports(self):
        service = ScriptedService("not JSON")
        page, csv_text = run_form(FORM_INPUT, service, lambda part: None)
        self.assertIn("<h2>The Run Stopped</h2>", page)
        self.assertIn("error: model response is not valid JSON", page)
        self.assertIn("<h2>Data Quality Report</h2>", page)
        self.assertIn('href="/download"', page)
        self.assertIsNotNone(csv_text)


class TokenCountTest(unittest.TestCase):
    def setUp(self):
        # An empty reply text is enough: no request is made.
        self.service = ScriptedService("[]")
        self.counted = []
        self.metered = self.service.metered(self.counted.append)

    def test_r033_a_whole_reply_reports_its_token_counts(self):
        self.assertEqual(self.metered.read_response(reply()), "[]")
        self.assertEqual(self.counted, [USAGE])

    def test_r033_an_unusable_reply_reports_its_token_counts(self):
        unusable = [
            reply(types.FinishReason.MAX_TOKENS),
            reply(text=""),
            types.GenerateContentResponse(usage_metadata=COUNTS),  # blocked prompt
        ]
        for response in unusable:
            with self.assertRaises(ModelFailure):
                self.metered.read_response(response)
        self.assertEqual(self.counted, [USAGE] * 3)

    def test_r033_a_reply_without_counts_reports_nothing(self):
        self.metered.read_response(reply(counts=None))
        self.assertEqual(self.counted, [])

    def test_r033_each_metered_service_reports_only_its_own_replies(self):
        other_counted = []
        other = self.service.metered(other_counted.append)
        self.metered.read_response(reply())
        self.assertEqual((self.counted, other_counted), ([USAGE], []))
        # The service that was copied is left unmetered.
        self.service.read_response(reply())
        other.read_response(reply())
        self.assertEqual((self.counted, other_counted), ([USAGE], [USAGE]))
