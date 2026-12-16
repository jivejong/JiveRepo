/*
 * receipts.js — idempotency receipts shared by song and setlist writes.
 * A retry that carries the same operation_id returns the stored response; the
 * same id with a different request body is rejected.
 */
const crypto = require("crypto");

const OPERATION_ID = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

function receiptError(status, message) {
  const error = new Error(message);
  error.status = status;
  return error;
}

function canonicalJson(value) {
  if (Array.isArray(value)) return `[${value.map(canonicalJson).join(",")}]`;
  if (value && typeof value === "object") {
    return `{${Object.keys(value).sort().map(key => `${JSON.stringify(key)}:${canonicalJson(value[key])}`).join(",")}}`;
  }
  return JSON.stringify(value);
}

function requireOperationId(value) {
  if (typeof value !== "string" || !OPERATION_ID.test(value)) throw receiptError(400, "operation_id must be a UUID");
}

function hashRequest(request) {
  return crypto.createHash("sha256").update(canonicalJson(request)).digest("hex");
}

// Serializes retries of this operation_id for the transaction, then returns the
// stored response of an earlier identical request, or null when there is none.
async function findReceipt(client, operationId, requestHash) {
  await client.query("SELECT pg_advisory_xact_lock(hashtext($1))", [operationId]);
  const prior = await client.query(
    "SELECT request_hash, response FROM public.mutation_receipts WHERE operation_id = $1", [operationId]);
  if (!prior.rowCount) return null;
  if (prior.rows[0].request_hash !== requestHash) {
    throw receiptError(409, "Operation ID was already used for a different request");
  }
  return prior.rows[0].response;
}

async function saveReceipt(client, { operationId, requestHash, entityType, resourceId, response }) {
  await client.query(
    `INSERT INTO public.mutation_receipts(operation_id,request_hash,entity_type,resource_id,response)
     VALUES($1,$2,$3,$4,$5::jsonb)`,
    [operationId, requestHash, entityType, String(resourceId), JSON.stringify(response)]);
}

module.exports = { canonicalJson, requireOperationId, hashRequest, findReceipt, saveReceipt };
