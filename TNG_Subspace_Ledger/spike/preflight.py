"""SP-00 pre-flight: local toolchains, one live Gemini call, one BigQuery load/merge cycle."""

import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import uuid

from google.api_core.exceptions import GoogleAPIError
from google.auth.exceptions import GoogleAuthError
from google.cloud import bigquery

VERSION_ARGUMENTS = {
    "python": "--version",
    "dotnet": "--version",
    "java": "--version",
    "go": "version",
    "node": "--version",
    "cargo": "--version",
    "docker": "--version",
}
# Version-line prefixes for the runtimes SPEC.md pins to a major version.
REQUIRED_VERSION_PREFIXES = {"dotnet": "11.", "java": "openjdk 25", "node": "v24."}

GEMINI_MODEL = "gemini-3.1-flash-lite"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
GEMINI_TIMEOUT_SECONDS = 30
SYNTHESIS_REQUEST = {
    "contents": [{"parts": [{"text": "Invent one Ferengi trade log entry.\nKeep it short."}]}],
    "generationConfig": {
        "maxOutputTokens": 512,
        "thinkingConfig": {"thinkingLevel": "minimal"},
        "responseMimeType": "application/json",
        "responseJsonSchema": {
            "type": "object",
            "properties": {
                "summary": {"type": "string", "maxLength": 120},
                "latinum_net": {"type": "number"},
            },
            "required": ["summary", "latinum_net"],
        },
    },
}

