// The Romulan faction service on the shared eight-route contract.

import { randomUUID } from "node:crypto";
import { STATUS_CODES } from "node:http";

import Fastify, { type FastifyError, type FastifyReply, type FastifyRequest } from "fastify";
import pg from "pg";

import { bodyText, commitOnce, findReplay, sendOutcome } from "./idempotency.js";
import {
  DeleteQuery,
  ExplainQuery,
  LogPatch,
  NewLog,
  Problem,
  SynthesizedLog,
  VersionedRequest,
  checkRequest,
  parseLogId,
  readRequestJson,
  type LogRecord,
} from "./models.js";
import * as store from "./store.js";
import {
  CREATE_PROMPT,
  CREATE_PROPERTIES,
  MAX_OUTPUT_TOKENS,
  millisecondsSince,
  synthesize,
  synthesizeEscalation,
  type Synthesis,
} from "./synthesis.js";

// Only containers set LISTEN_HOST; run on the host, the service stays on loopback.
const HOST = process.env.LISTEN_HOST || "127.0.0.1";
const PORT = 8085;
const RUNTIME = "typescript/fastify";
// A connect to a stopped Postgres container can hang instead of being refused.
const CONNECT_TIMEOUT_MS = 2000;
// Node's limit on a request's headers, so every id that arrives reaches the route and a malformed one gets 404.
const LONGEST_ID = 16 * 1024;

declare module "fastify" {
  interface FastifyRequest {
    traceId: string;
  }
}

type LogRoute = { Params: { id: string } };

const missingVariables = ["DATABASE_URL", "GEMINI_API_KEY"].filter((name) => !process.env[name]);
if (missingVariables.length > 0) {
  console.error(`environment variables not set: ${missingVariables.join(", ")}`);
  process.exit(1);
}

const pool = new pg.Pool({
  connectionString: process.env.DATABASE_URL,
  max: 10,
  connectionTimeoutMillis: CONNECT_TIMEOUT_MS,
});
pool.on("connect", (client) => {
  client.on("error", (error) => console.error(`Postgres connection lost: ${error.message}`));
});
// The pool discards a lost idle connection itself, but without a listener its 'error' event ends the process.
pool.on("error", () => {});

const app = Fastify({ routerOptions: { maxParamLength: LONGEST_ID } });
// Bodies are read as text whatever their media type: DELETE and simulated create may declare JSON and send nothing.
app.removeAllContentTypeParsers();
app.addContentTypeParser("*", { parseAs: "buffer" }, async (_request: FastifyRequest, body: Buffer) => {
  try {
    return new TextDecoder("utf-8", { fatal: true }).decode(body);
  } catch {
    throw new Problem(422, "request body is not valid UTF-8");
  }
});

app.decorateRequest("traceId", "");
app.addHook("onRequest", async (request, reply) => {
  request.traceId = (request.headers["x-trace-id"] as string | undefined) || randomUUID();
  reply.header("X-Trace-Id", request.traceId);
});
app.addHook("onRequest", async (request, reply) => {
  reply.header("Access-Control-Allow-Origin", "*").header("Access-Control-Expose-Headers", "X-Trace-Id");
  if (request.method === "OPTIONS" && request.headers["access-control-request-method"]) {
    return reply
      .code(204)
      .header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE")
      .header("Access-Control-Allow-Headers", request.headers["access-control-request-headers"] ?? "*")
      .send();
  }
});

function sendProblem(request: FastifyRequest, reply: FastifyReply, status: number, detail: string): FastifyReply {
  const problem = {
    type: "about:blank",
    // RFC 9110 renamed 422, and Node still reports the old phrase.
    title: status === 422 ? "Unprocessable Content" : STATUS_CODES[status],
    status,
    detail,
    trace_id: request.traceId,
  };
  // Sent as bytes, so Fastify does not append a charset to the media type.
  return reply.code(status).type("application/problem+json").send(Buffer.from(JSON.stringify(problem)));
}

app.setErrorHandler((error: FastifyError | Problem, request, reply) => {
  const status = error.statusCode ?? 500;
  if (status >= 500 && !(error instanceof Problem)) {
    console.error(`${request.method} ${request.url}:`, error);
    return reply.code(500).type("text/plain").send("Internal Server Error");
  }
  return sendProblem(request, reply, status, error.message);
});

app.setNotFoundHandler((request) => {
  throw new Problem(404, `${request.method} ${request.url} does not exist`);
});

app.get("/health", async () => {
  try {
    await pool.query("SELECT 1");
  } catch (error) {
    console.error(`health check: ${(error as Error).message}`);
    throw new Problem(503, "operational data store is unreachable");
  }
  return { status: "healthy" };
});

app.get("/logs", async () => store.fetchLogs(pool));

