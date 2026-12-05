"""Create the BigQuery Silver tables and Gold views. Safe to run repeatedly."""

import os
import sys

from google.api_core.exceptions import GoogleAPIError
from google.auth.exceptions import GoogleAuthError
from google.cloud import bigquery

BIGQUERY_LOCATION = "US"
REQUIRED_VARIABLES = ("GCP_PROJECT_ID", "GOOGLE_APPLICATION_CREDENTIALS", "BQ_DATASET_SILVER", "BQ_DATASET_GOLD")
DDL_SCRIPT = """
CREATE SCHEMA IF NOT EXISTS `{silver}`;
CREATE SCHEMA IF NOT EXISTS `{gold}`;

CREATE TABLE IF NOT EXISTS `{silver}.staging_batch` (
  source_faction STRING NOT NULL,
  source_id      STRING NOT NULL,
  sector         STRING,
  raw_attributes JSON,
  is_deleted     BOOL NOT NULL
);

CREATE TABLE IF NOT EXISTS `{silver}.unified_logs` (
  source_faction     STRING NOT NULL,
  source_id          STRING NOT NULL,
  sector             STRING NOT NULL,
  canonical_severity STRING NOT NULL,
  unified_timestamp  TIMESTAMP NOT NULL,
  raw_attributes     JSON NOT NULL
);

CREATE OR REPLACE VIEW `{gold}.faction_severity_summary` AS
SELECT source_faction, canonical_severity, COUNT(*) AS record_count
FROM `{silver}.unified_logs`
GROUP BY source_faction, canonical_severity;

CREATE OR REPLACE VIEW `{gold}.assimilation_overview` AS
SELECT source_faction, COUNT(*) AS record_count, MAX(unified_timestamp) AS latest_unified_timestamp
FROM `{silver}.unified_logs`
GROUP BY source_faction;
"""


def main() -> None:
    missing = [name for name in REQUIRED_VARIABLES if not os.environ.get(name)]
    if missing:
        sys.exit(f"environment variables not set: {', '.join(missing)}")
    project = os.environ["GCP_PROJECT_ID"]
    silver = f"{project}.{os.environ['BQ_DATASET_SILVER']}"
    gold = f"{project}.{os.environ['BQ_DATASET_GOLD']}"
    try:
        client = bigquery.Client(project=project, location=BIGQUERY_LOCATION)
        client.query(DDL_SCRIPT.format(silver=silver, gold=gold)).result()
    except (GoogleAPIError, GoogleAuthError) as error:
        sys.exit(f"BigQuery DDL in {silver} and {gold}: {error}")
    print(f"BigQuery objects ready in {silver} and {gold}")


if __name__ == "__main__":
    main()
