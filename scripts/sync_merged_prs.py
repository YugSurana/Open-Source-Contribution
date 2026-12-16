#!/usr/bin/env python3
"""
Sync merged GitHub Pull Requests and document each one as a richly formatted
Markdown file inside `contributions/`.

Pipeline:
1. State Tracking via `last_sync.txt` (ISO-8601 UTC timestamp).
2. PR & Linked Issue Discovery via GitHub GraphQL API (with pagination, rate-limit
   retries, and deleted-user `ghost` fallback).
3. Strict-Scope AI Summary via `google-genai` (`gemini-2.5-flash`) summarizing ONLY
   linked Issue description(s) and the PR description.
4. Side-by-Side Code Comparison (`Before (Base)` | `After (Merged)`) with aligned
   line numbers, per-hunk `gemini-2.5-flash` rationale blockquotes, and collapsible
   red/green unified diff blocks per file.
5. 100% Verbatim Discussion Thread merging linked issue comments, general PR
   comments, top-level review bodies, and inline review comments chronologically.
6. Output saved to `contributions/YYYY-MM-DD_<owner>_<repo>_PR<number>.md`.
"""

from __future__ import annotations

import html
import json
import logging
import os
import random
import re
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from google import genai
from google.genai import types

# ---------------------------------------------------------------------------
# Configuration & Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
LAST_SYNC_PATH = REPO_ROOT / "last_sync.txt"
CONTRIBUTIONS_DIR = REPO_ROOT / "contributions"

DEFAULT_LAST_SYNC = "2026-01-01T00:00:00Z"
GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"
GITHUB_REST_BASE = "https://api.github.com"
GEMINI_MODEL = "gemini-2.5-flash"

MAX_HTTP_RETRIES = 5
MAX_GEMINI_RETRIES = 6
GEMINI_MIN_INTERVAL_SEC = float(os.environ.get("GEMINI_MIN_INTERVAL_SEC", "0.75"))
MAX_HUNK_PROMPT_CHARS = 12000
MAX_FILE_DIFF_LINES_FOR_INLINE = 400
MAX_COLLAPSIBLE_DIFF_CHARS = 25000

SKIPPED_LOCK_OR_DATA_FILENAMES: set[str] = {
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "cargo.lock",
    "poetry.lock",
    "pipfile.lock",
    "composer.lock",
    "gemfile.lock",
    "go.sum",
    "uv.lock",
    "bun.lock",
    "bun.lockb",
}

SKIPPED_DATA_OR_GENERATED_SUFFIXES: tuple[str, ...] = (
    ".csv",
    ".tsv",
    ".parquet",
    ".min.js",
    ".min.css",
    ".map",
    ".snap",
    ".lock",
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%SZ",
)
logger = logging.getLogger("sync_merged_prs")


# ---------------------------------------------------------------------------
# Language Detection for `<pre lang="...">`
# ---------------------------------------------------------------------------

EXTENSION_LANG_MAP: dict[str, str] = {
    ".py": "python",
    ".pyi": "python",
    ".pyw": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".jsx": "jsx",
    ".ts": "typescript",
    ".mts": "typescript",
    ".cts": "typescript",
    ".tsx": "tsx",
    ".rs": "rust",
    ".go": "go",
    ".java": "java",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    ".hh": "cpp",
    ".hxx": "cpp",
    ".cs": "csharp",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".scala": "scala",
    ".sh": "bash",
    ".bash": "bash",
    ".zsh": "bash",
    ".ps1": "powershell",
    ".psm1": "powershell",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".json": "json",
    ".jsonc": "json",
    ".toml": "toml",
    ".ini": "ini",
    ".cfg": "ini",
    ".xml": "xml",
    ".svg": "xml",
    ".plist": "xml",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".scss": "scss",
    ".sass": "sass",
    ".less": "less",
    ".sql": "sql",
    ".md": "markdown",
    ".mdx": "markdown",
    ".markdown": "markdown",
    ".rst": "rst",
    ".tf": "hcl",
    ".hcl": "hcl",
    ".vue": "vue",
    ".svelte": "svelte",
    ".dart": "dart",
    ".lua": "lua",
    ".r": "r",
    ".zig": "zig",
    ".ex": "elixir",
    ".exs": "elixir",
    ".erl": "erlang",
    ".hrl": "erlang",
    ".hs": "haskell",
    ".clj": "clojure",
    ".cljs": "clojure",
    ".proto": "protobuf",
    ".graphql": "graphql",
    ".gql": "graphql",
    ".cmake": "cmake",
    ".gradle": "groovy",
    ".groovy": "groovy",
    ".sol": "solidity",
    ".nix": "nix",
    ".jl": "julia",
}

SPECIAL_FILENAME_LANG_MAP: dict[str, str] = {
    "dockerfile": "dockerfile",
    "makefile": "makefile",
    "gnumakefile": "makefile",
    "cmakelists.txt": "cmake",
    "gemfile": "ruby",
    "rakefile": "ruby",
    "jenkinsfile": "groovy",
    "vagrantfile": "ruby",
    ".bashrc": "bash",
    ".zshrc": "bash",
    ".bash_profile": "bash",
}


def detect_language(filepath: str) -> str:
    """Map a repository file path to a GitHub Linguist syntax identifier."""
    name = Path(filepath).name
    lower_name = name.lower()
    if lower_name in SPECIAL_FILENAME_LANG_MAP:
        return SPECIAL_FILENAME_LANG_MAP[lower_name]
    if lower_name.startswith("dockerfile"):
        return "dockerfile"
    suffix = Path(name).suffix.lower()
    return EXTENSION_LANG_MAP.get(suffix, "text")


# ---------------------------------------------------------------------------
# Timestamp & State Tracking Helpers
# ---------------------------------------------------------------------------


def parse_iso_timestamp(value: str) -> datetime:
    """Parse a GitHub ISO-8601 timestamp (e.g. `2026-01-01T00:00:00Z`) to UTC datetime."""
    cleaned = value.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def read_last_sync(path: Path = LAST_SYNC_PATH) -> str:
    """Read last sync timestamp from `last_sync.txt`, falling back to default."""
    if not path.exists():
        logger.info("last_sync.txt not found; defaulting to %s", DEFAULT_LAST_SYNC)
        return DEFAULT_LAST_SYNC
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        logger.info("last_sync.txt is empty; defaulting to %s", DEFAULT_LAST_SYNC)
        return DEFAULT_LAST_SYNC
    try:
        parse_iso_timestamp(raw)
    except ValueError:
        logger.warning(
            "Invalid timestamp '%s' in last_sync.txt; defaulting to %s",
            raw,
            DEFAULT_LAST_SYNC,
        )
        return DEFAULT_LAST_SYNC
    return raw


def write_last_sync(timestamp: str, path: Path = LAST_SYNC_PATH) -> None:
    """Persist the latest processed `mergedAt` ISO timestamp to `last_sync.txt`."""
    path.write_text(f"{timestamp.strip()}\n", encoding="utf-8")


def extract_author(node: dict[str, Any] | None) -> str:
    """Safely extract GitHub username, falling back to 'ghost' for deleted users."""
    if not isinstance(node, dict):
        return "ghost"
    author = node.get("author")
    if isinstance(author, dict):
        login = author.get("login")
        if isinstance(login, str) and login.strip():
            return login.strip()
    return "ghost"


def sanitize_filename_component(value: str) -> str:
    """Ensure owner/repo components are safe across POSIX and Windows filesystems."""
    return re.sub(r"[^A-Za-z0-9._-]", "_", value)


# ---------------------------------------------------------------------------
# GitHub GraphQL Queries
# ---------------------------------------------------------------------------

