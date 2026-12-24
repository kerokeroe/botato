from types import SimpleNamespace

import httpx
import openai
import pytest

from main import RETRY_DELAYS_SECONDS, create_with_retry

REQUEST = httpx.Request("POST", "https://example.invalid/chat/completions")


def rate_limit_error():
    response = httpx.Response(429, request=REQUEST)
    return openai.RateLimitError("rate limited", response=response, body=None)


def auth_error():
    response = httpx.Response(401, request=REQUEST)
    return openai.AuthenticationError("bad key", response=response, body=None)


def make_client(outcomes):
    """A fake client whose create() raises or returns the outcomes in order."""
    calls = []

    def create(**request):
        calls.append(request)
        outcome = outcomes[len(calls) - 1]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    client = SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=create))
    )
    return client, calls


def test_retries_rate_limit_then_succeeds():
    client, calls = make_client([rate_limit_error(), rate_limit_error(), "answer"])
    waits = []

    result = create_with_retry(client, sleep=waits.append, model="m")

    assert result == "answer"
    assert len(calls) == 3
    assert waits == list(RETRY_DELAYS_SECONDS[:2])


def test_gives_up_after_last_retry():
    tries = len(RETRY_DELAYS_SECONDS) + 1
    client, calls = make_client([rate_limit_error()] * tries)
    waits = []

    with pytest.raises(openai.RateLimitError):
        create_with_retry(client, sleep=waits.append, model="m")

    assert len(calls) == tries
    assert waits == list(RETRY_DELAYS_SECONDS)


def test_does_not_retry_bad_api_key():
    client, calls = make_client([auth_error()])
    waits = []

    with pytest.raises(openai.AuthenticationError):
        create_with_retry(client, sleep=waits.append, model="m")

    assert len(calls) == 1
    assert waits == []
