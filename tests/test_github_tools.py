import httpx
import pytest

from github_tools import GitHubError, list_repos


def fake(status_sequence, body=None):
    calls = {"n": 0}

    def handler(request):
        i = min(calls["n"], len(status_sequence) - 1)
        calls["n"] += 1
        status = status_sequence[i]
        return httpx.Response(status, json=body if status == 200 else {"message": "x"})

    return httpx.MockTransport(handler), calls


def no_sleep(_):
    pass


def test_returns_repo_names():
    transport, _ = fake([200], [{"name": "crackplace"}, {"name": "logonet"}])
    assert list_repos("Monali33-7", transport, no_sleep) == ["crackplace", "logonet"]


def test_retries_on_server_error_then_succeeds():
    transport, calls = fake([500, 503, 200], [{"name": "ok"}])
    assert list_repos("someone", transport, no_sleep) == ["ok"]
    assert calls["n"] == 3


def test_gives_up_after_three_tries():
    transport, calls = fake([500])
    with pytest.raises(GitHubError, match="Gave up after 3 tries"):
        list_repos("someone", transport, no_sleep)
    assert calls["n"] == 3


def test_unauthorized_fails_without_retry():
    transport, calls = fake([401])
    with pytest.raises(GitHubError, match="401"):
        list_repos("someone", transport, no_sleep)
    assert calls["n"] == 1


def test_unknown_user_fails_without_retry():
    transport, calls = fake([404])
    with pytest.raises(GitHubError, match="Not found"):
        list_repos("nobody-here", transport, no_sleep)
    assert calls["n"] == 1


def test_rejects_bad_username_without_calling_api():
    transport, calls = fake([200], [])
    with pytest.raises(GitHubError, match="Invalid"):
        list_repos("../etc", transport, no_sleep)
    assert calls["n"] == 0