SEARCH_MERGED_PRS_QUERY = """
query SearchMergedPRs($searchQuery: String!, $cursor: String) {
  search(query: $searchQuery, type: ISSUE, first: 10, after: $cursor) {
    issueCount
    pageInfo {
      hasNextPage
      endCursor
    }
    nodes {
      ... on PullRequest {
        id
        number
        title
        url
        mergedAt
        createdAt
        body
        baseRefName
        headRefName
        additions
        deletions
        changedFiles
        author {
          login
        }
        repository {
          nameWithOwner
          name
          url
          owner {
            login
          }
        }
        comments(first: 100) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            id
            body
            createdAt
            url
            author {
              login
            }
          }
        }
        reviews(first: 50) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            id
            body
            state
            submittedAt
            createdAt
            url
            author {
              login
            }
            comments(first: 50) {
              pageInfo {
                hasNextPage
                endCursor
              }
              nodes {
                id
                body
                path
                line
                originalLine
                createdAt
                url
                author {
                  login
                }
              }
            }
          }
        }
        closingIssuesReferences(first: 10) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            id
            number
            title
            url
            body
            createdAt
            author {
              login
            }
            comments(first: 100) {
              pageInfo {
                hasNextPage
                endCursor
              }
              nodes {
                id
                body
                createdAt
                url
                author {
                  login
                }
              }
            }
          }
        }
      }
    }
  }
}
"""

PAGINATE_PR_COMMENTS_QUERY = """
query PaginatePRComments($nodeId: ID!, $cursor: String!) {
  node(id: $nodeId) {
    ... on PullRequest {
      comments(first: 100, after: $cursor) {
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          id
          body
          createdAt
          url
          author {
            login
          }
        }
      }
    }
  }
}
"""

PAGINATE_PR_REVIEWS_QUERY = """
query PaginatePRReviews($nodeId: ID!, $cursor: String!) {
  node(id: $nodeId) {
    ... on PullRequest {
      reviews(first: 50, after: $cursor) {
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          id
          body
          state
          submittedAt
          createdAt
          url
          author {
            login
          }
          comments(first: 50) {
            pageInfo {
              hasNextPage
              endCursor
            }
            nodes {
              id
              body
              path
              line
              originalLine
              createdAt
              url
              author {
                login
              }
            }
          }
        }
      }
    }
  }
}
"""

PAGINATE_REVIEW_INLINE_COMMENTS_QUERY = """
query PaginateReviewInlineComments($nodeId: ID!, $cursor: String!) {
  node(id: $nodeId) {
    ... on PullRequestReview {
      comments(first: 100, after: $cursor) {
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          id
          body
          path
          line
          originalLine
          createdAt
          url
          author {
            login
          }
        }
      }
    }
  }
}
"""

PAGINATE_CLOSING_ISSUES_QUERY = """
query PaginateClosingIssues($nodeId: ID!, $cursor: String!) {
  node(id: $nodeId) {
    ... on PullRequest {
      closingIssuesReferences(first: 25, after: $cursor) {
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          id
          number
          title
          url
          body
          createdAt
          author {
            login
          }
          comments(first: 100) {
            pageInfo {
              hasNextPage
              endCursor
            }
            nodes {
              id
              body
              createdAt
              url
              author {
                login
              }
            }
          }
        }
      }
    }
  }
}
"""

PAGINATE_ISSUE_COMMENTS_QUERY = """
query PaginateIssueComments($nodeId: ID!, $cursor: String!) {
  node(id: $nodeId) {
    ... on Issue {
      comments(first: 100, after: $cursor) {
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          id
          body
          createdAt
          url
          author {
            login
          }
        }
      }
    }
  }
}
"""

VIEWER_LOGIN_QUERY = """
query ViewerLogin {
  viewer {
    login
  }
}
"""


# ---------------------------------------------------------------------------
# GitHub API Client (GraphQL + REST with Rate-Limit & Retry Handling)
# ---------------------------------------------------------------------------


