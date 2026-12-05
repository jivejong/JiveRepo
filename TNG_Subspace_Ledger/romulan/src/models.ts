// Romulan field constraints and record shapes, plus the error every layer raises.

import { z } from "zod";

const CLOAK_STATES = ["ENGAGED", "FLUCTUATING", "DISENGAGED"] as const;
// NUMERIC(10,4): up to 6 whole digits and 4 decimals. Further decimals are refused rather than rounded.
const DRIFT_TEXT = /^-?0*\d{1,6}(\.\d{1,4}0*)?$/;
const LARGEST_INT = 2 ** 31 - 1;
const LOG_ID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

/** A failure that is returned to the caller as RFC 9457 problem details. */
export class Problem extends Error {
  readonly statusCode: number;

  constructor(statusCode: number, detail: string) {
    super(detail);
    this.statusCode = statusCode;
  }
}

export function isJsonObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

const Text = z.string().min(1);
const CloakState = z.enum(CLOAK_STATES);
const Drift = z
  .union([z.string(), z.number()])
  .transform(String)
  .pipe(z.string().regex(DRIFT_TEXT, "needs at most 6 whole digits and 4 decimals"));
// Passed through as parsed: rebuilding the object, as z.record does, would drop a "__proto__" key.
const Telemetry = z.custom<Record<string, unknown>>(isJsonObject, "must be a JSON object");
const Version = z
  .union([z.int(), z.string().regex(/^\d+$/)])
  .transform(Number)
  .pipe(z.int().min(1).max(LARGEST_INT));

export const NewLog = z.strictObject({
  sector: Text,
  cloak_state: CloakState,
  subspace_drift: Drift,
  telemetry: Telemetry.default(() => ({})),
});
export type NewLog = z.infer<typeof NewLog>;

export const VersionedRequest = z.strictObject({ version: Version });

export const LogPatch = VersionedRequest.extend({
  cloak_state: CloakState.optional(),
  subspace_drift: Drift.optional(),
  telemetry: Telemetry.optional(),
}).refine((patch) => Object.keys(patch).length > 1, "an update needs version plus at least one mutable field");
export type LogChanges = Omit<z.infer<typeof LogPatch>, "version">;

export const DeleteQuery = z.object({ version: Version });
export const ExplainQuery = z.object({
  explain: z.string().toLowerCase().pipe(z.enum(["true", "false"])).default("false"),
});

export const SynthesizedEscalation = z.strictObject({
  cloak_state: CloakState,
  subspace_drift: Drift,
  telemetry: z.strictObject({ sensor: Text, reading: z.number() }),
});
export const SynthesizedLog = SynthesizedEscalation.extend({ sector: Text });

export interface LogRecord {
  id: string;
  sector: string;
  cloak_state: string;
  subspace_drift: string;
  telemetry: Record<string, unknown>;
  version: number;
  created_at: Date;
  updated_at: Date;
}

// JavaScript would silently alter such numbers, and Postgres cannot store such text.
function refuseUnstorable(key: string, value: unknown): unknown {
  const inexact =
    typeof value === "number" && (!Number.isFinite(value) || (Number.isInteger(value) && !Number.isSafeInteger(value)));
  if (inexact) {
    throw new RangeError(`the number in ${JSON.stringify(key)} is too large to be held exactly`);
  }
  for (const text of [key, value]) {
    if (typeof text === "string" && (text.includes("\0") || !text.isWellFormed())) {
      throw new RangeError("text must be valid Unicode without NUL characters");
    }
  }
  return value;
}

export function parseJson(text: string): unknown {
  return JSON.parse(text, refuseUnstorable);
}

export function describeIssues(error: z.ZodError): string {
  return error.issues.map((issue) => `${issue.path.join(".") || "value"}: ${issue.message}`).join("; ");
}

export function checkRequest<T>(shape: z.ZodType<T>, value: unknown): T {
  const result = shape.safeParse(value);
  if (!result.success) {
    throw new Problem(422, describeIssues(result.error));
  }
  return result.data;
}

export function readRequestJson(body: string): unknown {
  try {
    return parseJson(body);
  } catch (error) {
    throw new Problem(422, `request body is not valid JSON: ${(error as Error).message}`);
  }
}

export function parseLogId(rawId: string): string {
  if (!LOG_ID.test(rawId)) {
    throw new Problem(404, `Romulan log ${JSON.stringify(rawId)} does not exist`);
  }
  return rawId;
}
