from typing import Any, Dict, List, Tuple

import requests

from config import get_github_settings


class GithubIssueError(Exception):
    """Custom exception for GitHub issue related errors."""


def split_repo_url(repo_url: str) -> Tuple[str, str]:
    """
    Parse a GitHub repository URL and return (owner, repo_name).

    Accepts forms like:
    - https://github.com/owner/repo
    - http://github.com/owner/repo/
    - git@github.com:owner/repo.git
    """
    cleaned_url = repo_url.strip()
    if not cleaned_url:
        raise GithubIssueError("Repository URL cannot be empty.")

    # Normalize some common Git URL formats.
    if cleaned_url.startswith("git@github.com:"):
        cleaned_url = cleaned_url.replace("git@github.com:", "https://github.com/")

    # Trim trailing ".git" if present.
    if cleaned_url.endswith(".git"):
        cleaned_url = cleaned_url[: -len(".git")]

    # Expect "https://github.com/owner/repo" at this point.
    try:
        parts = cleaned_url.split("github.com/", maxsplit=1)[1].strip("/").split("/")
    except IndexError as exc:
        raise GithubIssueError("Could not parse GitHub repository URL.") from exc

    if len(parts) < 2:
        raise GithubIssueError("GitHub URL should look like https://github.com/owner/repo.")

    owner, repo_name = parts[0], parts[1]
    if not owner or not repo_name:
        raise GithubIssueError("Repository owner or name is missing in the URL.")

    return owner, repo_name


def make_github_headers() -> Dict[str, str]:
    """Build headers for GitHub API calls, using token if available."""
    settings = get_github_settings()
    headers: Dict[str, str] = {
        "Accept": "application/vnd.github+json",
    }
    if settings.get("token"):
        headers["Authorization"] = f"Bearer {settings['token']}"
    return headers


def fetch_issue_with_comments(repo_url: str, issue_number: int) -> Dict[str, Any]:
    """
    Fetch a GitHub issue and its comments.

    Returns a dict with:
        {
            "owner": str,
            "repo": str,
            "issue_number": int,
            "title": str,
            "body": str,
            "comments": List[Dict[str, Any]],
            "html_url": str,
        }
    """
    owner, repo_name = split_repo_url(repo_url)
    headers = make_github_headers()

    base_api = "https://api.github.com"
    issue_url = f"{base_api}/repos/{owner}/{repo_name}/issues/{issue_number}"
    comments_url = f"{issue_url}/comments"

    issue_response = requests.get(issue_url, headers=headers, timeout=20)
    if issue_response.status_code == 404:
        raise GithubIssueError("Issue not found. Please check the repository URL and issue number.")
    if issue_response.status_code == 401:
        raise GithubIssueError("Unauthorized. Check your GITHUB_TOKEN if you are using one.")
    if not issue_response.ok:
        raise GithubIssueError(
            f"Failed to fetch issue from GitHub. Status {issue_response.status_code}: {issue_response.text}"
        )

    issue_json = issue_response.json()

    comments_response = requests.get(comments_url, headers=headers, timeout=20)
    comments: List[Dict[str, Any]] = []
    if comments_response.ok:
        raw_comments = comments_response.json()
        for comment in raw_comments:
            comments.append(
                {
                    "author": (comment.get("user") or {}).get("login"),
                    "body": comment.get("body", ""),
                    "created_at": comment.get("created_at"),
                }
            )

    result: Dict[str, Any] = {
        "owner": owner,
        "repo": repo_name,
        "issue_number": issue_number,
        "title": issue_json.get("title", ""),
        "body": issue_json.get("body") or "",
        "comments": comments,
        "html_url": issue_json.get("html_url", ""),
    }
    return result


