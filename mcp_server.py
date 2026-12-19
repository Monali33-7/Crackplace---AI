from mcp.server.fastmcp import FastMCP

from github_tools import GitHubError, list_repos

mcp = FastMCP("crackplace-github")


@mcp.tool()
def list_github_repos(username: str) -> list[str]:
    """List the public repository names of a GitHub user."""
    try:
        return list_repos(username)
    except GitHubError as e:
        return [f"ERROR: {e}"]


if __name__ == "__main__":
    mcp.run()
