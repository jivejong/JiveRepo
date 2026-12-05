BEGIN;

CREATE SCHEMA IF NOT EXISTS bronze;

-- ============================================================================
-- 1. SHARED TRIGGER & CONTROL TABLES
-- ============================================================================

CREATE OR REPLACE FUNCTION bronze.touch_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at := clock_timestamp();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TABLE bronze.idempotency_keys (
    faction          TEXT        NOT NULL,
    idempotency_key  TEXT        NOT NULL,
    request_hash     CHAR(64)    NOT NULL,
    status_code      INT         NOT NULL,
    response_body    JSONB       NOT NULL,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (faction, idempotency_key),
    CONSTRAINT chk_idem_faction CHECK (
        faction IN ('FERENGI', 'FEDERATION', 'CARDASSIAN', 'KLINGON', 'ROMULAN', 'VULCAN')
    )
);

CREATE TABLE bronze.audit_events (
    id               BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    faction          TEXT        NOT NULL,
    entity_id        TEXT        NOT NULL,
    action           TEXT        NOT NULL,
    record_version   BIGINT      NOT NULL,
    trace_id         TEXT        NOT NULL,
    diff_jsonb       JSONB       NOT NULL,
    occurred_at      TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT chk_audit_faction CHECK (
        faction IN ('FERENGI', 'FEDERATION', 'CARDASSIAN', 'KLINGON', 'ROMULAN', 'VULCAN')
    ),
    CONSTRAINT chk_audit_action CHECK (
        action IN ('CREATE', 'ESCALATE', 'PATCH', 'DELETE')
    )
);

CREATE INDEX idx_audit_events_faction_entity
    ON bronze.audit_events (faction, entity_id, record_version);

CREATE INDEX idx_audit_events_occurred
    ON bronze.audit_events (faction, occurred_at);

