"""Shared Gemini generateContent HTTP transport and retry helpers over files_api (stdlib only)."""
import time

import files_api

API_ROOT = "https://generativelanguage.googleapis.com/v1beta"
RETRY_STATUS = (429, 500, 502, 503, 504)
BLOCKED_FINISH_REASONS = ("SAFETY", "BLOCKLIST", "PROHIBITED_CONTENT", "SPII")
THINKING_LEVELS = ("minimal", "low", "medium", "high")


def generate_content_url(model):
    return f"{API_ROOT}/models/{model}:generateContent"


def generate_content_headers(api_key):
    return {"x-goog-api-key": api_key, "Content-Type": "application/json"}


def post_generate_content(model, api_key, payload, *, timeout, http=files_api.http_request, opener=None):
    """POST one generateContent JSON body. Passes opener only when given so fake http callables work."""
    url = generate_content_url(model)
    headers = generate_content_headers(api_key)
    if opener is not None:
        return http("POST", url, headers=headers, data=payload, timeout=timeout, opener=opener)
    return http("POST", url, headers=headers, data=payload, timeout=timeout)


def post_with_retry(model, api_key, payload, *, max_attempts, timeout_fn, retry_delay_fn,
                    http=files_api.http_request, opener=None, sleep=time.sleep, retry_status=RETRY_STATUS):
    """POST with caller-supplied timeout budget and delay schedule. Returns (kind, status, body_or_error)."""
    last = ("timeout", None, None)
    for attempt in range(1, max_attempts + 1):
        timeout = timeout_fn()
        if timeout is None:
            break
        try:
            status, raw = post_generate_content(model, api_key, payload, timeout=timeout, http=http, opener=opener)
        except files_api.TransportError as e:
            last = ("transport", None, str(e))
        else:
            if status == 200 or status not in retry_status:
                return "http", status, raw
            last = ("http", status, raw)
        if attempt < max_attempts:
            sleep(retry_delay_fn(attempt))
    return last
