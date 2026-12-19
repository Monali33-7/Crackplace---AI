import time

import httpx

API = "https://api.github.com"
MAX_RETRIES = 3


class GitHubError(Exception):
    pass


def _client(transport=None) -> httpx.Client:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "crackplace-ai"}
    return httpx.Client(base_url=API, headers=headers, timeout=10, transport=transport)


def get_with_retry(client: httpx.Client, path: str, params: dict | None = None, sleep=time.sleep):
    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            response = client.get(path, params=params)
        except httpx.TransportError as e:
            last_error = f"network error: {e}"
        else:
            if response.status_code == 404:
                raise GitHubError(f"Not found: {path}")
            if response.status_code < 500 and response.status_code != 429:
                if response.is_error:
                    raise GitHubError(f"GitHub returned {response.status_code}")
                return response.json()
            last_error = f"GitHub returned {response.status_code}"
        if attempt < MAX_RETRIES - 1:
            sleep(2**attempt)
    raise GitHubError(f"Gave up after {MAX_RETRIES} tries: {last_error}")


def list_repos(username: str, transport=None, sleep=time.sleep) -> list[str]:
    if not username or not username.replace("-", "").isalnum():
        raise GitHubError("Invalid GitHub username.")
    with _client(transport) as client:
        repos = get_with_retry(client, f"/users/{username}/repos", {"per_page": 100}, sleep)
    return [r["name"] for r in repos]
