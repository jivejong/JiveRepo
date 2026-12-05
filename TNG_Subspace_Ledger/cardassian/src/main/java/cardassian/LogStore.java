package cardassian;

import java.sql.Types;
import java.util.List;
import java.util.Optional;

import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.SimplePropertySqlParameterSource;
import org.springframework.jdbc.core.namedparam.SqlParameterSource;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/**
 * Explicit SQL for bronze.cardassian_logs, its audit trail and its idempotency keys. Every method runs on the
 * connection of the caller's transaction, when there is one.
 */
@Repository
class LogStore {

    static final String FACTION = "CARDASSIAN";

    record Statement(String sql, SqlParameterSource parameters) {
    }

    record SavedOutcome(String requestHash, int statusCode, String responseBody) {
    }

    private final JdbcClient database;
    private final JsonMapper json;

    LogStore(JdbcClient database, JsonMapper json) {
        this.database = database;
        this.json = json;
    }

    static long parseLogId(String rawId) {
        // Nineteen digits can overflow a BIGINT, and no identity column here will ever reach them.
        if (!rawId.matches("[0-9]{1,18}")) {
            throw new Problem(HttpStatus.NOT_FOUND, "Cardassian log '" + rawId + "' does not exist");
        }
        return Long.parseLong(rawId);
    }

    static Problem staleVersion(LogRecord record, long expectedVersion) {
        return new Problem(HttpStatus.CONFLICT,
                "Cardassian log " + record.id() + " is at version " + record.version() + ", not " + expectedVersion);
    }

    Statement insert(NewLog log) {
        return new Statement(
                "INSERT INTO bronze.cardassian_logs "
                        + "(sector, clearance_level, operative_badge, audit_hash, interrogation_notes) "
                        + "VALUES (:sector, :clearanceLevel, :operativeBadge, :auditHash, :interrogationNotes) "
                        + "RETURNING *",
                new SimplePropertySqlParameterSource(log));
    }

    Statement update(long id, long expectedVersion, LogChanges changes) {
        return new Statement(
                "UPDATE bronze.cardassian_logs SET "
                        + "clearance_level = COALESCE(:clearanceLevel, clearance_level), "
                        + "audit_hash = COALESCE(:auditHash, audit_hash), "
                        + "interrogation_notes = COALESCE(:interrogationNotes, interrogation_notes), "
                        + "version = version + 1 "
                        + "WHERE id = :id AND version = :expectedVersion RETURNING *",
                new MapSqlParameterSource()
                        .addValue("id", id)
                        .addValue("expectedVersion", expectedVersion)
                        .addValue("clearanceLevel", changes.clearanceLevel(), Types.INTEGER)
                        .addValue("auditHash", changes.auditHash(), Types.VARCHAR)
                        .addValue("interrogationNotes", changes.interrogationNotes(), Types.VARCHAR));
    }

    JsonNode explain(Statement statement) {
        // Without ANALYZE the statement is only planned, never executed.
        String plan = database.sql("EXPLAIN (FORMAT JSON) " + statement.sql())
                .paramSource(statement.parameters())
                .query(String.class)
                .single();
        return json.readTree(plan);
    }

    List<LogRecord> fetchLogs() {
        return database.sql("SELECT * FROM bronze.cardassian_logs ORDER BY id").query(LogRecord.class).list();
    }

    LogRecord fetchLog(long id) {
        return database.sql("SELECT * FROM bronze.cardassian_logs WHERE id = :id")
                .param("id", id)
                .query(LogRecord.class)
                .optional()
                .orElseThrow(() -> new Problem(HttpStatus.NOT_FOUND, "Cardassian log " + id + " does not exist"));
    }

    LogRecord createLog(NewLog log, String traceId) {
        Statement statement = insert(log);
        LogRecord record = database.sql(statement.sql())
                .paramSource(statement.parameters())
                .query(LogRecord.class)
                .single();
        appendAudit(record, "CREATE", traceId, log);
        return record;
    }

    LogRecord changeLog(long id, long expectedVersion, LogChanges changes, String action, String traceId) {
        Statement statement = update(id, expectedVersion, changes);
        LogRecord record = database.sql(statement.sql())
                .paramSource(statement.parameters())
                .query(LogRecord.class)
                .optional()
                .orElseThrow(() -> staleVersion(fetchLog(id), expectedVersion));
        appendAudit(record, action, traceId, changes);
        return record;
    }

    LogRecord deleteLog(long id, long expectedVersion, String traceId) {
        LogRecord record = database
                .sql("DELETE FROM bronze.cardassian_logs WHERE id = :id AND version = :expectedVersion RETURNING *")
                .param("id", id)
                .param("expectedVersion", expectedVersion)
                .query(LogRecord.class)
                .optional()
                .orElseThrow(() -> staleVersion(fetchLog(id), expectedVersion));
        appendAudit(record, "DELETE", traceId, record);
        return record;
    }

    private void appendAudit(LogRecord record, String action, String traceId, Object diff) {
        database.sql("INSERT INTO bronze.audit_events "
                        + "(faction, entity_id, action, record_version, trace_id, diff_jsonb) "
                        + "VALUES (:faction, :entityId, :action, :version, :traceId, CAST(:diff AS jsonb))")
                .param("faction", FACTION)
                .param("entityId", String.valueOf(record.id()))
                .param("action", action)
                .param("version", record.version())
                .param("traceId", traceId)
                .param("diff", json.writeValueAsString(diff))
                .update();
    }

    // Held to commit, so a concurrent request with the same key waits and then replays.
    void lockIdempotencyKey(String key) {
        database.sql("SELECT pg_advisory_xact_lock(hashtextextended(:name, 0))")
                .param("name", FACTION + ":" + key)
                .query()
                .listOfRows();
    }

    Optional<SavedOutcome> findSavedOutcome(String key) {
        return database.sql("SELECT request_hash, status_code, response_body FROM bronze.idempotency_keys "
                        + "WHERE faction = :faction AND idempotency_key = :key")
                .param("faction", FACTION)
                .param("key", key)
                .query(SavedOutcome.class)
                .optional();
    }

    void saveOutcome(String key, SavedOutcome outcome) {
        database.sql("INSERT INTO bronze.idempotency_keys "
                        + "(faction, idempotency_key, request_hash, status_code, response_body) "
                        + "VALUES (:faction, :key, :requestHash, :statusCode, CAST(:responseBody AS jsonb))")
                .param("faction", FACTION)
                .param("key", key)
                .param("requestHash", outcome.requestHash())
                .param("statusCode", outcome.statusCode())
                .param("responseBody", outcome.responseBody())
                .update();
    }
}
