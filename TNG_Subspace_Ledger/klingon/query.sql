-- name: ListLogs :many
SELECT * FROM bronze.klingon_logs ORDER BY id;

-- name: GetLog :one
SELECT * FROM bronze.klingon_logs WHERE id = @id;

-- name: InsertLog :one
INSERT INTO bronze.klingon_logs (id, sector, threat_rating, house_name, honor_status, battle_epoch)
VALUES (@id, @sector, @threat_rating, @house_name, @honor_status, @battle_epoch)
RETURNING *;

-- name: UpdateLog :one
UPDATE bronze.klingon_logs
SET threat_rating = COALESCE(sqlc.narg(threat_rating), threat_rating),
    honor_status = COALESCE(sqlc.narg(honor_status), honor_status),
    battle_epoch = COALESCE(sqlc.narg(battle_epoch), battle_epoch),
    version = version + 1
WHERE id = @id AND version = @expected_version
RETURNING *;

-- name: DeleteLog :one
DELETE FROM bronze.klingon_logs WHERE id = @id AND version = @expected_version RETURNING *;

-- name: AppendAudit :exec
INSERT INTO bronze.audit_events (faction, entity_id, action, record_version, trace_id, diff_jsonb)
VALUES (@faction, @entity_id, @action, @record_version, @trace_id, @diff_jsonb);

-- Held to commit, so a concurrent request with the same key waits and then replays.
-- name: LockIdempotencyKey :exec
SELECT pg_advisory_xact_lock(hashtextextended(@name::text, 0));

-- name: FindSavedOutcome :one
SELECT request_hash, status_code, response_body
FROM bronze.idempotency_keys
WHERE faction = @faction AND idempotency_key = @idempotency_key;

-- name: SaveOutcome :exec
INSERT INTO bronze.idempotency_keys (faction, idempotency_key, request_hash, status_code, response_body)
VALUES (@faction, @idempotency_key, @request_hash, @status_code, @response_body);
