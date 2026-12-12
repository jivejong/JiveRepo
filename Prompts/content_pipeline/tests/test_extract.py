import contextlib
import http.server
import io
import json
import os
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

import fixtures  # noqa: F401
import checks
import extract_brief as eb
from fixtures import DELETE, MANIFEST, FILES, make_brief, make_repo, manifest, write_files, write_manifest


class Base(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)

    def tearDown(self):
        self._t.cleanup()

    def build(self, m=None, extra=None):
        return make_brief(self.tmp, m, extra)


class ManifestValidation(Base):
    def errs(self, **ov):
        rep = eb.Report()
        eb.validate_manifest(manifest(**ov), rep)
        return rep.errors

    def test_valid(self):
        self.assertEqual(self.errs(), [])

    def test_unknown_and_dead_keys(self):
        self.assertTrue(any("unknown top-level key 'evidence'" in e for e in self.errs(evidence={"measure_bundle_kb": True})))
        self.assertTrue(any("not read by anything" in e for e in self.errs(channels__bluesky={"enabled": True, "mode": "syndicate_from_x"})))

    def test_todo_blocks(self):
        self.assertTrue(any("TODO" in e for e in self.errs(attested__known_limits=["TODO: fill"])))

    def test_digits_in_thesis(self):
        self.assertTrue(any("hand-typed digits" in e for e in self.errs(editorial__core_thesis="An 11-skin notepad in 15 KB")))

    def test_unquoted_date(self):
        import datetime
        self.assertTrue(any("quoted" in e for e in self.errs(publish_date=datetime.date(2027, 4, 6))))

    def test_bluesky_needs_x(self):
        self.assertTrue(any("mirrors the X thread" in e for e in self.errs(channels__x_thread={"enabled": False})))

    def test_demo_steps_required(self):
        self.assertTrue(any("demo_steps" in e for e in self.errs(attested__demo_steps=DELETE)))

    def test_agentic_requires_attested_pattern(self):
        self.assertTrue(any("attested.pattern" in e for e in self.errs(pillar_type="agentic_app")))

    def test_paper_requires_doi(self):
        e = self.errs(pillar_type="philosophy_paper")
        self.assertTrue(any("zenodo_doi" in x for x in e) and any("paper_path" in x for x in e))

    def test_bad_origin_allowlist(self):
        self.assertTrue(any("bare origins" in e for e in self.errs(source__expected_external_origins=["https://cdn.example.com/lib.js"])))

    def test_bad_drop_id(self):
        self.assertTrue(any("drop_id" in e for e in self.errs(drop_id="../escape")))


