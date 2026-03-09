"""Judge0 HTTP client.

Submits code to the self-hosted Judge0 instance and polls for results.
"""

from __future__ import annotations

import asyncio

import httpx

from config import settings

# Judge0 status ids
_STATUS_PROCESSING = {1, 2}  # In Queue, Processing
_STATUS_ACCEPTED = 3
_STATUS_WRONG_ANSWER = 4
_STATUS_TIME_LIMIT = 5
_STATUS_COMPILE_ERROR = 6
_STATUS_RUNTIME_ERRORS = {7, 8, 9, 10, 11, 12}

_POLL_INTERVAL = 0.5  # seconds
_MAX_POLLS = 20


async def run_code(
    source_code: str,
    language_id: int,
    stdin: str = "",
    expected_output: str = "",
) -> dict:
    """Submit code to Judge0, poll until complete, return raw result dict."""
    payload = {
        "source_code": source_code,
        "language_id": language_id,
        "stdin": stdin,
        "expected_output": expected_output,
    }
    async with httpx.AsyncClient(base_url=settings.JUDGE0_URL, timeout=30.0) as client:
        # Submit
        resp = await client.post("/submissions?base64_encoded=false&wait=false", json=payload)
        resp.raise_for_status()
        token = resp.json()["token"]

        # Poll
        for _ in range(_MAX_POLLS):
            await asyncio.sleep(_POLL_INTERVAL)
            poll = await client.get(
                f"/submissions/{token}?base64_encoded=false&fields=status,stdout,stderr,time,memory,compile_output"
            )
            poll.raise_for_status()
            data = poll.json()
            status_id = data["status"]["id"]
            if status_id not in _STATUS_PROCESSING:
                return data

    # Timed out polling
    return {"status": {"id": -1, "description": "Polling timeout"}, "stdout": None, "stderr": None}


def judge0_result_to_outcome(status_id: int) -> str:
    """Map Judge0 status id to our result string."""
    if status_id == _STATUS_ACCEPTED:
        return "accepted"
    if status_id == _STATUS_WRONG_ANSWER:
        return "wrong_answer"
    if status_id == _STATUS_TIME_LIMIT:
        return "time_limit"
    if status_id == _STATUS_COMPILE_ERROR:
        return "compile_error"
    if status_id in _STATUS_RUNTIME_ERRORS:
        return "runtime_error"
    return "runtime_error"