class GitHubClient:
    """Resilient GitHub GraphQL and REST client with automatic rate-limit retries."""

    def __init__(self, token: str) -> None:
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "merged-pr-contributions-tracker",
            }
        )

    def _compute_rate_limit_wait(self, response: requests.Response, attempt: int) -> float:
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return min(float(retry_after) + 1.0, 300.0)
            except ValueError:
                pass

        remaining = response.headers.get("X-RateLimit-Remaining")
        reset_ts = response.headers.get("X-RateLimit-Reset")
        if remaining == "0" and reset_ts:
            try:
                wait_seconds = max(1.0, float(reset_ts) - time.time() + 2.0)
                return min(wait_seconds, 600.0)
            except ValueError:
                pass

        base = min(2 ** attempt, 60)
        return float(base) + random.uniform(0.25, 1.25)

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        json_body: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        allow_statuses: set[int] | None = None,
    ) -> requests.Response:
        """Execute an HTTP request with retry and GitHub primary/secondary rate-limit handling."""
        allowed = allow_statuses or set()
        last_exc: Exception | None = None

        for attempt in range(1, MAX_HTTP_RETRIES + 1):
            try:
                resp = self.session.request(
                    method,
                    url,
                    headers=headers,
                    json=json_body,
                    params=params,
                    timeout=45,
                )
            except requests.RequestException as exc:
                last_exc = exc
                wait = min(2 ** attempt, 60) + random.uniform(0.2, 1.0)
                logger.warning(
                    "GitHub network error (%s) on attempt %d/%d; retrying in %.1fs...",
                    exc,
                    attempt,
                    MAX_HTTP_RETRIES,
                    wait,
                )
                time.sleep(wait)
                continue

            if resp.status_code in allowed:
                return resp

            is_rate_limited = resp.status_code == 429 or (
                resp.status_code == 403
                and (
                    resp.headers.get("X-RateLimit-Remaining") == "0"
                    or "Retry-After" in resp.headers
                    or "rate limit" in resp.text.lower()
                )
            )
            if is_rate_limited or resp.status_code in {500, 502, 503, 504}:
                if attempt == MAX_HTTP_RETRIES:
                    resp.raise_for_status()
                wait = self._compute_rate_limit_wait(resp, attempt)
                logger.warning(
                    "GitHub HTTP %d on %s (attempt %d/%d); sleeping %.1fs...",
                    resp.status_code,
                    url,
                    attempt,
                    MAX_HTTP_RETRIES,
                    wait,
                )
                time.sleep(wait)
                continue

            resp.raise_for_status()
            return resp

        raise RuntimeError(f"GitHub request to {url} failed after {MAX_HTTP_RETRIES} retries") from last_exc

    def graphql(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute a GraphQL query with GraphQL-level rate-limit retry support."""
        for attempt in range(1, MAX_HTTP_RETRIES + 1):
            resp = self.request(
                "POST",
                GITHUB_GRAPHQL_URL,
                headers={"Accept": "application/vnd.github+json"},
                json_body={"query": query, "variables": variables or {}},
            )
            payload = resp.json()
            errors = payload.get("errors")
            if errors:
                err_text = " | ".join(str(e.get("message", e)) for e in errors)
                err_types = {str(e.get("type", "")).upper() for e in errors}
                if "RATE_LIMITED" in err_types or "rate limit" in err_text.lower():
                    if attempt < MAX_HTTP_RETRIES:
                        wait = self._compute_rate_limit_wait(resp, attempt)
                        logger.warning(
                            "GitHub GraphQL rate limit (%s); sleeping %.1fs (attempt %d/%d)...",
                            err_text,
                            wait,
                            attempt,
                            MAX_HTTP_RETRIES,
                        )
                        time.sleep(wait)
                        continue
                raise RuntimeError(f"GitHub GraphQL error: {err_text}")

            data = payload.get("data")
            if not isinstance(data, dict):
                raise RuntimeError(f"Unexpected GraphQL response payload: {payload}")
            return data

        raise RuntimeError("GitHub GraphQL query exhausted retries")

    def get_viewer_login(self) -> str:
        data = self.graphql(VIEWER_LOGIN_QUERY)
        login = ((data.get("viewer") or {}).get("login") or "").strip()
        if not login:
            raise RuntimeError("Could not determine authenticated GitHub username from TRACKER_PAT")
        return login

    def _hydrate_paginated_pr(self, pr: dict[str, Any]) -> dict[str, Any]:
        """Fetch any additional pages for PR comments, reviews, inline comments, and linked issues."""
        pr_id = pr["id"]

        # 1. PR general comments
        comments_conn = pr.get("comments") or {}
        pr_comments = [n for n in (comments_conn.get("nodes") or []) if isinstance(n, dict)]
        page_info = comments_conn.get("pageInfo") or {}
        while page_info.get("hasNextPage") and page_info.get("endCursor"):
            data = self.graphql(
                PAGINATE_PR_COMMENTS_QUERY,
                {"nodeId": pr_id, "cursor": page_info["endCursor"]},
            )
            conn = ((data.get("node") or {}).get("comments")) or {}
            pr_comments.extend(n for n in (conn.get("nodes") or []) if isinstance(n, dict))
            page_info = conn.get("pageInfo") or {}
        pr["all_comments"] = pr_comments

        # 2. PR reviews + nested inline comments
        reviews_conn = pr.get("reviews") or {}
        reviews = [n for n in (reviews_conn.get("nodes") or []) if isinstance(n, dict)]
        rev_page = reviews_conn.get("pageInfo") or {}
        while rev_page.get("hasNextPage") and rev_page.get("endCursor"):
            data = self.graphql(
                PAGINATE_PR_REVIEWS_QUERY,
                {"nodeId": pr_id, "cursor": rev_page["endCursor"]},
            )
            conn = ((data.get("node") or {}).get("reviews")) or {}
            reviews.extend(n for n in (conn.get("nodes") or []) if isinstance(n, dict))
            rev_page = conn.get("pageInfo") or {}

        for review in reviews:
            rc_conn = review.get("comments") or {}
            inline_comments = [n for n in (rc_conn.get("nodes") or []) if isinstance(n, dict)]
            rc_page = rc_conn.get("pageInfo") or {}
            while rc_page.get("hasNextPage") and rc_page.get("endCursor"):
                data = self.graphql(
                    PAGINATE_REVIEW_INLINE_COMMENTS_QUERY,
                    {"nodeId": review["id"], "cursor": rc_page["endCursor"]},
                )
                conn = ((data.get("node") or {}).get("comments")) or {}
                inline_comments.extend(n for n in (conn.get("nodes") or []) if isinstance(n, dict))
                rc_page = conn.get("pageInfo") or {}
            review["all_inline_comments"] = inline_comments
        pr["all_reviews"] = reviews

        # 3. Linked closing issues + each issue's comments
        issues_conn = pr.get("closingIssuesReferences") or {}
        issues = [n for n in (issues_conn.get("nodes") or []) if isinstance(n, dict)]
        iss_page = issues_conn.get("pageInfo") or {}
        while iss_page.get("hasNextPage") and iss_page.get("endCursor"):
            data = self.graphql(
                PAGINATE_CLOSING_ISSUES_QUERY,
                {"nodeId": pr_id, "cursor": iss_page["endCursor"]},
            )
            conn = ((data.get("node") or {}).get("closingIssuesReferences")) or {}
            issues.extend(n for n in (conn.get("nodes") or []) if isinstance(n, dict))
            iss_page = conn.get("pageInfo") or {}

        for issue in issues:
            ic_conn = issue.get("comments") or {}
            issue_comments = [n for n in (ic_conn.get("nodes") or []) if isinstance(n, dict)]
            ic_page = ic_conn.get("pageInfo") or {}
            while ic_page.get("hasNextPage") and ic_page.get("endCursor"):
                data = self.graphql(
                    PAGINATE_ISSUE_COMMENTS_QUERY,
                    {"nodeId": issue["id"], "cursor": ic_page["endCursor"]},
                )
                conn = ((data.get("node") or {}).get("comments")) or {}
                issue_comments.extend(n for n in (conn.get("nodes") or []) if isinstance(n, dict))
                ic_page = conn.get("pageInfo") or {}
            issue["all_comments"] = issue_comments
        pr["all_closing_issues"] = issues

        return pr

    def fetch_merged_prs(self, username: str, last_sync: str) -> list[dict[str, Any]]:
        """Discover all merged PRs authored by `username` after `last_sync`."""
        search_query = f"is:pr is:merged author:{username} merged:>{last_sync}"
        logger.info("Querying GitHub GraphQL search: %s", search_query)

        last_sync_dt = parse_iso_timestamp(last_sync)
        discovered: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        cursor: str | None = None

        while True:
            data = self.graphql(
                SEARCH_MERGED_PRS_QUERY,
                {"searchQuery": search_query, "cursor": cursor},
            )
            search_block = data.get("search") or {}
            nodes = search_block.get("nodes") or []

            for node in nodes:
                if not isinstance(node, dict) or "number" not in node or not node.get("mergedAt"):
                    continue
                pr_id = node.get("id") or f"{node.get('url')}"
                if pr_id in seen_ids:
                    continue
                merged_dt = parse_iso_timestamp(node["mergedAt"])
                if merged_dt <= last_sync_dt:
                    continue

                seen_ids.add(pr_id)
                hydrated = self._hydrate_paginated_pr(node)
                discovered.append(hydrated)

            page_info = search_block.get("pageInfo") or {}
            if page_info.get("hasNextPage") and page_info.get("endCursor"):
                cursor = page_info["endCursor"]
            else:
                break

        discovered.sort(key=lambda p: (parse_iso_timestamp(p["mergedAt"]), int(p["number"])))
        logger.info("Discovered %d merged PR(s) strictly newer than %s", len(discovered), last_sync)
        return discovered

    def fetch_pr_diff(self, owner: str, repo: str, number: int) -> str:
        """Fetch raw unified diff for a PR via GitHub REST API, falling back to /files if oversized."""
        url = f"{GITHUB_REST_BASE}/repos/{owner}/{repo}/pulls/{number}"
        resp = self.request(
            "GET",
            url,
            headers={"Accept": "application/vnd.github.v3.diff"},
            allow_statuses={406},
        )
        if resp.status_code != 406:
            resp.encoding = "utf-8"
            return resp.text

        logger.warning(
            "PR %s/%s#%d exceeded GitHub raw diff limit (HTTP 406); reconstructing from /files patches.",
            owner,
            repo,
            number,
        )
        return self._fetch_pr_files_as_unified_diff(owner, repo, number)

    def _fetch_pr_files_as_unified_diff(self, owner: str, repo: str, number: int) -> str:
        chunks: list[str] = []
        page = 1
        while True:
            resp = self.request(
                "GET",
                f"{GITHUB_REST_BASE}/repos/{owner}/{repo}/pulls/{number}/files",
                headers={"Accept": "application/vnd.github+json"},
                params={"per_page": 100, "page": page},
            )
            files = resp.json()
            if not isinstance(files, list) or not files:
                break
            for f in files:
                filename = f.get("filename", "unknown")
                prev_filename = f.get("previous_filename") or filename
                status = f.get("status", "modified")
                patch = f.get("patch")
                old_header = "/dev/null" if status == "added" else f"a/{prev_filename}"
                new_header = "/dev/null" if status == "removed" else f"b/{filename}"
                header_lines = [
                    f"diff --git a/{prev_filename} b/{filename}",
                    f"--- {old_header}",
                    f"+++ {new_header}",
                ]
                if patch:
                    header_lines.append(patch)
                chunks.append("\n".join(header_lines))
            if len(files) < 100:
                break
            page += 1
        return "\n".join(chunks)


# ---------------------------------------------------------------------------
# Unified Diff Parser & Side-by-Side Table Renderer
# ---------------------------------------------------------------------------

HUNK_HEADER_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)$")


@dataclass
class DiffHunk:
    header: str
    old_start: int
    old_count: int
    new_start: int
    new_count: int
    section_context: str
    lines: list[str] = field(default_factory=list)

    @property
    def raw_text(self) -> str:
        return "\n".join([self.header, *self.lines])


@dataclass
class FileDiff:
    old_path: str
    new_path: str
    display_path: str
    is_new: bool = False
    is_deleted: bool = False
    is_renamed: bool = False
    is_binary: bool = False
    header_lines: list[str] = field(default_factory=list)
    hunks: list[DiffHunk] = field(default_factory=list)
    raw_diff: str = ""


def _strip_git_prefix(raw_path: str, prefix: str) -> str:
    cleaned = raw_path.strip()
    if "\t" in cleaned:
        cleaned = cleaned.split("\t", 1)[0].strip()
    if len(cleaned) >= 2 and cleaned[0] == '"' and cleaned[-1] == '"':
        cleaned = cleaned[1:-1]
        cleaned = cleaned.replace('\\"', '"').replace("\\\\", "\\")
    if cleaned == "/dev/null":
        return "/dev/null"
    if cleaned.startswith(prefix):
        return cleaned[len(prefix) :]
    return cleaned


def _parse_diff_git_header(diff_git_line: str) -> tuple[str, str]:
    """Extract fallback `(old_path, new_path)` from `diff --git a/... b/...`."""
    rest = diff_git_line[len("diff --git ") :].strip()
    # Case 1: quoted paths `"a/..." "b/..."`
    quoted_match = re.match(r'^"a/((?:[^"\\]|\\.)+)"\s+"b/((?:[^"\\]|\\.)+)"$', rest)
    if quoted_match:
        old_p = quoted_match.group(1).replace('\\"', '"').replace("\\\\", "\\")
        new_p = quoted_match.group(2).replace('\\"', '"').replace("\\\\", "\\")
        return old_p, new_p

    # Case 2: identical unquoted path `a/<path> b/<path>`
    if rest.startswith("a/"):
        without_first_a = rest[2:]
        mid = len(without_first_a)
        # Try exact symmetrical split first: `a/<p> b/<p>` -> `len == 2*len(p) + 3`
        if (mid - 3) > 0 and (mid - 3) % 2 == 0:
            half = (mid - 3) // 2
            if (
                without_first_a[half : half + 3] == " b/"
                and without_first_a[:half] == without_first_a[half + 3 :]
            ):
                return without_first_a[:half], without_first_a[:half]

        if " b/" in without_first_a:
            left, right = without_first_a.split(" b/", 1)
            return left, right

    return rest, rest


def parse_unified_diff(raw_diff: str) -> list[FileDiff]:
    """Split a unified git diff into per-file sections and individual `@@ ... @@` hunks."""
    if not raw_diff or not raw_diff.strip():
        return []

    normalized = raw_diff.replace("\r\n", "\n").replace("\r", "\n")
    all_lines = normalized.split("\n")
    # Drop trailing empty line caused by final newline so hunks don't pick up a bogus empty line
    if all_lines and all_lines[-1] == "":
        all_lines.pop()

    raw_file_blocks: list[list[str]] = []
    current_block: list[str] = []

    for line in all_lines:
        if line.startswith("diff --git "):
            if current_block:
                raw_file_blocks.append(current_block)
            current_block = [line]
        else:
            if current_block:
                current_block.append(line)

    if current_block:
        raw_file_blocks.append(current_block)

    parsed_files: list[FileDiff] = []

    for block in raw_file_blocks:
        fallback_old, fallback_new = _parse_diff_git_header(block[0])
        old_path = fallback_old
        new_path = fallback_new
        is_new = False
        is_deleted = False
        is_renamed = False
        is_binary = False
        header_lines: list[str] = []
        hunks: list[DiffHunk] = []
        current_hunk: DiffHunk | None = None

        for line in block:
            hunk_match = HUNK_HEADER_RE.match(line)
            if hunk_match:
                if current_hunk is not None:
                    hunks.append(current_hunk)
                old_start = int(hunk_match.group(1))
                old_count = int(hunk_match.group(2)) if hunk_match.group(2) is not None else 1
                new_start = int(hunk_match.group(3))
                new_count = int(hunk_match.group(4)) if hunk_match.group(4) is not None else 1
                section_ctx = (hunk_match.group(5) or "").strip()
                current_hunk = DiffHunk(
                    header=line,
                    old_start=old_start,
                    old_count=old_count,
                    new_start=new_start,
                    new_count=new_count,
                    section_context=section_ctx,
                )
                continue

            if current_hunk is None:
                header_lines.append(line)
                if line.startswith("new file mode"):
                    is_new = True
                elif line.startswith("deleted file mode"):
                    is_deleted = True
                elif line.startswith("rename from "):
                    is_renamed = True
                    old_path = _strip_git_prefix(line[len("rename from ") :], "")
                elif line.startswith("rename to "):
                    is_renamed = True
                    new_path = _strip_git_prefix(line[len("rename to ") :], "")
                elif line.startswith("--- "):
                    parsed_old = _strip_git_prefix(line[4:], "a/")
                    if parsed_old == "/dev/null":
                        is_new = True
                    else:
                        old_path = parsed_old
                elif line.startswith("+++ "):
                    parsed_new = _strip_git_prefix(line[4:], "b/")
                    if parsed_new == "/dev/null":
                        is_deleted = True
                    else:
                        new_path = parsed_new
                elif line.startswith("Binary files ") or line.startswith("GIT binary patch"):
                    is_binary = True
            else:
                current_hunk.lines.append(line)

        if current_hunk is not None:
            hunks.append(current_hunk)

        display_path = old_path if is_deleted else new_path
        parsed_files.append(
            FileDiff(
                old_path=old_path,
                new_path=new_path,
                display_path=display_path,
                is_new=is_new,
                is_deleted=is_deleted,
                is_renamed=is_renamed or (old_path != new_path and not is_new and not is_deleted),
                is_binary=is_binary,
                header_lines=header_lines,
                hunks=hunks,
                raw_diff="\n".join(block),
            )
        )

    return parsed_files


_GFM_TABLE_ESCAPE_MAP: dict[str, str] = {
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    "|": "&#124;",
    "*": "&#42;",
    "_": "&#95;",
    "`": "&#96;",
    "~": "&#126;",
    "[": "&#91;",
    "]": "&#93;",
    "\\": "&#92;",
    ":": "&#58;",
    "@": "&#64;",
}

_GFM_ESCAPE_RE = re.compile("|".join(re.escape(k) for k in _GFM_TABLE_ESCAPE_MAP))


def escape_line_for_gfm_table_pre(line: str | None) -> str:
    """
    Escape a single line of code for safe embedding inside `<pre lang="...">`
    within a 2-column GitHub Flavored Markdown pipe table.

    - Blank spacer rows (`None`) render as `&#32;` so HTML5 `<pre>` never strips
      leading/trailing blank spacer rows while maintaining exact 1-to-1 vertical alignment.
    - Escapes HTML characters (`&`, `<`, `>`), table pipes (`|`), and inline GFM
      formatting characters so code never breaks Markdown table cells.
    """
    if line is None:
        return "&#32;"
    expanded = line.expandtabs(4)
    return _GFM_ESCAPE_RE.sub(lambda m: _GFM_TABLE_ESCAPE_MAP[m.group(0)], expanded)


def align_hunk_side_by_side(hunk: DiffHunk) -> tuple[list[str | None], list[str | None]]:
    """
    Build visually aligned `(before_rows, after_rows)` for a unified diff hunk.

    - Unchanged lines appear on both sides with their respective line numbers.
    - Contiguous `-` / `+` change blocks pair modified lines side-by-side and pad
      the shorter side with blank spacer rows (`None`) so subsequent lines re-align.
    """
    max_old_ln = max(hunk.old_start + max(hunk.old_count - 1, 0), hunk.old_start, 1)
    max_new_ln = max(hunk.new_start + max(hunk.new_count - 1, 0), hunk.new_start, 1)
    num_width = max(len(str(max_old_ln)), len(str(max_new_ln)), 1)

    left_rows: list[str | None] = []
    right_rows: list[str | None] = []

    pending_removed: list[str] = []
    pending_added: list[str] = []

    old_ln = hunk.old_start
    new_ln = hunk.new_start

    def flush_pending() -> None:
        nonlocal pending_removed, pending_added
        if not pending_removed and not pending_added:
            return
        row_count = max(len(pending_removed), len(pending_added))
        for idx in range(row_count):
            left_rows.append(pending_removed[idx] if idx < len(pending_removed) else None)
            right_rows.append(pending_added[idx] if idx < len(pending_added) else None)
        pending_removed = []
        pending_added = []

    for raw_line in hunk.lines:
        if not raw_line:
            # An empty line inside a hunk corresponds to an empty context line if git stripped trailing space
            flush_pending()
            left_rows.append(f"{old_ln:>{num_width}} |   ")
            right_rows.append(f"{new_ln:>{num_width}} |   ")
            old_ln += 1
            new_ln += 1
            continue

        prefix = raw_line[0]
        content = raw_line[1:]

        if prefix == "\\":
            # `\ No newline at end of file` metadata marker; does not consume a line number
            continue
        elif prefix == "-":
            # If we already saw `+` lines and now immediately see `-` lines without context,
            # flush the completed block first so ordering stays faithful.
            if pending_added and not pending_removed:
                flush_pending()
            pending_removed.append(f"{old_ln:>{num_width}} | - {content}")
            old_ln += 1
        elif prefix == "+":
            pending_added.append(f"{new_ln:>{num_width}} | + {content}")
            new_ln += 1
        else:
            # Context line (`prefix == ' '`)
            flush_pending()
            text = content if prefix == " " else raw_line
            left_rows.append(f"{old_ln:>{num_width}} |   {text}")
            right_rows.append(f"{new_ln:>{num_width}} |   {text}")
            old_ln += 1
            new_ln += 1

    flush_pending()
    return left_rows, right_rows


def render_hunk_markdown_table(hunk: DiffHunk, lang: str) -> str:
    """Render a 2-column Markdown table (`Before (Base)` | `After (Merged)`) for a single hunk."""
    left_rows, right_rows = align_hunk_side_by_side(hunk)
    if not left_rows and not right_rows:
        left_rows = [None]
        right_rows = [None]

    left_encoded = "&#10;".join(escape_line_for_gfm_table_pre(r) for r in left_rows)
    right_encoded = "&#10;".join(escape_line_for_gfm_table_pre(r) for r in right_rows)

    safe_lang = html.escape(lang, quote=True)
    left_cell = f'<pre lang="{safe_lang}">{left_encoded}</pre>'
    right_cell = f'<pre lang="{safe_lang}">{right_encoded}</pre>'

    return "\n".join(
        [
            "| Before (Base) | After (Merged) |",
            "| :--- | :--- |",
            f"| {left_cell} | {right_cell} |",
        ]
    )


def is_oversized_or_generated_file(file_diff: FileDiff) -> tuple[bool, str]:
    """Detect lockfiles, bulk data files, or huge diffs that should skip per-hunk AI calls."""
    lower_name = Path(file_diff.display_path).name.lower()
    if lower_name in SKIPPED_LOCK_OR_DATA_FILENAMES:
        return True, "auto-generated lockfile"
    if any(lower_name.endswith(suffix) for suffix in SKIPPED_DATA_OR_GENERATED_SUFFIXES):
        return True, "bulk data or generated asset"
    total_hunk_lines = sum(len(h.lines) for h in file_diff.hunks)
    if total_hunk_lines > MAX_FILE_DIFF_LINES_FOR_INLINE:
        return True, f"large diff ({total_hunk_lines:,} lines across {len(file_diff.hunks)} hunk(s))"
    return False, ""


def render_collapsible_color_diff(file_diff: FileDiff) -> str:
    """Render a collapsible `<details>` block containing the file's unified ```diff block."""
    diff_body = file_diff.raw_diff
    if len(diff_body) > MAX_COLLAPSIBLE_DIFF_CHARS:
        diff_body = (
            diff_body[:MAX_COLLAPSIBLE_DIFF_CHARS]
            + "\n\n... [diff truncated for Markdown readability — view full diff on GitHub] ..."
        )

    backtick_runs = [len(m.group(0)) for m in re.finditer(r"`+", diff_body)]
    fence_len = max(3, (max(backtick_runs) + 1) if backtick_runs else 3)
    fence = "`" * fence_len
    escaped_filename = html.escape(file_diff.display_path)

    return "\n".join(
        [
            "<details>",
            f"<summary>View Red/Green Color Diff for <code>{escaped_filename}</code></summary>",
            "",
            f"{fence}diff",
            diff_body,
            fence,
            "",
            "</details>",
        ]
    )


# ---------------------------------------------------------------------------
# Gemini AI Documentation Helper (`google-genai`, `gemini-2.5-flash`)
# ---------------------------------------------------------------------------


class GeminiDocumenter:
    """Generates strict-scope PR summaries and per-hunk rationales using `gemini-2.5-flash`."""

    def __init__(self, api_key: str, model: str = GEMINI_MODEL) -> None:
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self._last_call_ts = 0.0

    def _generate_text(
        self,
        system_instruction: str,
        user_prompt: str,
        *,
        response_mime_type: str | None = None,
    ) -> str:
        """Call Gemini with pacing and exponential-backoff retry on rate-limit/transient errors."""
        last_exc: Exception | None = None

        for attempt in range(1, MAX_GEMINI_RETRIES + 1):
            elapsed = time.time() - self._last_call_ts
            if elapsed < GEMINI_MIN_INTERVAL_SEC:
                time.sleep(GEMINI_MIN_INTERVAL_SEC - elapsed)

            try:
                self._last_call_ts = time.time()
                config_kwargs: dict[str, Any] = {
                    "system_instruction": system_instruction,
                    "temperature": 0.2,
                }
                if response_mime_type:
                    config_kwargs["response_mime_type"] = response_mime_type
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(**config_kwargs),
                )
                text = (response.text or "").strip()
                if text:
                    return text

                # Fallback extraction if `.text` was empty but candidate parts exist
                candidates = getattr(response, "candidates", None) or []
                extracted_parts: list[str] = []
                for cand in candidates:
                    content = getattr(cand, "content", None)
                    for part in getattr(content, "parts", None) or []:
                        part_text = getattr(part, "text", None)
                        if part_text:
                            extracted_parts.append(part_text)
                if extracted_parts:
                    return "\n".join(extracted_parts).strip()

                logger.warning("Gemini returned an empty response on attempt %d/%d", attempt, MAX_GEMINI_RETRIES)
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                err_str = str(exc)
                retryable = any(
                    token in err_str.upper()
                    for token in (
                        "429",
                        "RESOURCE_EXHAUSTED",
                        "RATE",
                        "QUOTA",
                        "500",
                        "502",
                        "503",
                        "504",
                        "UNAVAILABLE",
                        "DEADLINE_EXCEEDED",
                        "TIMEOUT",
                        "CONNECTION",
                    )
                )
                if not retryable or attempt == MAX_GEMINI_RETRIES:
                    raise

                # Honor suggested retry delay if present (e.g. "retry in 24.5s")
                hint_match = re.search(r"retry in\s+([0-9]+(?:\.[0-9]+)?)s", err_str, flags=re.IGNORECASE)
                if hint_match:
                    wait = min(float(hint_match.group(1)) + 2.0, 120.0)
                else:
                    wait = min(4.0 * (2 ** (attempt - 1)), 90.0) + random.uniform(0.5, 2.0)

                logger.warning(
                    "Gemini API transient error (%s) on attempt %d/%d; retrying in %.1fs...",
                    err_str[:180],
                    attempt,
                    MAX_GEMINI_RETRIES,
                    wait,
                )
                time.sleep(wait)

        if last_exc:
            raise last_exc
        return ""

    def summarize_issue_and_pr(
        self,
        pr_title: str,
        pr_body: str,
        closing_issues: list[dict[str, Any]],
    ) -> str:
        """
        Strictly summarize ONLY the linked Issue description(s) and PR description
        into two concise bullet points (`The Problem (Issue)` & `The Solution (PR)`).
        Never receives or summarizes any discussion comments.
        """
        if closing_issues:
            issue_blocks = []
            for issue in closing_issues:
                num = issue.get("number")
                title = (issue.get("title") or "").strip()
                body = (issue.get("body") or "").strip() or "(No description provided.)"
                issue_blocks.append(f"Issue #{num}: {title}\nDescription:\n{body}")
            issues_section = "\n\n---\n\n".join(issue_blocks)
        else:
            issues_section = "(No separate closing issue was linked; infer the problem strictly from the PR title and PR description below.)"

        clean_pr_body = (pr_body or "").strip() or "(No PR description provided.)"

        system_instruction = (
            "You are a precise senior open-source technical writer. "
            "Summarize ONLY the provided linked Issue description(s) and Pull Request description "
            "into EXACTLY two Markdown bullet points using this exact format:\n"
            "- **The Problem (Issue):** <2-3 concise sentences explaining the bug, limitation, or feature gap.>\n"
            "- **The Solution (PR):** <2-3 concise sentences explaining what was changed and why.>\n\n"
            "Rules:\n"
            "- Output ONLY those two bullet points and nothing else.\n"
            "- Keep each bullet strictly 2-3 sentences.\n"
            "- Base your summary strictly on the provided Issue description(s) and PR description."
        )

        user_prompt = (
            f"### Linked Issue Description(s)\n{issues_section}\n\n"
            f"### Pull Request Title\n{pr_title}\n\n"
            f"### Pull Request Description\n{clean_pr_body}"
        )

        raw = self._generate_text(system_instruction, user_prompt)
        return _normalize_two_bullet_summary(raw, pr_title)

    def explain_hunk(
        self,
        *,
        pr_title: str,
        pr_body: str,
        closing_issues: list[dict[str, Any]],
        filepath: str,
        hunk: DiffHunk,
        hunk_index: int,
        total_hunks: int,
    ) -> str:
        """Generate a concise 2-4 sentence blockquote rationale for a specific diff hunk."""
        issue_titles = ", ".join(
            f"#{iss.get('number')} ({(iss.get('title') or '').strip()})"
            for iss in closing_issues
            if iss.get("number")
        ) or "None linked"

        pr_context = (pr_body or "").strip()
        if len(pr_context) > 2500:
            pr_context = pr_context[:2500] + "\n...[truncated]"

        hunk_snippet = hunk.raw_text
        if len(hunk_snippet) > MAX_HUNK_PROMPT_CHARS:
            half = MAX_HUNK_PROMPT_CHARS // 2
            hunk_snippet = (
                hunk_snippet[:half]
                + "\n...[middle lines of large hunk omitted for prompt brevity]...\n"
                + hunk_snippet[-half:]
            )

        system_instruction = (
            "You are a senior software engineer reviewing a merged open-source Pull Request. "
            "Explain in 2-4 concise, technically specific sentences what changed in this specific "
            "code hunk and why this approach was chosen over the previous logic (or why this addition/removal "
            "was needed to support the PR goal). "
            "Reference concrete symbols, conditions, or fields from the hunk where helpful. "
            "Return plain prose sentences ONLY without markdown headings, bullets, or prefixes."
        )

        user_prompt = (
            f"PR Title: {pr_title}\n"
            f"Linked Issue(s): {issue_titles}\n"
            f"PR Description Context:\n{pr_context or '(No PR description)'}\n\n"
            f"File: {filepath} (Hunk {hunk_index} of {total_hunks})\n"
            f"Unified Diff Hunk:\n```diff\n{hunk_snippet}\n```"
        )

        raw = self._generate_text(system_instruction, user_prompt)
        return _format_rationale_blockquote(raw)

    def explain_file_hunks(
        self,
        *,
        pr_title: str,
        pr_body: str,
        closing_issues: list[dict[str, Any]],
        filepath: str,
        hunks: list[DiffHunk],
    ) -> dict[int, str]:
        """
        Explain all hunks of a single file in ONE batched structured JSON Gemini call
        (falling back to per-hunk calls only if a hunk is missing from JSON output).
        """
        if len(hunks) == 1:
            return {
                1: self.explain_hunk(
                    pr_title=pr_title,
                    pr_body=pr_body,
                    closing_issues=closing_issues,
                    filepath=filepath,
                    hunk=hunks[0],
                    hunk_index=1,
                    total_hunks=1,
                )
            }

        issue_titles = ", ".join(
            f"#{iss.get('number')} ({(iss.get('title') or '').strip()})"
            for iss in closing_issues
            if iss.get("number")
        ) or "None linked"

        pr_context = (pr_body or "").strip()
        if len(pr_context) > 2000:
            pr_context = pr_context[:2000] + "\n...[truncated]"

        per_hunk_budget = max(1500, MAX_HUNK_PROMPT_CHARS // max(len(hunks), 1))
        hunk_sections: list[str] = []
        for idx, hunk in enumerate(hunks, start=1):
            snippet = hunk.raw_text
            if len(snippet) > per_hunk_budget:
                half = per_hunk_budget // 2
                snippet = (
                    snippet[:half]
                    + "\n...[middle lines omitted for prompt brevity]...\n"
                    + snippet[-half:]
                )
            hunk_sections.append(f"### Hunk {idx}\n```diff\n{snippet}\n```")

        system_instruction = (
            "You are a senior software engineer reviewing a merged open-source Pull Request. "
            "For EACH numbered hunk in the file, write 2-4 concise, technically specific sentences "
            "explaining what changed in that specific hunk and why this approach was chosen over "
            "the previous logic. "
            'Return ONLY a valid JSON object mapping each 1-based hunk number as a string ("1", "2", ...) '
            "to its plain-prose explanation string (no markdown headings, bullets, or prefixes)."
        )

        user_prompt = (
            f"PR Title: {pr_title}\n"
            f"Linked Issue(s): {issue_titles}\n"
            f"PR Description Context:\n{pr_context or '(No PR description)'}\n\n"
            f"File: {filepath} ({len(hunks)} hunks)\n\n"
            + "\n\n".join(hunk_sections)
        )

        results: dict[int, str] = {}
        try:
            raw_json = self._generate_text(
                system_instruction,
                user_prompt,
                response_mime_type="application/json",
            )
            parsed = json.loads(raw_json)
            if isinstance(parsed, dict):
                for idx in range(1, len(hunks) + 1):
                    val = parsed.get(str(idx)) or parsed.get(idx)
                    if isinstance(val, str) and val.strip():
                        results[idx] = _format_rationale_blockquote(val)
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Batched JSON rationale failed for %s (%s); falling back per-hunk.",
                filepath,
                exc,
            )

        for idx, hunk in enumerate(hunks, start=1):
            if idx not in results:
                results[idx] = self.explain_hunk(
                    pr_title=pr_title,
                    pr_body=pr_body,
                    closing_issues=closing_issues,
                    filepath=filepath,
                    hunk=hunk,
                    hunk_index=idx,
                    total_hunks=len(hunks),
                )

        return results


