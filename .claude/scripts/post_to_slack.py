#!/usr/bin/env python3
"""Post a file's contents to a Slack channel via an incoming webhook.

Usage:
  python3 post_to_slack.py <file-path> <channel-name> [--until=<marker>] [--only-marked] [--no-mrkdwn]

Pass --only-marked to send only the content inside <!-- slack:start --> / <!-- slack:end -->
regions (a "morning prime" subset). Exits non-zero if the file has no such regions.

By default, content is converted from common markdown to Slack mrkdwn:
  - **bold** → *bold*
  - [[Wikilink]] → Wikilink
  - [text](url) → <url|text>
  - markdown headings (#, ##, ###...) → *bold line*

Pass --no-mrkdwn to send content verbatim with no conversion.

Channels are configured in slack-channels.json (sibling to this script).
"""
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Optional, Tuple

SLACK_MAX_BYTES = 40000

SLACK_START_MARKER = "<!-- slack:start -->"
SLACK_END_MARKER = "<!-- slack:end -->"

HttpFn = Callable[[urllib.request.Request, int], object]

SCRIPT_DIR = Path(__file__).resolve().parent
CONFIG_PATH = SCRIPT_DIR / "slack-channels.json"


def load_channels(config_path: Path) -> dict:
    """Read slack-channels.json. Raises FileNotFoundError or json.JSONDecodeError."""
    if not config_path.exists():
        raise FileNotFoundError(f"slack-channels.json not found at {config_path}")
    with config_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def resolve_webhook(channels: dict, channel_name: str) -> str:
    """Look up a channel label and return its webhook URL. Raises KeyError."""
    if channel_name not in channels:
        available = ", ".join(sorted(k for k in channels if not k.startswith("_")))
        raise KeyError(
            f"channel '{channel_name}' not in slack-channels.json. Available: {available}"
        )
    return channels[channel_name]


def extract_marked_regions(text: str) -> str:
    """Return only the lines inside <!-- slack:start --> / <!-- slack:end --> pairs,
    with one blank line between regions. Empty string if no complete pair is found.
    Marker lines must be alone on their line (leading/trailing whitespace is ignored)."""
    regions = []
    current = None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped == SLACK_START_MARKER:
            current = []
            continue
        if stripped == SLACK_END_MARKER:
            if current is not None:
                regions.append("\n".join(current).strip("\n"))
                current = None
            continue
        if current is not None:
            current.append(line)
    return "\n\n".join(r for r in regions if r.strip())


def read_file_content(file_path: Path, until_marker: Optional[str], only_marked: bool = False) -> str:
    """Read a file and return the slice to send.

    - only_marked=True: return only the content inside <!-- slack:start -->/<!-- slack:end -->
      regions. Raises ValueError if there are none. Takes precedence over until_marker.
    - until_marker set: return content up to (but not including) the first line whose stripped
      content equals the marker.
    - otherwise: return the whole file."""
    if not file_path.exists():
        raise FileNotFoundError(f"file not found: {file_path}")
    text = file_path.read_text(encoding="utf-8")
    if only_marked:
        marked = extract_marked_regions(text)
        if not marked.strip():
            raise ValueError(
                f"no {SLACK_START_MARKER}/{SLACK_END_MARKER} regions found in {file_path}"
            )
        return marked
    if until_marker is None:
        return text
    out_lines = []
    for line in text.splitlines(keepends=True):
        if line.strip() == until_marker:
            break
        out_lines.append(line)
    return "".join(out_lines)


def to_slack_mrkdwn(text: str) -> str:
    """Convert common markdown to Slack mrkdwn.

    Conversions applied, in order:
      1. Markdown links `[text](url)` → `<url|text>` (Slack's link syntax).
      2. Wikilinks `[[Page]]` → `Page` (Slack doesn't resolve these; render as plain text).
      3. Bold `**text**` → `*text*` (Slack uses single asterisks for bold).
      4. Markdown headings (`#`, `##`, ..., `######`) → `*Heading*` (bold; Slack has no real headings).
      5. Checkbox bullets `- [ ] task` / `- [x] task` → `- task` (Slack has no native checkbox syntax).

    Code fences and inline code are NOT processed — same syntax in Slack. Italics (single
    asterisk `*x*` in markdown) are left alone; if your source uses them, they'll render
    as bold in Slack. If you need to send raw content (e.g. literal `**asterisks**`), use
    --no-mrkdwn.
    """
    # 1. Markdown links: [text](url) → <url|text>
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"<\2|\1>", text)
    # 2. Wikilinks: [[Page]] → Page
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    # 3. Bold: **text** → *text*. Non-greedy, no asterisks/newlines inside the match.
    text = re.sub(r"\*\*([^*\n]+?)\*\*", r"*\1*", text)
    # 4. Headings: lines starting with one or more # → bold line (per-line).
    text = re.sub(r"^#{1,6}\s+(.+)$", r"*\1*", text, flags=re.MULTILINE)
    # 5. Checkbox bullets: `- [ ] foo` / `- [x] foo` → `- foo`. Preserves indent.
    text = re.sub(r"^(\s*[-*])\s+\[[ xX]\]\s*", r"\1 ", text, flags=re.MULTILINE)
    return text