app.get<LogRoute>("/logs/:id", async (request) => store.fetchLog(pool, parseLogId(request.params.id)));

app.post("/logs", async (request, reply) => {
  const newLog = checkRequest(NewLog, readRequestJson(bodyText(request)));
  return commitOnce(pool, request, reply, 201, (client) => store.createLog(client, newLog, request.traceId));
});

app.patch<LogRoute>("/logs/:id", async (request, reply) => {
  const { version, ...changes } = checkRequest(LogPatch, readRequestJson(bodyText(request)));
  const id = parseLogId(request.params.id);
  return commitOnce(pool, request, reply, 200, (client) =>
    store.changeLog(client, id, version, changes, "PATCH", request.traceId),
  );
});

app.delete<LogRoute>("/logs/:id", async (request, reply) => {
  const { version } = checkRequest(DeleteQuery, request.query);
  const id = parseLogId(request.params.id);
  return commitOnce(pool, request, reply, 200, async (client) => {
    const record = await store.deleteLog(client, id, version, request.traceId);
    return { status: "DELETED", record_id: record.id, version: record.version, trace_id: request.traceId };
  });
});

interface Simulation {
  status: "CREATED" | "ESCALATED";
  synthesis: Synthesis<unknown>;
  startedAt: number;
  persistingSince: number;
  queryPlan: unknown;
}

function executionTrace(traceId: string, record: LogRecord, simulation: Simulation) {
  const { status, synthesis, startedAt, persistingSince, queryPlan } = simulation;
  return {
    trace_id: traceId,
    faction: store.FACTION,
    runtime: RUNTIME,
    total_duration_ms: millisecondsSince(startedAt),
    outcome: { status, record_id: record.id, version: record.version, record },
    plan_nodes: [
      {
        node: "1_LLM_SYNTHESIS",
        duration_ms: synthesis.callMs,
        prompt_tokens: synthesis.promptTokens,
        completion_tokens: synthesis.completionTokens,
        max_output_tokens: MAX_OUTPUT_TOKENS,
      },
      { node: "2_TYPE_BOUNDARY", duration_ms: synthesis.validationMs },
      // An undefined query_plan is left out of the JSON.
      { node: "3_DB_TRANSACTION", duration_ms: millisecondsSince(persistingSince), query_plan: queryPlan },
      // Assimilation is operator-triggered, so queuing does no work here.
      { node: "4_BORG_ASSIMILATION", duration_ms: 0, status: "QUEUED_FOR_MANUAL_BATCH" },
    ],
  };
}

app.post("/simulate/create", async (request, reply) => {
  const startedAt = performance.now();
  const explaining = checkRequest(ExplainQuery, request.query).explain === "true";
  const replay = await findReplay(pool, request);
  if (replay) {
    return sendOutcome(reply, replay);
  }
  const synthesis = await synthesize(CREATE_PROMPT, CREATE_PROPERTIES, SynthesizedLog);
  return commitOnce(pool, request, reply, 201, async (client) => {
    const persistingSince = performance.now();
    const queryPlan = explaining ? await store.explain(client, store.insertStatement(synthesis.log)) : undefined;
    const record = await store.createLog(client, synthesis.log, request.traceId);
    return executionTrace(request.traceId, record, {
      status: "CREATED",
      synthesis,
      startedAt,
      persistingSince,
      queryPlan,
    });
  });
});

// Checked before synthesis, so a doomed request spends no tokens.
async function fetchCurrentLog(id: string, expectedVersion: number): Promise<LogRecord> {
  const current = await store.fetchLog(pool, id);
  if (current.version !== expectedVersion) {
    throw store.staleVersion(current, expectedVersion);
  }
  return current;
}

app.post<LogRoute>("/simulate/escalate/:id", async (request, reply) => {
  const startedAt = performance.now();
  const explaining = checkRequest(ExplainQuery, request.query).explain === "true";
  const { version } = checkRequest(VersionedRequest, readRequestJson(bodyText(request)));
  const id = parseLogId(request.params.id);
  const replay = await findReplay(pool, request);
  if (replay) {
    return sendOutcome(reply, replay);
  }
  const synthesis = await synthesizeEscalation(await fetchCurrentLog(id, version));
  return commitOnce(pool, request, reply, 200, async (client) => {
    const persistingSince = performance.now();
    const statement = store.updateStatement(id, version, synthesis.log);
    const queryPlan = explaining ? await store.explain(client, statement) : undefined;
    const record = await store.changeLog(client, id, version, synthesis.log, "ESCALATE", request.traceId);
    return executionTrace(request.traceId, record, {
      status: "ESCALATED",
      synthesis,
      startedAt,
      persistingSince,
      queryPlan,
    });
  });
});

await app.listen({ host: HOST, port: PORT });