def _normalize_two_bullet_summary(raw: str, pr_title: str) -> str:
    """Guarantee clean `- **The Problem (Issue):**` and `- **The Solution (PR):**` formatting."""
    text = raw.strip()
    if not text:
        return (
            f"- **The Problem (Issue):** Addressed the issue or enhancement targeted by `{pr_title}`.\n"
            f"- **The Solution (PR):** Implemented and merged the changes described in `{pr_title}`."
        )

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    normalized: list[str] = []
    for ln in lines:
        cleaned = re.sub(r"^[*•-]\s*", "", ln)
        if cleaned.startswith("**The Problem (Issue):**") or cleaned.startswith("**The Solution (PR):**"):
            normalized.append(f"- {cleaned}")
        elif normalized:
            normalized[-1] = f"{normalized[-1]} {cleaned}"
        else:
            normalized.append(f"- {cleaned}")

    joined = "\n".join(normalized)
    if "**The Problem (Issue):**" in joined and "**The Solution (PR):**" in joined:
        return joined

    return text


def _format_rationale_blockquote(raw: str) -> str:
    """Normalize Gemini output into a single clean `> **Why this change was made:** ...` blockquote."""
    cleaned = raw.strip()
    # Strip any leading `>` quote markers or duplicate bold prefixes Gemini may have included
    cleaned_lines = [re.sub(r"^>\s*", "", ln).strip() for ln in cleaned.splitlines() if ln.strip()]
    paragraph = " ".join(cleaned_lines)
    paragraph = re.sub(
        r"^\*\*Why this change was made:\*\*\s*",
        "",
        paragraph,
        flags=re.IGNORECASE,
    ).strip()
    paragraph = re.sub(
        r"^Why this change was made:\s*",
        "",
        paragraph,
        flags=re.IGNORECASE,
    ).strip()
    if not paragraph:
        paragraph = "Updated this code section to align with the pull request implementation."
    return f"> **Why this change was made:** {paragraph}"


