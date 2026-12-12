"""Zero-cost automatic Git commit-message generator and push helper.

Works both as:
1. An Antigravity `Stop` lifecycle hook (`--hook`), running automatically when
   an agent turn finishes cleanly with no pending background tasks.
2. A standalone CLI (`python scripts/auto_commit_push.py`) after manual edits.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys


REPO_ROOT = Path(__file__).resolve().parent.parent
DOC_EXTENSIONS = {".md", ".txt", ".pdf"}
STYLE_EXTENSIONS = {".css", ".scss"}
TOOLING_SCOPES = {".agents", ".vscode", "scripts"}
ROOT_DOC_FILES = {"README.md"}
ROOT_TOOLING_FILES = {"AGENTS.md", ".gitignore", "requirements.txt"}


def run_git(
    args: list[str],
    repo_root: Path,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    """Execute a git command in the repository root."""
    return subprocess.run(
        ["git", *args],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def is_repo_busy(repo_root: Path) -> bool:
    """Return True if a merge, rebase, or cherry-pick is currently in progress."""
    git_dir = repo_root / ".git"
    markers = (
        "MERGE_HEAD",
        "REBASE_HEAD",
        "CHERRY_PICK_HEAD",
        "rebase-merge",
        "rebase-apply",
    )
    return any((git_dir / marker).exists() for marker in markers)


def get_current_branch(repo_root: Path) -> str | None:
    """Return the active branch name, or None when HEAD is detached."""
    res = run_git(["symbolic-ref", "--short", "-q", "HEAD"], repo_root, check=False)
    branch = res.stdout.strip()
    return branch or None


def parse_porcelain_status(output: str) -> list[tuple[str, str]]:
    """Parse `git status --porcelain` lines into (status_code, path) tuples."""
    entries: list[tuple[str, str]] = []
    for raw_line in output.splitlines():
        if len(raw_line) < 4:
            continue
        code = raw_line[:2].strip() or "M"
        path = raw_line[3:].strip().strip('"')
        if " -> " in path:
            path = path.split(" -> ", 1)[1].strip('"')
        norm_code = "A" if "?" in code or "A" in code else ("D" if "D" in code else "M")
        entries.append((norm_code, path))
    return entries


def parse_staged_status(output: str) -> list[tuple[str, str]]:
    """Parse `git diff --cached --name-status` lines into (status_code, path) tuples."""
    entries: list[tuple[str, str]] = []
    for raw_line in output.splitlines():
        parts = raw_line.split("\t")
        if len(parts) < 2:
            continue
        code = parts[0][:1]
        path = parts[-1].strip().strip('"')
        entries.append((code, path))
    return entries


def _scope_for_path(path_str: str) -> str:
    parts = Path(path_str).parts
    return parts[0] if len(parts) > 1 else "root"


def _is_doc_path(path_str: str) -> bool:
    p = Path(path_str)
    if p.parts and p.parts[0] == "strutural flow info":
        return True
    if p.name in ROOT_DOC_FILES:
        return True
    return p.suffix.lower() in DOC_EXTENSIONS


def _is_tooling_path(path_str: str) -> bool:
    p = Path(path_str)
    if p.parts and p.parts[0] in TOOLING_SCOPES:
        return True
    return p.name in ROOT_TOOLING_FILES


def build_commit_message(entries: list[tuple[str, str]]) -> tuple[str, str]:
    """Build a deterministic conventional commit subject and body from changed paths."""
    paths = [path for _, path in entries]
    statuses = [status for status, _ in entries]
    scope_counts = Counter(_scope_for_path(p) for p in paths)

    non_doc_scopes = [
        scope for scope in scope_counts if scope != "strutural flow info"
    ]
    if non_doc_scopes:
        primary_scope = max(non_doc_scopes, key=lambda s: scope_counts[s])
    else:
        primary_scope = max(scope_counts, key=lambda s: scope_counts[s])

    if all(Path(p).suffix.lower() in STYLE_EXTENSIONS for p in paths):
        commit_type = "style"
    elif all(_is_doc_path(p) for p in paths):
        commit_type = "docs"
    elif all(_is_tooling_path(p) for p in paths):
        commit_type = "chore"
    elif "A" in statuses:
        commit_type = "feat"
    else:
        commit_type = "chore"

    added = sum(1 for s in statuses if s == "A")
    modified = sum(1 for s in statuses if s == "M")
    deleted = sum(1 for s in statuses if s == "D")

    summary_parts: list[str] = []
    if added:
        summary_parts.append(f"add {added} file{'s' if added != 1 else ''}")
    if modified:
        summary_parts.append(f"update {modified} file{'s' if modified != 1 else ''}")
    if deleted:
        summary_parts.append(f"remove {deleted} file{'s' if deleted != 1 else ''}")
    action_summary = ", ".join(summary_parts) or f"update {len(paths)} files"

    scope_label = "" if primary_scope == "root" else f"({primary_scope})"
    if len(scope_counts) == 1:
        if len(paths) == 1:
            filename = Path(paths[0]).name
            verb = "add" if statuses[0] == "A" else ("remove" if statuses[0] == "D" else "update")
            subject = f"{commit_type}{scope_label}: {verb} {filename}"
        else:
            subject = f"{commit_type}{scope_label}: {action_summary}"
    else:
        other_scopes = len(scope_counts) - 1
        if (
            other_scopes == 1
            and "strutural flow info" in scope_counts
            and primary_scope != "strutural flow info"
        ):
            subject = f"{commit_type}{scope_label}: {action_summary} and structural docs"
        else:
            subject = f"{commit_type}{scope_label}: {action_summary} across {len(scope_counts)} areas"

    subject = subject[:72]
    body_lines = [f"- [{status}] {path}" for status, path in entries[:25]]
    if len(entries) > 25:
        body_lines.append(f"- ... and {len(entries) - 25} more files")
    return subject, "\n".join(body_lines)


def auto_commit_and_push(
    repo_root: Path = REPO_ROOT,
    dry_run: bool = False,
) -> dict[str, str | bool]:
    """Stage changes, generate a commit message, commit, and push to origin."""
    if is_repo_busy(repo_root):
        return {"changed": False, "reason": "Repository merge/rebase in progress."}

    branch = get_current_branch(repo_root)
    if not branch:
        return {"changed": False, "reason": "Detached HEAD; skipping auto-push."}

    status_res = run_git(["status", "--porcelain", "-uall"], repo_root)
    porcelain_entries = parse_porcelain_status(status_res.stdout)
    if not porcelain_entries:
        return {"changed": False, "reason": "Working tree is clean."}

    if dry_run:
        subject, body = build_commit_message(porcelain_entries)
        return {
            "changed": True,
            "dry_run": True,
            "branch": branch,
            "subject": subject,
            "body": body,
        }

    run_git(["add", "-A"], repo_root)
    staged_res = run_git(["diff", "--cached", "--name-status"], repo_root)
    staged_entries = parse_staged_status(staged_res.stdout)
    if not staged_entries:
        return {"changed": False, "reason": "No staged changes after git add."}

    subject, body = build_commit_message(staged_entries)
    run_git(["commit", "-m", subject, "-m", body], repo_root)
    push_res = run_git(["push", "origin", branch], repo_root, check=False)

    return {
        "changed": True,
        "dry_run": False,
        "branch": branch,
        "subject": subject,
        "pushed": push_res.returncode == 0,
        "push_error": push_res.stderr.strip() if push_res.returncode != 0 else "",
    }


def _read_hook_payload() -> dict[str, object]:
    raw = sys.stdin.read().strip()
    if not raw:
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-generate commit and push.")
    parser.add_argument(
        "--hook",
        action="store_true",
        help="Run in Antigravity Stop hook mode (reads stdin JSON, outputs {}).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview the generated commit message without committing or pushing.",
    )
    args = parser.parse_args()

    if args.hook:
        payload = _read_hook_payload()
        reason = payload.get("terminationReason")
        fully_idle = payload.get("fullyIdle", True)
        if reason == "NO_TOOL_CALL" and fully_idle:
            try:
                result = auto_commit_and_push(REPO_ROOT, dry_run=args.dry_run)
                if result.get("changed") and not result.get("pushed", True):
                    print(
                        f"auto_commit_push: committed '{result.get('subject')}' "
                        f"but push failed: {result.get('push_error')}",
                        file=sys.stderr,
                    )
            except Exception as exc:  # Never block Stop hook on unexpected errors
                print(f"auto_commit_push hook error: {exc}", file=sys.stderr)
        print("{}")
        return 0

    result = auto_commit_and_push(REPO_ROOT, dry_run=args.dry_run)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