class Vanilla(Base):
    def test_happy_path_facts(self):
        brief, rep, *_ = self.build()
        self.assertIsNotNone(brief, rep.errors)
        f = brief["facts"]
        self.assertEqual(f["counts.skins"], "2")
        self.assertEqual(f["deps.external_loaded"], "0")
        self.assertEqual(f["deps.phrase"], "zero external dependencies")
        self.assertRegex(f["bundle.code_gz"], r"^\d+\.\d KiB$")
        self.assertEqual(brief["verified"]["pwa"]["registers_service_worker"], True)
        measured = brief["artifacts"]["measured_files"]
        self.assertNotIn("tests/test_main.js", measured)  # excluded by default
        self.assertIn("fonts/a.woff2", measured)
        self.assertGreater(brief["verified"]["bundle"]["fonts_kib"], 3.9)
        self.assertGreater(brief["verified"]["bundle"]["total_kib_estimate"], brief["verified"]["bundle"]["code_kib_gzip"])

    def test_commented_cdn_not_counted_and_w3_ignored(self):
        brief, rep, *_ = self.build()
        self.assertEqual(brief["verified"]["dependencies"]["external_origins_loaded"], [])
        self.assertFalse(any("w3.org" in w for w in rep.warnings))

    def test_script_tag_cdn_fails_extraction(self):
        html = FILES["index.html"].replace("</head>", '<script src="https://cdn.jsdelivr.net/npm/x.js"></script></head>')
        brief, rep, *_ = self.build(extra={"index.html": html})
        self.assertIsNone(brief)
        self.assertTrue(any("cdn.jsdelivr.net" in e for e in rep.errors))

    def test_allowlisted_cdn_counts_honestly(self):
        html = FILES["index.html"].replace("</head>", '<script src="https://cdn.jsdelivr.net/npm/x.js"></script></head>')
        m = manifest(source__expected_external_origins=["https://cdn.jsdelivr.net"])
        brief, rep, *_ = self.build(m, extra={"index.html": html})
        self.assertIsNotNone(brief, rep.errors)
        self.assertEqual(brief["facts"]["deps.phrase"], "1 external origin")

    def test_css_import_and_js_import_detected(self):
        css = '@import url("https://fonts.example.com/f.css");\nbody{}'
        js = "import x from 'https://esm.example.com/x.js';\nexport const a = 1;\n"
        brief, rep, *_ = self.build(extra={"css/style.css": css, "js/main.js": js})
        self.assertIsNone(brief)
        joined = " ".join(rep.errors)
        self.assertIn("fonts.example.com", joined)
        self.assertIn("esm.example.com", joined)

    def test_url_in_string_is_referenced_not_loaded(self):
        brief, rep, *_ = self.build()
        self.assertIn("https://github.com", brief["verified"]["dependencies"]["external_origins_referenced_only"])
        self.assertTrue(any("github.com" in w for w in rep.warnings))

    def test_url_inside_string_not_mistaken_for_comment(self):
        js = "const a = 'https://api.example.com/v1'; // trailing comment\nexport const b = 1;\n"
        brief, rep, *_ = self.build(extra={"js/main.js": js})
        self.assertIn("https://api.example.com", brief["verified"]["dependencies"]["external_origins_referenced_only"])

    def test_zero_match_glob_is_error(self):
        brief, rep, *_ = self.build(manifest(source__count_globs={"skins": "nope/*.css"}))
        self.assertIsNone(brief)
        self.assertTrue(any("matched no files" in e for e in rep.errors))

    def test_missing_readme_is_error_not_silent(self):
        m = manifest(source__readme_path="MISSING.md")
        brief, rep, *_ = self.build(m)
        self.assertIsNone(brief)
        self.assertTrue(any("file not found" in e for e in rep.errors))

    def test_wrong_repo_root_fails_closed(self):
        path = write_manifest(self.tmp, MANIFEST)
        brief, rep = eb.build_brief(path, self.tmp / "nowhere")
        self.assertIsNone(brief)
        self.assertTrue(any("not found" in e for e in rep.errors))

    def test_unknown_placeholder_in_thesis(self):
        m = manifest(editorial__core_thesis="Built with {{bundle.nope}}")
        brief, rep, *_ = self.build(m)
        self.assertIsNone(brief)
        self.assertTrue(any("not a known fact" in e for e in rep.errors))

    def test_crlf_normalised(self):
        _, _, root, _ = self.build()
        a, _, _, _ = make_brief(self.tmp / "a")
        b, _, _, _ = make_brief(self.tmp / "b", extra={k: v.replace("\n", "\r\n") for k, v in FILES.items() if k.endswith((".js", ".css", ".html"))})
        self.assertEqual(a["facts"]["bundle.code_raw"], b["facts"]["bundle.code_raw"])
        self.assertEqual(a["facts"]["bundle.code_gz"], b["facts"]["bundle.code_gz"])

    def test_deterministic_output(self):
        a, *_ = make_brief(self.tmp / "a")
        b, *_ = make_brief(self.tmp / "b")
        for k in ("verified", "facts", "links", "allowed_literals"):
            self.assertEqual(json.dumps(a[k], sort_keys=True), json.dumps(b[k], sort_keys=True))

    def test_build_step_detected(self):
        brief, *_ = self.build(extra={"package.json": '{"scripts":{"build":"vite build"},"dependencies":{"left-pad":"1"}}'})
        d = brief["verified"]["dependencies"]
        self.assertTrue(d["build_step_detected"])
        self.assertEqual(d["npm_runtime"], ["left-pad"])


class FilesAndExcerpts(Base):
    def test_git_ls_files_honours_gitignore(self):
        root = make_repo(self.tmp, {".gitignore": "ignored.js\n", "ignored.js": "x", "kept.js": "y"})
        app = root / "Websites" / "vintage_editor"
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        files, method = eb.list_files(app)
        self.assertEqual(method, "git")
        self.assertIn("kept.js", files)
        self.assertNotIn("ignored.js", files)

    def test_walk_fallback_prunes_ignored_dirs(self):
        root = make_repo(self.tmp, {"node_modules/lib/x.js": "x"})
        files, method = eb.list_files(root / "Websites" / "vintage_editor")
        self.assertEqual(method, "walk")
        self.assertFalse(any(f.startswith("node_modules/") for f in files))

    def test_truncation_is_explicit(self):
        p = self.tmp / "big.js"
        p.write_text("a" * 10_000, encoding="utf-8")
        ex = eb.make_excerpt(p, 1000)
        self.assertTrue(ex["truncated"])
        self.assertEqual(ex["chars_original"], 10_000)
        self.assertIn("chars omitted", ex["text"])

    def test_non_utf8_flagged_lossy(self):
        p = self.tmp / "bad.txt"
        p.write_bytes(b"ok \xff\xfe bad")
        self.assertTrue(eb.make_excerpt(p, 100)["lossy"])

    def test_secret_scrub(self):
        text, n = eb.scrub('key = "AIza' + "a" * 35 + '"\nAPI_KEY = "abcdefghijklmnop12345"')
        self.assertGreaterEqual(n, 2)
        self.assertNotIn("AIza", text)

    def test_env_file_refused(self):
        brief, rep, *_ = self.build(manifest(source__entry_files=[".env"]), extra={".env": "A=b"})
        self.assertIsNone(brief)
        self.assertTrue(any("secrets-like" in e for e in rep.errors))