# ---------------------------------------------------------------------------
# Verbatim Discussion Thread Builder
# ---------------------------------------------------------------------------


@dataclass
class TimelineEntry:
    sort_time: datetime
    timestamp_str: str
    sequence: int
    badge: str
    body: str
    is_status_only: bool = False


def build_verbatim_discussion_section(pr: dict[str, Any]) -> str:
    """
    Merge all comments from linked issues, general PR comments, top-level review
    bodies, and inline review comments chronologically while preserving every
    comment 100% verbatim.
    """
    entries: list[TimelineEntry] = []
    seen_node_ids: set[str] = set()
    seq = 0

    # 1. Linked closing issue comments
    for issue in pr.get("all_closing_issues") or []:
        issue_num = issue.get("number")
        for comment in issue.get("all_comments") or []:
            cid = comment.get("id")
            if cid and cid in seen_node_ids:
                continue
            if cid:
                seen_node_ids.add(cid)
            ts = comment.get("createdAt")
            if not ts:
                continue
            author = extract_author(comment)
            body = comment.get("body") if comment.get("body") is not None else ""
            seq += 1
            entries.append(
                TimelineEntry(
                    sort_time=parse_iso_timestamp(ts),
                    timestamp_str=ts,
                    sequence=seq,
                    badge=f"**[Issue #{issue_num}] @{author}:**",
                    body=body,
                )
            )

    # 2. General PR comments
    for comment in pr.get("all_comments") or []:
        cid = comment.get("id")
        if cid and cid in seen_node_ids:
            continue
        if cid:
            seen_node_ids.add(cid)
        ts = comment.get("createdAt")
        if not ts:
            continue
        author = extract_author(comment)
        body = comment.get("body") if comment.get("body") is not None else ""
        seq += 1
        entries.append(
            TimelineEntry(
                sort_time=parse_iso_timestamp(ts),
                timestamp_str=ts,
                sequence=seq,
                badge=f"**[PR Comment] @{author}:**",
                body=body,
            )
        )

    # 3. Top-level PR reviews + 4. Inline review comments
    for review in pr.get("all_reviews") or []:
        rid = review.get("id")
        state = (review.get("state") or "COMMENTED").upper()
        rev_ts = review.get("submittedAt") or review.get("createdAt")
        rev_author = extract_author(review)
        rev_body = review.get("body") if review.get("body") is not None else ""

        # Skip empty COMMENTED wrapper reviews (created when posting inline-only comments),
        # but keep empty APPROVED / CHANGES_REQUESTED / DISMISSED review decisions.
        has_review_body = bool(rev_body.strip())
        if rev_ts and (has_review_body or state != "COMMENTED"):
            if not (rid and rid in seen_node_ids):
                if rid:
                    seen_node_ids.add(rid)
                seq += 1
                entries.append(
                    TimelineEntry(
                        sort_time=parse_iso_timestamp(rev_ts),
                        timestamp_str=rev_ts,
                        sequence=seq,
                        badge=f"**[Review - {state}] @{rev_author}:**",
                        body=rev_body,
                        is_status_only=not has_review_body,
                    )
                )

        for inline in review.get("all_inline_comments") or []:
            icid = inline.get("id")
            if icid and icid in seen_node_ids:
                continue
            if icid:
                seen_node_ids.add(icid)
            its = inline.get("createdAt") or rev_ts
            if not its:
                continue
            iauthor = extract_author(inline)
            ipath = inline.get("path") or "unknown"
            ibody = inline.get("body") if inline.get("body") is not None else ""
            seq += 1
            entries.append(
                TimelineEntry(
                    sort_time=parse_iso_timestamp(its),
                    timestamp_str=its,
                    sequence=seq,
                    badge=f"**[Inline Review on `{ipath}`] @{iauthor}:**",
                    body=ibody,
                )
            )

    entries.sort(key=lambda e: (e.sort_time, e.sequence))

    if not entries:
        return "_No discussion comments recorded on this pull request or its linked issues._"

    blocks: list[str] = []
    for entry in entries:
        header_line = f"{entry.badge} *({entry.timestamp_str})*"
        if entry.is_status_only:
            blocks.append(header_line)
        else:
            # Preserve entry.body 100% verbatim without stripping or altering any character
            blocks.append(f"{header_line}\n\n{entry.body}")

    return "\n\n---\n\n".join(blocks)


