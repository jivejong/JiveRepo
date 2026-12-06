"""Explicit SQL for what assimilation reads from Bronze and the watermarks it keeps there."""

from collections import Counter
from datetime import datetime

from psycopg import AsyncConnection

FACTION_TABLES = {
    "FERENGI": "bronze.ferengi_logs",
    "FEDERATION": "bronze.federation_logs",
    "CARDASSIAN": "bronze.cardassian_logs",
    "KLINGON": "bronze.klingon_logs",
    "ROMULAN": "bronze.romulan_logs",
    "VULCAN": "bronze.vulcan_logs",
}
# audit_events comes last because the services write their faction table first; the other order could deadlock.
LOCK_CHANGE_SOURCES = f"LOCK TABLE {', '.join(FACTION_TABLES.values())}, bronze.audit_events IN SHARE MODE"
SELECT_UPSERTS = " UNION ALL ".join(
    f"SELECT '{faction}' AS source_faction, t.id::text AS source_id, t.sector, to_jsonb(t) AS raw_attributes, "
    f"FALSE AS is_deleted FROM {table} t JOIN bronze.borg_watermarks w ON w.faction = '{faction}' "
    "WHERE t.updated_at > w.last_extracted_at"
    for faction, table in FACTION_TABLES.items()
)
SELECT_TOMBSTONES = (
    "SELECT DISTINCT a.faction AS source_faction, a.entity_id AS source_id, NULL AS sector, "
    "NULL::jsonb AS raw_attributes, TRUE AS is_deleted "
    "FROM bronze.audit_events a JOIN bronze.borg_watermarks w USING (faction) "
    "WHERE a.action = 'DELETE' AND a.occurred_at > w.last_extracted_at"
)


async def extract_changes(connection: AsyncConnection) -> tuple[list[dict], datetime]:
    """Rows changed or deleted since each faction's watermark, and the instant they are complete up to."""
    # Waits for writes in flight and holds new ones, so no write can commit later with an earlier timestamp.
    await connection.execute(LOCK_CHANGE_SOURCES)
    upserts = await (await connection.execute(SELECT_UPSERTS)).fetchall()
    tombstones = await (await connection.execute(SELECT_TOMBSTONES)).fetchall()
    clock = await (await connection.execute("SELECT clock_timestamp() AS extracted_at")).fetchone()
    live = {(row["source_faction"], row["source_id"]) for row in upserts}
    # A Klingon id can be deleted and then created again; the live row wins.
    deletions = [row for row in tombstones if (row["source_faction"], row["source_id"]) not in live]
    return upserts + deletions, clock["extracted_at"]


async def advance_watermarks(
    connection: AsyncConnection, extracted_at: datetime, batch_id: str, rows: list[dict]
) -> None:
    rows_by_faction = Counter(row["source_faction"] for row in rows)
    for faction in FACTION_TABLES:
        await connection.execute(
            "UPDATE bronze.borg_watermarks SET last_extracted_at = %s, last_batch_id = %s, "
            "rows_assimilated = rows_assimilated + %s, updated_at = clock_timestamp() WHERE faction = %s",
            (extracted_at, batch_id, rows_by_faction[faction], faction),
        )


async def read_watermarks(connection: AsyncConnection) -> list[dict]:
    cursor = await connection.execute(
        "SELECT faction, last_extracted_at, last_batch_id, rows_assimilated, updated_at "
        "FROM bronze.borg_watermarks ORDER BY faction"
    )
    return await cursor.fetchall()
