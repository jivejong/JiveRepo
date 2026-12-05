// Idempotency-Key handling: a successful mutation and its saved outcome commit together.

import { createHash } from "node:crypto";

import type { FastifyReply, FastifyRequest } from "fastify";
import type pg from "pg";

import { Problem, isJsonObject, readRequestJson } from "./models.js";
import { findSavedOutcome, lockIdempotencyKey, saveOutcome, type SavedOutcome } from "./store.js";

export function bodyText(request: FastifyRequest): string {
  return (request.body as string | undefined) ?? "";
}

function sortKeys(_key: string, value: unknown): unknown {
  if (!isJsonObject(value)) {
    return value;
  }
  const entries = Object.entries(value).sort(([first], [second]) => (first < second ? -1 : 1));
  return Object.fromEntries(entries);
}

function hashRequest(request: FastifyRequest): string {
  const body = bodyText(request);
  const canonicalBody = body ? JSON.stringify(readRequestJson(body), sortKeys) : "";
  const [path, ...query] = request.url.split("?");
  const canonicalRequest = `${request.method}|${path}|${query.join("?")}|${canonicalBody}`;
  return createHash("sha256").update(canonicalRequest).digest("hex");
}

export async function findReplay(
  connection: Pick<pg.ClientBase, "query">,
  request: FastifyRequest,
): Promise<SavedOutcome | undefined> {
  const key = request.headers["idempotency-key"] as string | undefined;
  if (!key) {
    return undefined;
  }
  const saved = await findSavedOutcome(connection, key);
  if (saved && saved.request_hash !== hashRequest(request)) {
    throw new Problem(422, `Idempotency-Key ${JSON.stringify(key)} was already used for a different request`);
  }
  return saved;
}

type Outcome = Pick<SavedOutcome, "status_code" | "response_body">;

export function sendOutcome(reply: FastifyReply, outcome: Outcome): FastifyReply {
  return reply.code(outcome.status_code).send(outcome.response_body);
}

async function inTransaction<T>(pool: pg.Pool, work: (client: pg.PoolClient) => Promise<T>): Promise<T> {
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const result = await work(client);
    await client.query("COMMIT");
    client.release();
    return result;
  } catch (error) {
    // A connection that cannot roll back is discarded instead of returning to the pool.
    try {
      await client.query("ROLLBACK");
      client.release();
    } catch (rollbackError) {
      client.release(rollbackError as Error);
    }
    throw error;
  }
}

/** Runs one mutation and its idempotency record in a single transaction. */
export async function commitOnce(
  pool: pg.Pool,
  request: FastifyRequest,
  reply: FastifyReply,
  statusCode: number,
  mutate: (client: pg.PoolClient) => Promise<object>,
): Promise<FastifyReply> {
  const key = request.headers["idempotency-key"] as string | undefined;
  const outcome = await inTransaction<Outcome>(pool, async (client) => {
    if (key) {
      await lockIdempotencyKey(client, key);
    }
    const replay = await findReplay(client, request);
    if (replay) {
      return replay;
    }
    const fresh = { status_code: statusCode, response_body: await mutate(client) };
    if (key) {
      await saveOutcome(client, key, { ...fresh, request_hash: hashRequest(request) });
    }
    return fresh;
  });
  return sendOutcome(reply, outcome);
}