# ---------------------------------------------------------------------------
# Full Markdown Document Composer
# ---------------------------------------------------------------------------


def compose_pr_markdown(
    pr: dict[str, Any],
    ai_summary: str,
    file_diffs: list[FileDiff],
    hunk_rationales: dict[tuple[int, int], str],
) -> str:
    """Assemble the complete Markdown document for a merged Pull Request."""
    repo_info = pr.get("repository") or {}
    name_with_owner = repo_info.get("nameWithOwner") or "unknown/unknown"
    repo_url = repo_info.get("url") or f"https://github.com/{name_with_owner}"
    pr_number = pr["number"]
    pr_title = (pr.get("title") or "").strip()
    pr_url = pr.get("url") or f"{repo_url}/pull/{pr_number}"
    pr_author = extract_author(pr)
    merged_at = pr["mergedAt"]
    base_ref = pr.get("baseRefName") or "main"
    head_ref = pr.get("headRefName") or "feature"
    additions = pr.get("additions", 0)
    deletions = pr.get("deletions", 0)
    changed_files = pr.get("changedFiles", len(file_diffs))

    closing_issues = pr.get("all_closing_issues") or []
    if closing_issues:
        linked_issues_md = ", ".join(
            format_md_link(
                f"#{iss['number']} — {(iss.get('title') or '').strip()}",
                iss.get("url", ""),
            )
            for iss in closing_issues
        )
    else:
        linked_issues_md = "_None linked_"

    sections: list[str] = [
        f"# [{name_with_owner}] PR #{pr_number}: {pr_title}",
        "",
        "| Field | Details |",
        "| :--- | :--- |",
        f"| **Repository** | {format_md_link(name_with_owner, repo_url)} |",
        f"| **Pull Request** | {format_md_link(f'#{pr_number} — {pr_title}', pr_url)} |",
        f"| **Author** | `@{pr_author}` |",
        f"| **Merged At** | `{merged_at}` |",
        f"| **Branches** | {escape_pipe(format_inline_code(head_ref))} → {escape_pipe(format_inline_code(base_ref))} |",
        f"| **Diff Stats** | `+{additions}` / `-{deletions}` across `{changed_files}` file(s) |",
        f"| **Linked Issue(s)** | {linked_issues_md} |",
        "",
        "## AI Summary",
        "",
        ai_summary,
        "",
        "## Code Changes",
        "",
    ]

    if not file_diffs:
        sections.append("_No unified diff hunks were returned for this pull request._")
        sections.append("")
    else:
        for file_idx, fdiff in enumerate(file_diffs):
            lang = detect_language(fdiff.display_path)
            status_tags: list[str] = []
            if fdiff.is_new:
                status_tags.append("Added")
            elif fdiff.is_deleted:
                status_tags.append("Deleted")
            if fdiff.is_renamed and fdiff.old_path != fdiff.new_path:
                status_tags.append(f"Renamed from `{fdiff.old_path}`")
            if fdiff.is_binary:
                status_tags.append("Binary")
            badge_suffix = f" ({', '.join(status_tags)})" if status_tags else ""

            sections.append(f"### `{fdiff.display_path}`{badge_suffix}")
            sections.append("")

            if not fdiff.hunks:
                if fdiff.is_binary:
                    sections.append("_Binary file change (no text hunks to compare side-by-side)._")
                else:
                    sections.append("_File metadata/rename change without line-level diff hunks._")
                sections.append("")
            else:
                skip_inline, skip_reason = is_oversized_or_generated_file(fdiff)
                if skip_inline:
                    sections.append(
                        f"_Skipped inline side-by-side table and per-hunk AI breakdown for this {skip_reason}. "
                        "Expand the collapsible diff below or view the full PR on GitHub._"
                    )
                    sections.append("")
                else:
                    total_hunks = len(fdiff.hunks)
                    for hunk_idx, hunk in enumerate(fdiff.hunks, start=1):
                        ctx_label = (
                            f" — {format_inline_code(hunk.section_context)}"
                            if hunk.section_context
                            else ""
                        )
                        sections.append(
                            f"#### Hunk {hunk_idx} of {total_hunks} "
                            f"(`@@ -{hunk.old_start},{hunk.old_count} +{hunk.new_start},{hunk.new_count} @@`){ctx_label}"
                        )
                        sections.append("")
                        sections.append(render_hunk_markdown_table(hunk, lang))
                        sections.append("")
                        rationale = hunk_rationales.get(
                            (file_idx, hunk_idx),
                            "> **Why this change was made:** Updated this code section as part of the pull request.",
                        )
                        sections.append(rationale)
                        sections.append("")

            sections.append(render_collapsible_color_diff(fdiff))
            sections.append("")

    sections.extend(
        [
            "## Verbatim Discussion Thread",
            "",
            build_verbatim_discussion_section(pr),
            "",
        ]
    )

    return "\n".join(sections)