def truncate_to_limit(content: str, max_bytes: int) -> Tuple[str, bool]:
    """If the UTF-8 byte length exceeds max_bytes, truncate and append '\n\n[truncated]'.
    Returns (possibly-truncated content, was_truncated)."""
    encoded = content.encode("utf-8")
    if len(encoded) <= max_bytes:
        return content, False
    suffix = "\n\n[truncated]"
    suffix_bytes = suffix.encode("utf-8")
    budget = max_bytes - len(suffix_bytes)
    truncated = encoded[:budget].decode("utf-8", errors="ignore")
    return truncated + suffix, True


def post_to_webhook(url: str, payload: dict, http_fn: Optional[HttpFn] = None) -> None:
    """POST JSON to a webhook URL. Retries once on 5xx / network errors.
    Raises RuntimeError on terminal failure (with status + body in the message)."""
    if http_fn is None:
        def _default_http(req, timeout):
            return urllib.request.urlopen(req, timeout=timeout)
        http_fn = _default_http

    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    last_error: Optional[RuntimeError] = None
    for attempt in (1, 2):
        try:
            resp = http_fn(req, 10)
            status = getattr(resp, "status", 200)
            if 200 <= status < 300:
                return
            body_text = ""
            try:
                body_text = resp.read().decode("utf-8", errors="ignore")
            except Exception:
                pass
            if 400 <= status < 500:
                raise RuntimeError(f"Slack rejected (HTTP {status}): {body_text}")
            last_error = RuntimeError(f"Slack server error (HTTP {status}): {body_text}")
        except urllib.error.HTTPError as e:
            body_text = ""
            try:
                body_text = e.read().decode("utf-8", errors="ignore")
            except Exception:
                body_text = str(e)
            if 400 <= e.code < 500:
                raise RuntimeError(f"Slack rejected (HTTP {e.code}): {body_text}")
            last_error = RuntimeError(f"Slack server error (HTTP {e.code}): {body_text}")
        except (urllib.error.URLError, OSError) as e:
            last_error = RuntimeError(f"Network error: {e}")
        if attempt == 1:
            time.sleep(2)
    assert last_error is not None
    raise last_error


import argparse
import sys


def main(argv: Optional[list] = None, http_fn: Optional[HttpFn] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Post a file's contents to a Slack channel via incoming webhook.",
    )
    parser.add_argument("file_path", help="Path to the file containing message content.")
    parser.add_argument(
        "channel",
        help="Channel label looked up in slack-channels.json (e.g. 'dm').",
    )
    parser.add_argument(
        "--until",
        dest="until_marker",
        default=None,
        help="If set, send content up to (but not including) the first line whose stripped value matches this marker.",
    )
    parser.add_argument(
        "--only-marked",
        dest="only_marked",
        action="store_true",
        help="Send only content inside <!-- slack:start -->/<!-- slack:end --> regions; exit non-zero if none.",
    )
    parser.add_argument(
        "--no-mrkdwn",
        dest="no_mrkdwn",
        action="store_true",
        help="Disable markdown → Slack mrkdwn conversion (send raw text).",
    )
    args = parser.parse_args(argv)

    try:
        channels = load_channels(CONFIG_PATH)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        print(
            f"hint: copy {SCRIPT_DIR / 'slack-channels.example.json'} to {CONFIG_PATH} and fill in your webhook URL.",
            file=sys.stderr,
        )
        return 1
    except json.JSONDecodeError as e:
        print(f"error: slack-channels.json is malformed: {e}", file=sys.stderr)
        return 1

    try:
        url = resolve_webhook(channels, args.channel)
    except KeyError as e:
        # KeyError stringification adds surrounding quotes; print the underlying message.
        msg = e.args[0] if e.args else str(e)
        print(f"error: {msg}", file=sys.stderr)
        return 1

    try:
        content = read_file_content(Path(args.file_path), args.until_marker, args.only_marked)
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    if not args.no_mrkdwn:
        content = to_slack_mrkdwn(content)

    content, was_truncated = truncate_to_limit(content, SLACK_MAX_BYTES)
    if was_truncated:
        print(
            f"warning: content exceeded {SLACK_MAX_BYTES} bytes; truncated with '[truncated]' suffix.",
            file=sys.stderr,
        )

    try:
        post_to_webhook(url, {"text": content}, http_fn=http_fn)
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    print(f"OK: {args.channel} ({len(content.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
