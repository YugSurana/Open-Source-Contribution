# Open-Source Merged PR Portfolio & Documentation Tracker

An automated, self-contained GitHub Actions repository that discovers your merged Pull Requests across GitHub every 12 hours and generates richly formatted engineering documentation for each contribution inside [`contributions/`](./contributions/).

---

## Features

- **Incremental State Tracking (`last_sync.txt`):** Tracks the latest processed `mergedAt` ISO-8601 UTC timestamp so only newly merged PRs are processed on each run, checkpointing progress safely across multi-PR backfills.
- **Full GraphQL Discovery & Pagination:** Queries GitHub's GraphQL API (`is:pr is:merged author:<GITHUB_USERNAME> merged:><last_sync>`) to fetch PR metadata, general PR comments, reviews, inline file review comments, and linked closing issues (`closingIssuesReferences`), gracefully handling deleted accounts (`ghost`) and multi-page threads.
- **Strict-Scope Executive Summary (`gemini-2.5-flash`):** Uses the official `google-genai` SDK to summarize **only** the linked Issue description(s) and PR description into two concise bullets:
  - **The Problem (Issue)**
  - **The Solution (PR)**
- **Side-by-Side Code Comparison + Per-Hunk AI Rationale + Red/Green Diff:**
  - Parses each changed file's unified diff into individual `@@ -old +new @@` hunks.
  - Renders a 2-column Markdown table (`Before (Base)` | `After (Merged)`) with `<pre lang="...">` syntax highlighting, aligned line numbers, and blank spacer rows so added/removed/unchanged lines stay visually aligned without breaking Markdown table cells.
  - Appends a `> **Why this change was made:** ...` blockquote below every hunk explaining the specific change and rationale.
  - Includes a collapsible `<details>` block at the bottom of every file section with the unified ```` ```diff ```` view for GitHub red/green line highlighting.
- **100% Verbatim Discussion Thread:** Merges linked issue comments, general PR comments, top-level review decisions/bodies, and inline code review comments into a single chronologically sorted timeline with context badges—preserving every comment character-for-character without AI alteration.

---

## Repository Structure

```text
.
├── .github/
│   └── workflows/
│       └── sync_prs.yml          # Scheduled (every 12h) + manual GitHub Actions workflow
├── contributions/
│   ├── .gitkeep
│   └── YYYY-MM-DD_<owner>_<repo>_PR<number>.md
├── scripts/
│   └── sync_merged_prs.py        # End-to-end discovery, diff parser, AI rationale & Markdown builder
├── last_sync.txt                 # ISO-8601 UTC watermark (initialized to 2026-01-01T00:00:00Z)
├── requirements.txt              # Python dependencies (requests, google-genai)
└── README.md
```

---

## Setup Instructions

### 1. Create Required API Keys

#### A. GitHub Personal Access Token (`TRACKER_PAT`)
The sync script queries GitHub's GraphQL and REST APIs across repositories outside this repo:

1. Open GitHub **Settings → Developer settings → Personal access tokens → Tokens (classic)** (or create a token with equivalent read permissions).
2. Click **Generate new token (classic)**.
3. Select scopes:
   - `public_repo` (and `read:user`) to discover and read merged PRs, diffs, and linked issues across public open-source repositories.
   - *(Optional)* Select full `repo` scope only if you also want private repository PRs included.
4. Copy the generated token value.

#### B. Google Gemini API Key (`GEMINI_API_KEY`)
1. Go to [Google AI Studio](https://aistudio.google.com/apikey).
2. Create an API key with access to `gemini-2.5-flash`.
3. Copy the key value.

---

### 2. Add Repository Secrets

1. In your GitHub repository, navigate to **Settings → Secrets and variables → Actions**.
2. Under **Repository secrets**, click **New repository secret** and add both secrets:

| Secret Name | Value |
| :--- | :--- |
| `TRACKER_PAT` | Your GitHub Personal Access Token |
| `GEMINI_API_KEY` | Your Google Gemini API key |

> **Note:** `GITHUB_USERNAME` is automatically populated in the workflow using `${{ github.repository_owner }}`.

---

### 3. Enable Workflow Write Permissions

So `github-actions[bot]` can commit generated `.md` files in `contributions/` and update `last_sync.txt`:

1. Go to your repository's **Settings → Actions → General**.
2. Scroll down to **Workflow permissions**.
3. Select **Read and write permissions**.
4. Click **Save**.

*(Note: `.github/workflows/sync_prs.yml` also explicitly declares `permissions: contents: write`.)*

---

### 4. Configure Your Sync Start Date *(Optional)*

Edit [`last_sync.txt`](./last_sync.txt) before running the workflow for the first time if you want to backfill earlier or later PRs:

```text
2026-01-01T00:00:00Z
```

Any merged PR authored by you with `mergedAt` strictly after this UTC timestamp will be documented and committed.

---

### 5. Trigger Your First Sync

The workflow runs automatically every 12 hours (`0 */12 * * *`), and you can run it immediately at any time:

1. Open the **Actions** tab in your GitHub repository.
2. Select **Sync Merged Open-Source PRs** in the left sidebar.
3. Click **Run workflow** → **Run workflow**.

Once complete, documented PRs will appear in [`contributions/`](./contributions/) named:

```text
contributions/YYYY-MM-DD_<owner>_<repo>_PR<number>.md
```

---

## Running Locally

You can also run the sync script locally with Python 3.11+:

```bash
pip install -r requirements.txt

# Linux / macOS
export TRACKER_PAT="ghp_..."
export GEMINI_API_KEY="AIza..."
export GITHUB_USERNAME="your-github-username"
python scripts/sync_merged_prs.py
```

```powershell
# Windows PowerShell
$env:TRACKER_PAT = "ghp_..."
$env:GEMINI_API_KEY = "AIza..."
$env:GITHUB_USERNAME = "your-github-username"
python scripts/sync_merged_prs.py
```