def escape_pipe(text: str) -> str:
    """Escape literal pipe characters inside GFM metadata table cells."""
    return text.replace("|", "\\|")


def format_md_link(label: str, url: str) -> str:
    """Format a GFM table-safe Markdown link, escaping brackets and pipes in `label`."""
    safe_label = (
        label.replace("\\", "\\\\")
        .replace("[", "\\[")
        .replace("]", "\\]")
        .replace("|", "\\|")
        .replace("\r", " ")
        .replace("\n", " ")
    )
    return f"[{safe_label}]({url})"


def format_inline_code(text: str) -> str:
    """Wrap text in a CommonMark inline code span safe against embedded backticks."""
    runs = [len(m.group(0)) for m in re.finditer(r"`+", text)]
    ticks = "`" * ((max(runs) + 1) if runs else 1)
    if text.startswith("`") or text.endswith("`") or text.startswith(" ") or text.endswith(" "):
        return f"{ticks} {text} {ticks}"
    return f"{ticks}{text}{ticks}"


# ---------------------------------------------------------------------------
# Main Execution Pipeline
# ---------------------------------------------------------------------------


def process_single_pr(
    pr: dict[str, Any],
    gh: GitHubClient,
    gemini: GeminiDocumenter,
) -> Path:
    """Generate and write the Markdown documentation file for a single merged PR."""
    repo_info = pr.get("repository") or {}
    name_with_owner = repo_info.get("nameWithOwner") or ""
    if "/" in name_with_owner:
        owner, repo = name_with_owner.split("/", 1)
    else:
        owner = ((repo_info.get("owner") or {}).get("login")) or "unknown"
        repo = repo_info.get("name") or "unknown"

    pr_number = int(pr["number"])
    pr_title = (pr.get("title") or "").strip()
    pr_body = pr.get("body") or ""
    closing_issues = pr.get("all_closing_issues") or []

    logger.info("Documenting %s/%s PR #%d: %s", owner, repo, pr_number, pr_title)

    # Step 3: Strict-scope AI Summary (ONLY linked issue description(s) + PR description)
    ai_summary = gemini.summarize_issue_and_pr(
        pr_title=pr_title,
        pr_body=pr_body,
        closing_issues=closing_issues,
    )

    # Step 4: Unified diff -> Per-file -> Per-hunk Side-by-Side Table + Rationale + Collapsible Color Diff
    raw_diff = gh.fetch_pr_diff(owner=owner, repo=repo, number=pr_number)
    file_diffs = parse_unified_diff(raw_diff)

    hunk_rationales: dict[tuple[int, int], str] = {}
    for file_idx, fdiff in enumerate(file_diffs):
        if not fdiff.hunks:
            continue
        skip_inline, skip_reason = is_oversized_or_generated_file(fdiff)
        if skip_inline:
            logger.info("  Skipping per-hunk AI breakdown for %s (%s)", fdiff.display_path, skip_reason)
            continue
        logger.info(
            "  Generating rationale for %s (%d hunk(s), batched)...",
            fdiff.display_path,
            len(fdiff.hunks),
        )
        file_rationales = gemini.explain_file_hunks(
            pr_title=pr_title,
            pr_body=pr_body,
            closing_issues=closing_issues,
            filepath=fdiff.display_path,
            hunks=fdiff.hunks,
        )
        for hunk_idx, rationale_md in file_rationales.items():
            hunk_rationales[(file_idx, hunk_idx)] = rationale_md

    # Step 5 & 6: Compose full document with 100% verbatim discussion thread and write to contributions/
    markdown_doc = compose_pr_markdown(
        pr=pr,
        ai_summary=ai_summary,
        file_diffs=file_diffs,
        hunk_rationales=hunk_rationales,
    )

    merged_dt = parse_iso_timestamp(pr["mergedAt"])
    date_prefix = merged_dt.strftime("%Y-%m-%d")
    safe_owner = sanitize_filename_component(owner)
    safe_repo = sanitize_filename_component(repo)
    output_filename = f"{date_prefix}_{safe_owner}_{safe_repo}_PR{pr_number}.md"

    CONTRIBUTIONS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = CONTRIBUTIONS_DIR / output_filename
    output_path.write_text(markdown_doc, encoding="utf-8")
    logger.info("Saved PR documentation to %s", output_path.relative_to(REPO_ROOT))
    return output_path