class OtherPillars(Base):
    def run_pillar(self, pillar, files, source, attested=None, links=None, channels=None):
        m = manifest(pillar_type=pillar, source=dict(repo_path="Websites/vintage_editor", **source),
                     attested=attested or {"known_limits": ["x"], "non_goals": ["y"], "demo_steps": ["z"]},
                     editorial={"core_thesis": "Thesis without digits."},
                     channels=channels or {"linkedin": {"enabled": True}})
        if links:
            m["links"].update(links)
        return make_brief(self.tmp, m, extra=files)

    def test_agentic(self):
        py = (
            '"""Docstring mentions gemini-9.9-ghost."""\nimport os\nfrom fastapi import FastAPI\napp = FastAPI()\n'
            'MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")\n'
            '@app.get("/health", response_model=dict)\ndef health(): return {}\n'
            '@app.post("/run")\nasync def run(): ...\n# comment gpt-4o-comment\nx = "see gemini-2.5-pro."\n'
        )
        brief, rep, *_ = self.run_pillar("agentic_app", {"app.py": py, "requirements.txt": "fastapi>=0.1\n# c\ngoogle-genai\n", "tests/test_app.py": 'm = "gpt-7-test"\n'},
                                         {}, attested={"pattern": "blackboard", "deterministic_boundary": "router", "known_limits": ["x"]})
        self.assertIsNotNone(brief, rep.errors)
        v = brief["verified"]
        self.assertEqual(v["models"]["default"], ["gemini-3.1-flash-lite"])
        self.assertIn("gemini-2.5-pro", v["models"]["mentioned_in_code"])  # trailing period dropped
        self.assertNotIn("gemini-9.9-ghost", v["models"]["mentioned_in_code"])  # docstring ignored
        self.assertNotIn("gpt-7-test", v["models"]["mentioned_in_code"])  # test file ignored
        self.assertEqual(v["routes"], ["GET /health", "POST /run"])  # response_model= kwarg no longer hides the route
        self.assertEqual(v["python_dependencies"], ["fastapi", "google-genai"])

    def test_pipeline(self):
        files = {
            "compose.yaml": "services:\n  kafka:\n    image: k\n  app:\n    depends_on: [kafka]\n  db:\n    depends_on:\n      kafka: {condition: service_started}\n",
            "tests/test_a.py": "", "src/inspector.py": "", "src/latest.sql": "", "tests/conftest.py": "",
            "web/a.test.js": "", "dbt_project.yml": "name: x\n", "models/m1.sql": "select 1", "models/m2.sql": "select 2",
            "infra/main.tf": 'resource "aws_s3_bucket" "a" {}\n# resource "commented" "x" {}\nresource "aws_sqs_queue" "q" {}\n',
            "nb/n1.py": "# Databricks notebook source\nprint(1)\n", "nb/bronze/x.py": "x=1\n",
        }
        brief, rep, *_ = self.run_pillar("system_pipeline", files, {})
        self.assertIsNotNone(brief, rep.errors)
        v = brief["verified"]
        self.assertEqual(v["compose"]["services"], ["app", "db", "kafka"])
        self.assertEqual(v["compose"]["depends_on_edges"], [["app", "kafka"], ["db", "kafka"]] if isinstance(v["compose"]["depends_on_edges"][0], list) else [("app", "kafka"), ("db", "kafka")])
        self.assertEqual(v["tests"]["test_files"], 2)  # tests/test_a.py + web/a.test.js; inspector.py, latest.sql, conftest.py are not tests
        self.assertEqual(v["dbt"]["model_sql_files"], 2)
        self.assertEqual(v["terraform"]["resource_blocks"], 2)
        self.assertEqual(v["databricks"]["notebook_files"], 1)
        self.assertEqual(v["databricks"]["medallion_dir_names"], ["bronze"])
        self.assertIn("flowchart LR", brief["facts"]["diagram.topology"])
        self.assertIn("n_app --> n_kafka", brief["facts"]["diagram.topology"])

    def test_prompt_spec(self):
        spec = (
            '<spec>\n<role>r</role>\n<rules>\n<rule level="MUST" id="A1">First rule text</rule>\n'
            "<rule id='A2' level='MUST NOT'>Second\nrule</rule>\n</rules>\n</spec>\n"
            "```\n<rule id=\"EXAMPLE\" level=\"MUST\">inside a fence</rule>\n```\n"
        )
        brief, rep, *_ = self.run_pillar("prompt_spec", {"spec.md": spec}, {"entry_files": ["spec.md"]})
        self.assertIsNotNone(brief, rep.errors)
        rules = brief["verified"]["rules"]
        self.assertEqual([r["id"] for r in rules], ["A1", "A2"])  # attribute order/quoting irrelevant; fenced example ignored
        self.assertEqual(rules[1]["text"], "Second rule")
        self.assertEqual(brief["facts"]["spec.rule_count"], "2")
        self.assertIn("A1", brief["allowed_literals"])

    def test_prompt_spec_missing_file_is_error(self):
        brief, rep, *_ = self.run_pillar("prompt_spec", {}, {"entry_files": ["nope.md"]})
        self.assertIsNone(brief)
        self.assertTrue(any("file not found" in e for e in rep.errors))

    def test_paper(self):
        md = "# Title\n\n## Abstract\n\nThis paper argues something sharp.\n\n## Method\n\ntext here\n\n```\n# not a heading\n```\n"
        brief, rep, *_ = self.run_pillar("philosophy_paper", {"paper.md": md}, {"paper_path": "paper.md"},
                                         links={"zenodo_doi": "https://doi.org/10.5281/zenodo.123"})
        self.assertIsNotNone(brief, rep.errors)
        self.assertEqual(brief["verified"]["paper"]["headings"], ["Title", "Abstract", "Method"])
        self.assertEqual(brief["links"]["doi_url"], "https://doi.org/10.5281/zenodo.123")
        self.assertIn("argues something sharp", brief["source_context"]["abstract"]["text"])


