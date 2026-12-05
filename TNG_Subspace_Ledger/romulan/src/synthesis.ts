// Direct HTTPS synthesis with Gemini. Any unusable outcome becomes an upstream Problem.

import { z } from "zod";

import { Problem, SynthesizedEscalation, describeIssues, parseJson, type LogRecord } from "./models.js";

const MODEL = "gemini-3.1-flash-lite";
const DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com";
export const MAX_OUTPUT_TOKENS = 512;
const TIMEOUT_MS = 30_000;

const ESCALATION_PROPERTIES = {
  cloak_state: { type: "string", enum: SynthesizedEscalation.shape.cloak_state.options },
  subspace_drift: { type: "number" },
  telemetry: {
    type: "object",
    properties: { sensor: { type: "string", maxLength: 40 }, reading: { type: "number" } },
    required: ["sensor", "reading"],
  },
};
export const CREATE_PROPERTIES = { sector: { type: "string", maxLength: 40 }, ...ESCALATION_PROPERTIES };
export const CREATE_PROMPT =
  "Invent one Romulan sensor log entry.\nBe brief; subspace_drift is below 1000000 with at most 4 decimals.";
const ESCALATION_PROMPT =
  "Escalate this Romulan sensor log: raise the stakes with a new cloak_state, subspace_drift " +
  "(below 1000000, at most 4 decimals) and telemetry. Be brief.\n";

const GeminiReply = z.object({
  candidates: z
    .array(
      z.object({
        finishReason: z.string(),
        content: z.object({ parts: z.array(z.object({ text: z.string() })) }).optional(),
      }),
    )
    .min(1),
  usageMetadata: z.object({ promptTokenCount: z.int(), candidatesTokenCount: z.int() }),
});

export interface Synthesis<T> {
  log: T;
  promptTokens: number;
  completionTokens: number;
  callMs: number;
  validationMs: number;
}

export function millisecondsSince(start: number): number {
  return Math.round((performance.now() - start) * 1000) / 1000;
}

export function synthesizeEscalation(current: LogRecord): Promise<Synthesis<z.infer<typeof SynthesizedEscalation>>> {
  const { sector, cloak_state, subspace_drift, telemetry } = current;
  const prompt = ESCALATION_PROMPT + JSON.stringify({ sector, cloak_state, subspace_drift, telemetry });
  return synthesize(prompt, ESCALATION_PROPERTIES, SynthesizedEscalation);
}

export async function synthesize<T>(prompt: string, properties: object, shape: z.ZodType<T>): Promise<Synthesis<T>> {
  const calledAt = performance.now();
  const reply = await postToGemini(prompt, properties);
  const callMs = millisecondsSince(calledAt);
  const receivedAt = performance.now();
  const parsed = parseReply(reply, shape);
  return { ...parsed, callMs, validationMs: millisecondsSince(receivedAt) };
}

async function postToGemini(prompt: string, properties: object): Promise<string> {
  const baseUrl = process.env.GEMINI_API_BASE_URL || DEFAULT_BASE_URL;
  const body = {
    contents: [{ parts: [{ text: prompt }] }],
    generationConfig: {
      maxOutputTokens: MAX_OUTPUT_TOKENS,
      thinkingConfig: { thinkingLevel: "minimal" },
      responseMimeType: "application/json",
      responseJsonSchema: { type: "object", properties, required: Object.keys(properties) },
    },
  };
  let response: Response;
  try {
    response = await fetch(`${baseUrl}/v1beta/models/${MODEL}:generateContent`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "x-goog-api-key": process.env.GEMINI_API_KEY! },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
  } catch (error) {
    const cause = (error as Error).cause ?? error;
    throw new Problem(503, `Gemini ${MODEL} is unreachable: ${cause}`);
  }
  if (!response.ok) {
    const status = response.status === 429 || response.status === 503 ? 503 : 502;
    throw new Problem(status, `Gemini ${MODEL} returned HTTP ${response.status}`);
  }
  return readReply(response);
}

async function readReply(response: Response): Promise<string> {
  try {
    return await response.text();
  } catch (error) {
    const status = (error as Error).name === "TimeoutError" ? 503 : 502;
    throw new Problem(status, `Gemini ${MODEL} sent a broken HTTP reply: ${error}`);
  }
}

function parseReply<T>(reply: string, shape: z.ZodType<T>) {
  try {
    const envelope = GeminiReply.parse(JSON.parse(reply));
    const [candidate] = envelope.candidates;
    if (candidate.finishReason !== "STOP") {
      throw new Problem(502, `Gemini ${MODEL} did not finish: ${candidate.finishReason}`);
    }
    return {
      log: shape.parse(parseJson(candidate.content?.parts[0]?.text ?? "")),
      promptTokens: envelope.usageMetadata.promptTokenCount,
      completionTokens: envelope.usageMetadata.candidatesTokenCount,
    };
  } catch (error) {
    if (error instanceof Problem) {
      throw error;
    }
    const cause = error instanceof z.ZodError ? describeIssues(error) : (error as Error).message;
    throw new Problem(502, `Gemini ${MODEL} returned an invalid payload: ${cause}`);
  }
}
