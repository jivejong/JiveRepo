/**
 * Thin API layer.
 *
 * Every path is relative so Vite's dev proxy forwards it to Spring Boot on 8081 and the browser
 * only ever sees same-origin requests - no CORS handling anywhere in the app or the backend.
 *
 * The important distinction this layer preserves: a non-OK response with a parsed body is not the
 * same as a dead network. The 409 from an invalid stage transition carries the state machine's own
 * account of the refusal, and that message is the point rather than an error to swallow.
 */

const DEFAULT_TIMEOUT_MS = 15_000;
const AI_TIMEOUT_MS = 130_000;

class ApiError extends Error {
  constructor(message, { status = null } = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

async function request(path, { timeoutMs = DEFAULT_TIMEOUT_MS, ...options } = {}) {
  const timeoutSignal = AbortSignal.timeout(timeoutMs);
  const signal = options.signal ? AbortSignal.any([options.signal, timeoutSignal]) : timeoutSignal;
  let response;
  try {
    response = await fetch(path, {
      ...options,
      signal,
      headers: options.body ? { 'Content-Type': 'application/json', ...options.headers } : options.headers,
    });
  } catch (cause) {
    if (cause.name === 'TimeoutError' || (timeoutSignal.aborted && !options.signal?.aborted)) {
      throw new ApiError(`Request timed out after ${Math.round(timeoutMs / 1000)}s`);
    }
    if (cause.name === 'AbortError') throw cause;
    throw new ApiError(`Could not reach the API (${cause.message})`);
  }

  const text = await response.text();
  let body = null;
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = text;
    }
  }

  if (!response.ok) {
    const detail = body && typeof body === 'object' && body.error ? body.error : response.statusText;
    throw new ApiError(`${response.status} ${detail}`, { status: response.status });
  }
  return body;
}

export const api = {
  searchCandidates: (query, signal) =>
    request(query ? `/api/candidates?q=${encodeURIComponent(query)}` : '/api/candidates', { signal }),

  candidate: (candidateId, signal) => request(`/api/candidates/${candidateId}`, { signal }),

  requisitions: (status, signal) => request(`/api/requisitions?status=${status}`, { signal }),

  /** Every field of `fields` is a string from the form; all are trimmed. */
  createRequisition: (fields) =>
    request('/api/requisitions', {
      method: 'POST',
      body: JSON.stringify(fields, (key, value) => (typeof value === 'string' ? value.trim() : value)),
    }),

  cancelRequisition: (requisitionId) =>
    request(`/api/requisitions/${requisitionId}`, {
      method: 'PATCH',
      body: JSON.stringify({ status: 'CANCELLED' }),
    }),

  matches: (requisitionId, signal) =>
    request(`/api/requisitions/${requisitionId}/matches`, { signal }),

  applicants: (requisitionId, signal) =>
    request(`/api/requisitions/${requisitionId}/applications`, { signal }),

  /** Stored interviews, newest first; reading one costs no tokens. */
  mockInterviews: (applicationId) => request(`/api/applications/${applicationId}/mock-interviews`),

  interviewSession: (sessionId) => request(`/api/mock-interviews/${sessionId}`),

  createApplication: (candidateId, requisitionId) =>
    request('/api/applications', {
      method: 'POST',
      body: JSON.stringify({ candidateId, requisitionId }),
    }),

  /** Real Gemini call. Seconds, not milliseconds. */
  aiProfile: (applicationId) =>
    request(`/api/applications/${applicationId}/ai-profile`, {
      method: 'POST',
      timeoutMs: AI_TIMEOUT_MS,
    }),

  /** Real Gemini call, and the slower of the two - a whole interview in one generation. */
  mockInterview: (applicationId) =>
    request(`/api/applications/${applicationId}/mock-interview`, {
      method: 'POST',
      timeoutMs: AI_TIMEOUT_MS,
    }),

  /**
   * Extends a salary offer. Only legal at OFFER; anything else answers 409 from the same state
   * machine that governs transitions. Accepting lands on HIRED, declining on WITHDRAWN.
   */
  extendOffer: (applicationId, offerAmount) =>
    request(`/api/applications/${applicationId}/offer`, {
      method: 'POST',
      body: JSON.stringify({ offerAmount }),
    }),

  /**
   * `toStage` must be the enum constant in upper case - "HIRED", not "Hired". Jackson matches enum
   * names exactly, and the title-case form is rejected with a 400 before it ever reaches the state
   * machine. Verified against the live API.
   */
  transition: (applicationId, toStage, note) =>
    request(`/api/applications/${applicationId}/transition`, {
      method: 'POST',
      body: JSON.stringify({ toStage, note }),
    }),
};

export const STAGE = {
  SOURCED: 'SOURCED',
  SCREENING: 'SCREENING',
  INTERVIEWING: 'INTERVIEWING',
  OFFER: 'OFFER',
  HIRED: 'HIRED',
  REJECTED: 'REJECTED',
  WITHDRAWN: 'WITHDRAWN',
};