BIGQUERY_LOCATION = "US"
UNIFIED_SCHEMA = [
    bigquery.SchemaField("source_faction", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("source_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("sector", "STRING", mode="REQUIRED"),
]
STAGING_SCHEMA = [*UNIFIED_SCHEMA, bigquery.SchemaField("is_deleted", "BOOL", mode="REQUIRED")]
CREATE_VIEW_SQL = """
CREATE VIEW `{dataset}.faction_summary` AS
SELECT source_faction, COUNT(*) AS record_count
FROM `{dataset}.unified_logs`
GROUP BY source_faction
"""
MERGE_SQL = """
MERGE `{dataset}.unified_logs` AS t
USING `{dataset}.staging_batch` AS s
ON t.source_faction = s.source_faction AND t.source_id = s.source_id
WHEN MATCHED AND s.is_deleted THEN DELETE
WHEN MATCHED THEN UPDATE SET sector = s.sector
WHEN NOT MATCHED AND NOT s.is_deleted THEN
  INSERT (source_faction, source_id, sector) VALUES (s.source_faction, s.source_id, s.sector)
"""
SUMMARY_SQL = "SELECT source_faction, record_count FROM `{dataset}.faction_summary`"


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        sys.exit(f"{name}: environment variable is not set")
    return value


def check_toolchains() -> list[str]:
    gaps = []
    for tool, version_argument in VERSION_ARGUMENTS.items():
        path = shutil.which(tool)
        if path is None:
            gaps.append(f"{tool}: not found on PATH")
            print(f"{tool}: NOT FOUND")
            continue
        completed = subprocess.run([path, version_argument], capture_output=True, text=True, check=True)
        version = completed.stdout.splitlines()[0]
        required = REQUIRED_VERSION_PREFIXES.get(tool, "")
        if version.startswith(required):
            print(f"{tool}: {version}")
            continue
        gaps.append(f"{tool}: found {version!r}, SPEC.md requires {required!r}")
        print(f"{tool}: {version}  <-- GAP, requires {required!r}")
    return gaps


def request_synthesis(api_key: str) -> dict:
    request = urllib.request.Request(
        GEMINI_URL,
        data=json.dumps(SYNTHESIS_REQUEST).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
    )
    try:
        with urllib.request.urlopen(request, timeout=GEMINI_TIMEOUT_SECONDS) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        sys.exit(f"Gemini {GEMINI_MODEL}: HTTP {error.code}: {error.read().decode()}")
    except urllib.error.URLError as error:
        sys.exit(f"Gemini {GEMINI_URL}: {error.reason}")


def check_gemini() -> None:
    reply = request_synthesis(require_env("GEMINI_API_KEY"))
    try:
        finish_reason = reply["candidates"][0]["finishReason"]
        synthesized = json.loads(reply["candidates"][0]["content"]["parts"][0]["text"])
        usage = reply["usageMetadata"]
        token_counts = (usage["promptTokenCount"], usage["candidatesTokenCount"])
    except (KeyError, IndexError, json.JSONDecodeError) as error:
        sys.exit(f"Gemini reply: unexpected shape ({error!r}): {json.dumps(reply)}")
    required_keys = SYNTHESIS_REQUEST["generationConfig"]["responseJsonSchema"]["required"]
    if finish_reason != "STOP" or not set(required_keys) <= synthesized.keys():
        sys.exit(f"Gemini reply: finishReason {finish_reason}, payload {synthesized}")
    if not all(isinstance(count, int) for count in token_counts):
        sys.exit(f"Gemini reply: non-numeric usageMetadata {usage}")
    print(f"Gemini model: {GEMINI_MODEL}")
    print(f"Gemini finishReason: {finish_reason}")
    print(f"Gemini JSON: {json.dumps(synthesized)}")
    print(f"Gemini usageMetadata: {json.dumps(usage)}")


def apply_batch(client: bigquery.Client, dataset: str, staged_row: dict) -> None:
    load_config = bigquery.LoadJobConfig(schema=STAGING_SCHEMA, write_disposition="WRITE_TRUNCATE")
    client.load_table_from_json([staged_row], f"{dataset}.staging_batch", job_config=load_config).result()
    client.query(MERGE_SQL.format(dataset=dataset)).result()


def expect_summary(client: bigquery.Client, dataset: str, expected_count: int) -> bool:
    job = client.query(SUMMARY_SQL.format(dataset=dataset))
    record_count = sum(row.record_count for row in job.result())
    print(f"BigQuery view: record_count={record_count} cache_hit={job.cache_hit} bytes_billed={job.total_bytes_billed}")
    if record_count != expected_count:
        sys.exit(f"BigQuery {dataset}: expected {expected_count} rows after MERGE, found {record_count}")
    return job.cache_hit


def run_merge_cycle(client: bigquery.Client, dataset: str) -> None:
    client.create_table(bigquery.Table(f"{dataset}.unified_logs", schema=UNIFIED_SCHEMA))
    client.query(CREATE_VIEW_SQL.format(dataset=dataset)).result()
    staged_row = {"source_faction": "FERENGI", "source_id": "1", "sector": "Alpha", "is_deleted": False}
    apply_batch(client, dataset, staged_row)
    expect_summary(client, dataset, 1)
    apply_batch(client, dataset, {**staged_row, "is_deleted": True})
    expect_summary(client, dataset, 0)
    if not expect_summary(client, dataset, 0):
        sys.exit(f"BigQuery {dataset}: repeated view query was not served from cache")


def check_bigquery() -> None:
    project = require_env("GCP_PROJECT_ID")
    require_env("GOOGLE_APPLICATION_CREDENTIALS")
    # A uniquely named scratch dataset, so the cleanup can never delete anything this run did not create.
    dataset = f"{project}.subspace_preflight_{uuid.uuid4().hex[:8]}"
    try:
        client = bigquery.Client(project=project, location=BIGQUERY_LOCATION)
        client.create_dataset(dataset)
        try:
            run_merge_cycle(client, dataset)
        finally:
            client.delete_dataset(dataset, delete_contents=True)
    except (GoogleAPIError, GoogleAuthError) as error:
        sys.exit(f"BigQuery project {project}: {error}")


def main() -> None:
    toolchain_gaps = check_toolchains()
    check_gemini()
    check_bigquery()
    if toolchain_gaps:
        sys.exit("Toolchain gaps:\n  " + "\n  ".join(toolchain_gaps))


if __name__ == "__main__":
    main()
