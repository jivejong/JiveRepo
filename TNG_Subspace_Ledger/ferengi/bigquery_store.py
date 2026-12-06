"""BigQuery Silver and Gold: a free batch load, one MERGE, and the cached dashboard queries."""

from datetime import datetime

from google.cloud import bigquery

LOCATION = "US"
STAGING_SCHEMA = [
    bigquery.SchemaField("source_faction", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("source_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("sector", "STRING"),
    bigquery.SchemaField("raw_attributes", "JSON"),
    bigquery.SchemaField("is_deleted", "BOOL", mode="REQUIRED"),
]
# A tombstone has no attributes; its computed columns are never written.
MERGE_BATCH = """
MERGE `{silver}.unified_logs` AS t
USING (
  SELECT source_faction, source_id, sector, raw_attributes, is_deleted,
    CASE source_faction
      WHEN 'FERENGI' THEN CASE JSON_VALUE(raw_attributes.contract_state)
        WHEN 'EXECUTED' THEN 'LOW' WHEN 'NEGOTIATING' THEN 'MEDIUM'
        WHEN 'DISPUTED' THEN 'HIGH' WHEN 'LIQUIDATED' THEN 'CRITICAL' END
      WHEN 'FEDERATION' THEN CASE JSON_VALUE(raw_attributes.alert_condition)
        WHEN 'GREEN' THEN 'LOW' WHEN 'YELLOW' THEN 'MEDIUM' WHEN 'RED' THEN 'CRITICAL' END
      WHEN 'CARDASSIAN' THEN CASE
        WHEN INT64(raw_attributes.clearance_level) <= 3 THEN 'LOW'
        WHEN INT64(raw_attributes.clearance_level) <= 6 THEN 'MEDIUM'
        WHEN INT64(raw_attributes.clearance_level) <= 8 THEN 'HIGH'
        ELSE 'CRITICAL' END
      WHEN 'KLINGON' THEN CASE
        WHEN INT64(raw_attributes.threat_rating) <= 3 THEN 'LOW'
        WHEN INT64(raw_attributes.threat_rating) <= 6 THEN 'MEDIUM'
        WHEN INT64(raw_attributes.threat_rating) <= 8 THEN 'HIGH'
        ELSE 'CRITICAL' END
      WHEN 'ROMULAN' THEN CASE JSON_VALUE(raw_attributes.cloak_state)
        WHEN 'ENGAGED' THEN 'LOW' WHEN 'FLUCTUATING' THEN 'HIGH' WHEN 'DISENGAGED' THEN 'CRITICAL' END
      WHEN 'VULCAN' THEN CASE JSON_VALUE(raw_attributes.logic_state)
        WHEN 'OPTIMAL' THEN 'LOW' WHEN 'ANOMALOUS' THEN 'MEDIUM'
        WHEN 'PARADOXICAL' THEN 'HIGH' WHEN 'ILLOGICAL' THEN 'CRITICAL' END
    END AS canonical_severity,
    CASE source_faction
      WHEN 'FEDERATION' THEN TIMESTAMP(JSON_VALUE(raw_attributes.logged_at))
      WHEN 'KLINGON' THEN TIMESTAMP_SECONDS(INT64(raw_attributes.battle_epoch))
      WHEN 'VULCAN' THEN TIMESTAMP(JSON_VALUE(raw_attributes.observed_at))
      ELSE TIMESTAMP(JSON_VALUE(raw_attributes.updated_at))
    END AS unified_timestamp
  FROM `{silver}.staging_batch`
) AS s
ON t.source_faction = s.source_faction AND t.source_id = s.source_id
WHEN MATCHED AND s.is_deleted THEN DELETE
WHEN MATCHED THEN UPDATE SET
  sector = s.sector, canonical_severity = s.canonical_severity,
  unified_timestamp = s.unified_timestamp, raw_attributes = s.raw_attributes
WHEN NOT MATCHED AND NOT s.is_deleted THEN
  INSERT (source_faction, source_id, sector, canonical_severity, unified_timestamp, raw_attributes)
  VALUES (s.source_faction, s.source_id, s.sector, s.canonical_severity, s.unified_timestamp, s.raw_attributes)
"""
DASHBOARD_QUERIES = {
    "unified_logs": (
        "SELECT source_faction, source_id, sector, canonical_severity, unified_timestamp, raw_attributes "
        "FROM `{silver}.unified_logs` ORDER BY unified_timestamp DESC, source_faction, source_id"
    ),
    "counts_by_faction_severity": (
        "SELECT source_faction, canonical_severity, record_count "
        "FROM `{gold}.faction_severity_summary` ORDER BY source_faction, canonical_severity"
    ),
    "assimilation_overview": (
        "SELECT source_faction, record_count, latest_unified_timestamp "
        "FROM `{gold}.assimilation_overview` ORDER BY source_faction"
    ),
}


class Warehouse:
    """The analytical datasets. Every method blocks until BigQuery has finished."""

    def __init__(self, project: str, silver_dataset: str, gold_dataset: str):
        self.client = bigquery.Client(project=project, location=LOCATION)
        self.datasets = {"silver": f"{project}.{silver_dataset}", "gold": f"{project}.{gold_dataset}"}

    def synchronize(self, rows: list[dict]) -> tuple[int, int]:
        """Load the batch, merge it into Silver, and return how many rows were upserted and deleted."""
        if not rows:
            return 0, 0
        staging = f"{self.datasets['silver']}.staging_batch"
        load = bigquery.LoadJobConfig(schema=STAGING_SCHEMA, write_disposition="WRITE_TRUNCATE")
        self.client.load_table_from_json(rows, staging, job_config=load).result()
        merge = self.client.query(MERGE_BATCH.format(**self.datasets))
        merge.result()
        changes = merge.dml_stats
        return changes.inserted_row_count + changes.updated_row_count, changes.deleted_row_count

    def read_dashboard(self) -> dict[str, list[dict]]:
        cached = bigquery.QueryJobConfig(use_query_cache=True)
        results = {}
        for name, query in DASHBOARD_QUERIES.items():
            rows = self.client.query(query.format(**self.datasets), job_config=cached).result()
            results[name] = [as_json_values(row) for row in rows]
        return results


def as_json_values(row: bigquery.Row) -> dict:
    """Timestamps become UTC strings ending in Z; every other column is already a JSON value."""
    return {
        column: value.isoformat().replace("+00:00", "Z") if isinstance(value, datetime) else value
        for column, value in row.items()
    }