class Online(Base):
    def test_online_check_flags_dead_links(self):
        class H(http.server.BaseHTTPRequestHandler):
            def do_HEAD(self):
                self.send_response(200 if self.path == "/ok" else 404)
                self.end_headers()
            do_GET = do_HEAD
            def log_message(self, *a):
                pass
        srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        os.environ["no_proxy"] = os.environ["NO_PROXY"] = "127.0.0.1,localhost"
        try:
            base = f"http://127.0.0.1:{srv.server_port}"
            rep = eb.Report()
            eb.check_online({"live_url": base + "/ok", "github_url": base + "/missing"}, rep)
        finally:
            srv.shutdown()
            srv.server_close()
        self.assertEqual(len(rep.errors), 1)
        self.assertIn("404", rep.errors[0])


class Cli(Base):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = eb.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_cli_writes_brief_and_status_then_check_detects_drift(self):
        root = make_repo(self.tmp)
        mp = write_manifest(self.tmp, MANIFEST)
        staging = self.tmp / "staging"
        code, out, err = self.run_cli(str(mp), "--repo-root", str(root), "--staging-dir", str(staging))
        self.assertEqual(code, 0, err)
        self.assertIn("thesis as it will read: The browser is already a framework: a 2-skin", out)
        self.assertEqual(checks.load_json(staging / "status.json")["state"], "extracted")
        self.assertEqual(self.run_cli(str(mp), "--repo-root", str(root), "--staging-dir", str(staging), "--check")[0], 0)
        (root / "Websites/vintage_editor/js/main.js").write_text("export const changed = true;\n" * 50, encoding="utf-8")
        code, out, _ = self.run_cli(str(mp), "--repo-root", str(root), "--staging-dir", str(staging), "--check")
        self.assertEqual(code, 1)
        self.assertIn("DRIFT", out)

    def test_cli_fails_closed_and_writes_nothing(self):
        mp = write_manifest(self.tmp, MANIFEST)
        staging = self.tmp / "staging"
        code, _, err = self.run_cli(str(mp), "--repo-root", str(self.tmp / "wrong"), "--staging-dir", str(staging))
        self.assertEqual(code, 2)
        self.assertIn("[FAIL]", err)
        self.assertFalse((staging / "brief.json").exists())

    def test_repo_root_is_required(self):
        os.environ.pop("JIVE_REPO_ROOT", None)
        mp = write_manifest(self.tmp, MANIFEST)
        self.assertEqual(self.run_cli(str(mp))[0], 2)


if __name__ == "__main__":
    unittest.main()