CREATE TABLE bronze.borg_watermarks (
    faction            TEXT        PRIMARY KEY,
    last_extracted_at  TIMESTAMPTZ NOT NULL DEFAULT '1970-01-01T00:00:00Z',
    last_batch_id      TEXT,
    rows_assimilated   BIGINT      NOT NULL DEFAULT 0,
    updated_at         TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

INSERT INTO bronze.borg_watermarks (faction) VALUES
    ('FERENGI'), ('FEDERATION'), ('CARDASSIAN'),
    ('KLINGON'), ('ROMULAN'), ('VULCAN');

-- ============================================================================
-- 2. FACTION BRONZE TABLES (NATIVE LANGUAGE & DRIVER IDIOMS)
-- ============================================================================

-- 8081: FERENGI ALLIANCE (Python / FastAPI / Pydantic v2 / psycopg v3)
-- Idioms: SERIAL PK, exact NUMERIC(14,2) -> Decimal, JSONB manifest
CREATE TABLE bronze.ferengi_logs (
    id              SERIAL         PRIMARY KEY,
    sector          TEXT           NOT NULL,
    latinum_net     NUMERIC(14, 2) NOT NULL,
    contract_state  TEXT           NOT NULL,
    cargo_manifest  JSONB          NOT NULL DEFAULT '{}'::jsonb,
    summary         TEXT           NOT NULL,
    version         INT            NOT NULL DEFAULT 1,
    created_at      TIMESTAMPTZ    NOT NULL DEFAULT clock_timestamp(),
    updated_at      TIMESTAMPTZ    NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT chk_ferengi_contract CHECK (
        contract_state IN ('NEGOTIATING', 'EXECUTED', 'DISPUTED', 'LIQUIDATED')
    )
);

-- 8082: UNITED FEDERATION (C# .NET 11 / Minimal APIs / Npgsql / Dapper)
-- Idioms: UUID PK, TIMESTAMPTZ -> DateTimeOffset, structured JSONB hail
CREATE TABLE bronze.federation_logs (
    id               UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    sector           TEXT        NOT NULL,
    directive_code   TEXT        NOT NULL,
    alert_condition  TEXT        NOT NULL,
    hail_payload     JSONB       NOT NULL DEFAULT '{}'::jsonb,
    logged_at        TIMESTAMPTZ NOT NULL,
    version          INT         NOT NULL DEFAULT 1,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT chk_federation_alert CHECK (
        alert_condition IN ('GREEN', 'YELLOW', 'RED')
    )
);

-- 8083: CARDASSIAN CENTRAL COMMAND (Java 25 / Spring Boot / JdbcClient)
-- Idioms: BIGINT IDENTITY PK, BIGINT version, strict clearance & SHA-256 hash
CREATE TABLE bronze.cardassian_logs (
    id                   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sector               TEXT        NOT NULL,
    clearance_level      INT         NOT NULL,
    operative_badge      TEXT        NOT NULL,
    audit_hash           CHAR(64)    NOT NULL,
    interrogation_notes  TEXT        NOT NULL,
    version              BIGINT      NOT NULL DEFAULT 1,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT chk_cardassian_clearance CHECK (clearance_level BETWEEN 1 AND 10)
);

-- 8084: KLINGON EMPIRE (Go / net/http / pgx v5 / sqlc)
-- Idioms: Client/service-generated TEXT PK, Unix epoch BIGINT, INT threat 1-10
CREATE TABLE bronze.klingon_logs (
    id             TEXT        PRIMARY KEY,
    sector         TEXT        NOT NULL,
    threat_rating  INT         NOT NULL,
    house_name     TEXT        NOT NULL,
    honor_status   TEXT        NOT NULL,
    battle_epoch   BIGINT      NOT NULL,
    version        INT         NOT NULL DEFAULT 1,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT chk_klingon_threat CHECK (threat_rating BETWEEN 1 AND 10),
    CONSTRAINT chk_klingon_honor  CHECK (
        honor_status IN ('GLORIOUS', 'CONTESTED', 'DISHONORED')
    )
);

-- 8085: ROMULAN STAR EMPIRE (Node.js / TypeScript / Fastify / Zod / pg)
-- Idioms: UUID PK, string-safe NUMERIC(10,4) drift, JSONB telemetry
CREATE TABLE bronze.romulan_logs (
    id              UUID           PRIMARY KEY DEFAULT gen_random_uuid(),
    sector          TEXT           NOT NULL,
    cloak_state     TEXT           NOT NULL,
    subspace_drift  NUMERIC(10, 4) NOT NULL,
    telemetry       JSONB          NOT NULL DEFAULT '{}'::jsonb,
    version         INT            NOT NULL DEFAULT 1,
    created_at      TIMESTAMPTZ    NOT NULL DEFAULT clock_timestamp(),
    updated_at      TIMESTAMPTZ    NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT chk_romulan_cloak CHECK (
        cloak_state IN ('ENGAGED', 'FLUCTUATING', 'DISENGAGED')
    )
);

-- 8086: VULCAN HIGH COMMAND (Rust / axum / sqlx / serde)
-- Idioms: Custom PG ENUM -> Rust enum, DOUBLE PRECISION -> f64, UUID PK
CREATE TYPE bronze.logic_status AS ENUM (
    'OPTIMAL',
    'ANOMALOUS',
    'PARADOXICAL',
    'ILLOGICAL'
);

CREATE TABLE bronze.vulcan_logs (
    id                 UUID                PRIMARY KEY DEFAULT gen_random_uuid(),
    sector             TEXT                NOT NULL,
    logic_state        bronze.logic_status NOT NULL,
    sensor_variance    DOUBLE PRECISION    NOT NULL,
    observation_notes  TEXT                NOT NULL,
    observed_at        TIMESTAMPTZ         NOT NULL,
    version            INT                 NOT NULL DEFAULT 1,
    created_at         TIMESTAMPTZ         NOT NULL DEFAULT clock_timestamp(),
    updated_at         TIMESTAMPTZ         NOT NULL DEFAULT clock_timestamp()
);

-- ============================================================================
-- 3. WATERMARK INDEXES & UPDATE TRIGGERS
-- ============================================================================

CREATE INDEX idx_ferengi_updated    ON bronze.ferengi_logs (updated_at);
CREATE INDEX idx_federation_updated ON bronze.federation_logs (updated_at);
CREATE INDEX idx_cardassian_updated ON bronze.cardassian_logs (updated_at);
CREATE INDEX idx_klingon_updated    ON bronze.klingon_logs (updated_at);
CREATE INDEX idx_romulan_updated    ON bronze.romulan_logs (updated_at);
CREATE INDEX idx_vulcan_updated     ON bronze.vulcan_logs (updated_at);

CREATE TRIGGER trg_ferengi_touch    BEFORE UPDATE ON bronze.ferengi_logs    FOR EACH ROW EXECUTE FUNCTION bronze.touch_updated_at();
CREATE TRIGGER trg_federation_touch BEFORE UPDATE ON bronze.federation_logs FOR EACH ROW EXECUTE FUNCTION bronze.touch_updated_at();
CREATE TRIGGER trg_cardassian_touch BEFORE UPDATE ON bronze.cardassian_logs FOR EACH ROW EXECUTE FUNCTION bronze.touch_updated_at();
CREATE TRIGGER trg_klingon_touch    BEFORE UPDATE ON bronze.klingon_logs    FOR EACH ROW EXECUTE FUNCTION bronze.touch_updated_at();
CREATE TRIGGER trg_romulan_touch    BEFORE UPDATE ON bronze.romulan_logs    FOR EACH ROW EXECUTE FUNCTION bronze.touch_updated_at();
CREATE TRIGGER trg_vulcan_touch     BEFORE UPDATE ON bronze.vulcan_logs     FOR EACH ROW EXECUTE FUNCTION bronze.touch_updated_at();

COMMIT;