#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "httpx>=0.27",
#   "python-dotenv>=1.0",
# ]
# ///
"""granola_dump.py — pull today's Granola notes and append them to today's daily-intake file.

Append-only and idempotent: re-running on the same day skips notes already dumped
(tracked via per-note HTML comment markers in the intake file).

Usage:
    # Default — dump today's notes to today's intake file
    uv run .claude/scripts/granola_dump.py

    # Dump notes from a specific date
    uv run .claude/scripts/granola_dump.py --date 2026-05-27

    # Include full transcripts (off by default — they're huge)
    uv run .claude/scripts/granola_dump.py --with-transcript

    # Preview without writing
    uv run .claude/scripts/granola_dump.py --dry-run

    # Print the raw API response shape (first run debugging)
    uv run .claude/scripts/granola_dump.py --debug

Env:
    GRANOLA_API_KEY  — required. Generate in Granola desktop:
                       Settings → Connectors → API keys → Create new key.
                       Auto-loaded from .env at repo root if present.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

BASE_URL = "https://public-api.granola.ai/v1"
DEFAULT_INTAKE_DIR = Path("knowledge-base/daily-intake")
SECTION_HEADER = "## 🎤 Granola notes (auto-dumped)"
MARKER_PREFIX = "<!-- granola:dumped:"
MARKER_SUFFIX = " -->"


# --- API client ---


def list_notes(client: httpx.Client, created_after: str, debug: bool = False) -> list[dict[str, Any]]:
    """Paginate through GET /notes?created_after=..."""
    notes: list[dict[str, Any]] = []
    cursor: str | None = None
    page = 0
    while True:
        page += 1
        params: dict[str, str] = {"created_after": created_after}
        if cursor:
            params["cursor"] = cursor
        r = client.get("/notes", params=params)
        if r.status_code == 429:
            time.sleep(1)
            continue
        r.raise_for_status()
        body = r.json()
        if debug and page == 1:
            print(f"[debug] List /notes response keys: {list(body.keys())}", file=sys.stderr)
            if body.get("notes"):
                print(
                    f"[debug] First note keys: {list(body['notes'][0].keys())}",
                    file=sys.stderr,
                )
        notes.extend(body.get("notes", []))
        if not body.get("hasMore"):
            break
        cursor = body.get("cursor")
        if not cursor:
            break
    return notes


def get_note(
    client: httpx.Client, note_id: str, include_transcript: bool, debug: bool = False
) -> dict[str, Any]:
    """GET /notes/{id}, optionally with transcript."""
    params = {"include": "transcript"} if include_transcript else {}
    r = client.get(f"/notes/{note_id}", params=params)
    if r.status_code == 429:
        time.sleep(1)
        return get_note(client, note_id, include_transcript, debug)
    if r.status_code == 404:
        return {}
    r.raise_for_status()
    body = r.json()
    if debug:
        print(f"[debug] Note {note_id} keys: {list(body.keys())}", file=sys.stderr)
    return body


# --- Formatting ---


def _coerce_text(v: Any) -> str:
    """Best-effort: turn whatever the API gives us into readable markdown."""
    if v is None:
        return ""
    if isinstance(v, str):
        return v.strip()
    if isinstance(v, list):
        parts = [_coerce_text(item) for item in v]
        return "\n\n".join(p for p in parts if p)
    if isinstance(v, dict):
        # ProseMirror-style nodes: {"type": "...", "content": [...], "text": "..."}
        if "text" in v and isinstance(v["text"], str):
            return v["text"]
        if "content" in v:
            return _coerce_text(v["content"])
        return ""
    return str(v)


def format_note(note: dict[str, Any], include_transcript: bool) -> str:
    """Render a single note as markdown. Defensive about field presence."""
    title = note.get("title") or "(untitled)"
    note_id = note.get("id") or ""
    created = note.get("created_at") or note.get("createdAt") or ""
    owner = note.get("owner") or {}
    owner_name = owner.get("name") if isinstance(owner, dict) else ""

    lines: list[str] = []
    lines.append(f"{MARKER_PREFIX}{note_id}{MARKER_SUFFIX}")
    lines.append(f"### {title}")
    meta_bits = [b for b in (created, owner_name) if b]
    if meta_bits:
        lines.append(f"*{' · '.join(meta_bits)}*")

    attendees = note.get("attendees") or []
    if isinstance(attendees, list) and attendees:
        names = [
            (a.get("name") or a.get("email") or "").strip()
            for a in attendees
            if isinstance(a, dict)
        ]
        names = [n for n in names if n]
        if names:
            lines.append(f"**Attendees:** {', '.join(names)}")

    summary = _coerce_text(note.get("summary"))
    if summary:
        lines.append("")
        lines.append("**Summary**")
        lines.append("")
        lines.append(summary)

    # Try common field names for the structured note body.
    # Granola's public API returns the AI-generated meeting summary in
    # summary_markdown (preferred) or summary_text. Older/other field names
    # kept as fallbacks in case the API shape changes.
    for body_key in ("summary_markdown", "summary_text", "notes", "content", "body", "notes_markdown", "notes_plain"):
        body = _coerce_text(note.get(body_key))
        if body:
            lines.append("")
            lines.append("**Notes**")
            lines.append("")
            lines.append(body)
            break

    if include_transcript and note.get("transcript"):
        lines.append("")
        lines.append("<details><summary>Transcript</summary>")
        lines.append("")
        for turn in note["transcript"]:
            speaker = (turn.get("speaker") or {}).get("diarization_label") or "speaker"
            text = turn.get("text", "")
            lines.append(f"- **{speaker}:** {text}")
        lines.append("")
        lines.append("</details>")

    lines.append("")
    return "\n".join(lines)


# --- File I/O ---


def intake_path(intake_dir: Path, target_date: datetime) -> Path:
    """knowledge-base/daily-intake/<Month Day>.md — no zero-padding on day."""
    return intake_dir / f"{target_date.strftime('%B')} {target_date.day}.md"


def existing_marker_ids(intake_file: Path) -> set[str]:
    if not intake_file.exists():
        return set()
    text = intake_file.read_text(encoding="utf-8")
    out: set[str] = set()
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(MARKER_PREFIX) and s.endswith(MARKER_SUFFIX):
            out.add(s[len(MARKER_PREFIX) : -len(MARKER_SUFFIX)])
    return out


def append_to_intake(intake_file: Path, body: str, target_date: datetime) -> None:
    """Append body to intake file. If section header missing, add it once."""
    intake_file.parent.mkdir(parents=True, exist_ok=True)
    existing = intake_file.read_text(encoding="utf-8") if intake_file.exists() else ""
    chunks: list[str] = []
    if not existing.endswith("\n") and existing:
        chunks.append("\n")
    if SECTION_HEADER not in existing:
        chunks.append("\n---\n\n")
        chunks.append(SECTION_HEADER + "\n")
        chunks.append(f"*Last dump: {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n\n")
    else:
        chunks.append("\n")
    chunks.append(body)
    with intake_file.open("a", encoding="utf-8") as f:
        f.write("".join(chunks))


# --- Main ---


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument(
        "--date",
        default=None,
        help="Target date YYYY-MM-DD (default: today, local time).",
    )
    p.add_argument(
        "--intake-dir",
        type=Path,
        default=DEFAULT_INTAKE_DIR,
        help=f"Daily-intake folder (default: {DEFAULT_INTAKE_DIR}).",
    )
    p.add_argument("--with-transcript", action="store_true", help="Include full transcripts.")
    p.add_argument("--dry-run", action="store_true", help="Print what would be appended; don't write.")
    p.add_argument("--debug", action="store_true", help="Print raw API shape on first request.")
    return p.parse_args()


def main() -> int:
    args = parse_args()

    load_dotenv()  # repo-root .env, no-op if missing
    api_key = os.environ.get("GRANOLA_API_KEY")
    if not api_key:
        print(
            "error: GRANOLA_API_KEY not set. Generate one in Granola desktop "
            "(Settings → Connectors → API keys) and export it in your shell rc.",
            file=sys.stderr,
        )
        return 2

    target_date = (
        datetime.strptime(args.date, "%Y-%m-%d") if args.date else datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    )
    # created_after wants ISO 8601 UTC. We treat target_date as local midnight.
    local_midnight = target_date.astimezone().replace(hour=0, minute=0, second=0, microsecond=0)
    created_after = local_midnight.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

    intake_file = intake_path(args.intake_dir, target_date)
    seen = existing_marker_ids(intake_file)

    print(
        f"Granola dump: date={target_date.date()} since={created_after} "
        f"intake={intake_file} already-dumped={len(seen)}",
        file=sys.stderr,
    )

    headers = {"Authorization": f"Bearer {api_key}"}
    with httpx.Client(base_url=BASE_URL, headers=headers, timeout=30) as client:
        try:
            notes = list_notes(client, created_after, debug=args.debug)
        except httpx.HTTPStatusError as e:
            print(
                f"error: {e.response.status_code} from Granola: {e.response.text[:400]}",
                file=sys.stderr,
            )
            return 1

        new_notes = [n for n in notes if n.get("id") and n["id"] not in seen]
        if not new_notes:
            print(f"No new notes to dump ({len(notes)} total from API, {len(seen)} already present).", file=sys.stderr)
            return 0

        print(f"Fetching {len(new_notes)} new note(s) of {len(notes)} returned...", file=sys.stderr)
        rendered: list[str] = []
        for note in new_notes:
            full = get_note(client, note["id"], args.with_transcript, debug=args.debug)
            merged = {**note, **full}
            rendered.append(format_note(merged, args.with_transcript))
            time.sleep(0.25)  # well under 5 req/s sustained limit

    body = "\n".join(rendered)

    if args.dry_run:
        print("--- DRY RUN — would append to", intake_file, "---", file=sys.stderr)
        print(body)
        return 0

    append_to_intake(intake_file, body, target_date)
    print(f"Appended {len(new_notes)} note(s) to {intake_file}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