def load_local_dotenv(dotenv_path: Path = REPO_ROOT / ".env") -> None:
    """Load key=value pairs from a local `.env` file without overriding active env vars."""
    if not dotenv_path.exists():
        return
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        if key and not (os.environ.get(key) or "").strip():
            os.environ[key] = value


def main() -> int:
    load_local_dotenv()
    tracker_pat = (os.environ.get("TRACKER_PAT") or "").strip()
    gemini_api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    github_username = (os.environ.get("GITHUB_USERNAME") or "").strip()

    missing: list[str] = []
    if not tracker_pat:
        missing.append("TRACKER_PAT")
    if not gemini_api_key:
        missing.append("GEMINI_API_KEY")
    if missing:
        logger.error(
            "Missing required environment variable(s): %s. "
            "Configure them as GitHub Actions repository secrets.",
            ", ".join(missing),
        )
        return 1

    gh = GitHubClient(token=tracker_pat)
    if not github_username:
        github_username = gh.get_viewer_login()
        logger.info("GITHUB_USERNAME not set; resolved authenticated user '%s'", github_username)

    last_sync = read_last_sync(LAST_SYNC_PATH)
    logger.info("Starting sync for @%s from last_sync=%s", github_username, last_sync)

    merged_prs = gh.fetch_merged_prs(username=github_username, last_sync=last_sync)
    if not merged_prs:
        logger.info("No new merged PRs found since %s. Nothing to update.", last_sync)
        return 0

    gemini = GeminiDocumenter(api_key=gemini_api_key, model=GEMINI_MODEL)
    latest_merged_at = last_sync
    processed_count = 0

    for idx, pr in enumerate(merged_prs):
        process_single_pr(pr=pr, gh=gh, gemini=gemini)
        latest_merged_at = pr["mergedAt"]
        processed_count += 1
        # Checkpoint state as soon as we move past a timestamp boundary so multi-PR
        # runs preserve progress even if a later PR hits an unrecoverable error.
        next_merged_at = merged_prs[idx + 1]["mergedAt"] if idx + 1 < len(merged_prs) else None
        if next_merged_at != latest_merged_at:
            write_last_sync(latest_merged_at, LAST_SYNC_PATH)

    logger.info(
        "Successfully documented %d merged PR(s). Updated last_sync.txt -> %s",
        processed_count,
        latest_merged_at,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
