#!/usr/bin/env python3
"""Synchronize Neolution XMind mindmaps (full + 3 section maps) and Markdown exports.

Responsibilities per language (en / ru):
1. Determine source of truth (`--source auto|full|parts`):
   - `full`: read `mindmap/xmind/{lang}/neolution(.ru).xmind` and rebuild the
     3 split section maps, the compressed/folded full map, and `NEOLUTION(.ru).md`.
   - `parts`: merge the 3 split section maps back into the full map (preserving
     root shell, theme, styles, custom level-1 branch structures, intra-branch and
     valid cross-branch relationships), then write compressed/folded full + split
     maps and `NEOLUTION(.ru).md`.
   - `auto` (default): inspect which files were saved by XMind (contain
     `Thumbnails/thumbnail.png`) or modified more recently. Refuses to guess if
     both the full map and a split part appear modified simultaneously.
2. Preserve all XMind node data verbatim: titles, `attributedTitle`, `style`,
   notes, labels, markers, boundaries, summaries, non-attached child groups
   (callouts, floating/detached topics), `relationships` (including `controlPoints`
   and `lineEndPoints`), theme, sheet style, extensions, and any embedded
   non-thumbnail resources (`resources/...`).
3. Normalize every `.xmind` archive deterministically:
   - Strip `Thumbnails/` (`Thumbnails/thumbnail.png`) and its manifest entry.
   - Compress with `ZIP_DEFLATED` (level 9) and fixed ZIP timestamps.
   - Keep `rootTopic` unfolded, set `"branch": "folded"` on all descendants that
     have `attached` children (`depth >= 1`), and omit `"branch"` on nodes without
     `attached` children.
   - Keep full map in `org.xmind.ui.map.clockwise` and split maps in
     `org.xmind.ui.logic.right` (updating both `rootTopic.structureClass` and
     `sheet.extensions` skeleton structure).
4. Regenerate `mindmap/NEOLUTION.md` and `mindmap/NEOLUTION.ru.md` with valid
   Markmap YAML frontmatter, CommonMark-safe nested/overlapping bold/italic runs,
   escaped literal asterisks and leading ordered-list markers, and preservation
   of existing inline code backticks on unchanged lines.
"""

from __future__ import annotations

import argparse
import copy
import io
import json
import os
import re
import stat
import sys
import tempfile
import time
import urllib.parse
import uuid
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

FIXED_ZIP_DATETIME = (2026, 1, 1, 0, 0, 0)
FULL_STRUCTURE_CLASS = "org.xmind.ui.map.clockwise"
PART_STRUCTURE_CLASS = "org.xmind.ui.logic.right"
SKELETON_EXT_PROVIDER = "org.xmind.ui.skeleton.structure.style"
THUMBNAIL_PREFIX = "Thumbnails/"
STANDARD_ARCHIVE_FILES = {"content.json", "metadata.json", "manifest.json", "content.xml"}
MTIME_EPSILON = 0.001

YAML_SPECIAL_LITERALS = frozenset(
    {"true", "false", "null", "~", "yes", "no", "on", "off", ".nan", ".inf", "-.inf", "+.inf"}
)
YAML_LEADING_INDICATORS = frozenset("-?:,[]{}#&*!|>'\"%@`")

DEFAULT_FRONTMATTER_BODY = (
    "markmap:\n"
    "  foldLevel: 2\n"
    "  layout: two-sided\n"
    "  theme: cards\n"
    "  wrapWidth: 280\n"
)


@dataclass(frozen=True)
class LangConfig:
    lang: str
    xmind_subdir: str
    full_filename: str
    part_filenames: tuple[str, str, str]
    md_filename: str


LANG_CONFIGS: dict[str, LangConfig] = {
    "en": LangConfig(
        lang="en",
        xmind_subdir="xmind/en",
        full_filename="neolution.xmind",
        part_filenames=(
            "1-diagnosis.xmind",
            "2-mechanics-of-liberation.xmind",
            "3-invisible-college.xmind",
        ),
        md_filename="NEOLUTION.md",
    ),
    "ru": LangConfig(
        lang="ru",
        xmind_subdir="xmind/ru",
        full_filename="neolution.ru.xmind",
        part_filenames=(
            "1-diagnosis.ru.xmind",
            "2-mechanics-of-liberation.ru.xmind",
            "3-invisible-college.ru.xmind",
        ),
        md_filename="NEOLUTION.ru.md",
    ),
}


@dataclass
class XMindArchive:
    content: list[dict[str, Any]]
    metadata: dict[str, Any]
    manifest: dict[str, Any]
    content_xml: bytes | None
    extra_files: dict[str, bytes]
    has_thumbnail: bool


@dataclass
class SyncReport:
    lang: str
    source: str
    source_reason: str
    node_count: int
    relationship_count: int
    dropped_cross_branch_rels: int
    written_files: list[Path]
    changed_files: list[Path]


class SyncError(RuntimeError):
    """Raised when an XMind archive is invalid or sync inputs conflict."""


def _validate_relationships(sheet: dict[str, Any], path: Path) -> list[dict[str, Any]]:
    rels = sheet.get("relationships")
    if rels is None:
        sheet["relationships"] = []
        return sheet["relationships"]
    if not isinstance(rels, list):
        raise SyncError(f"Invalid relationships field (expected list) in {path}")
    for rel in rels:
        if not isinstance(rel, dict):
            raise SyncError(f"Invalid relationship entry (expected object) in {path}")
    return rels


def read_xmind(path: Path) -> XMindArchive:
    """Read and strictly validate a single-sheet `.xmind` archive."""
    if not path.is_file():
        raise SyncError(f"XMind file not found: {path}")
    try:
        with zipfile.ZipFile(path, "r") as zf:
            names = zf.namelist()
            if "content.json" not in names or "metadata.json" not in names:
                raise SyncError(f"Missing content.json or metadata.json in {path}")
            content = json.loads(zf.read("content.json").decode("utf-8"))
            metadata = json.loads(zf.read("metadata.json").decode("utf-8"))
            manifest = (
                json.loads(zf.read("manifest.json").decode("utf-8"))
                if "manifest.json" in names
                else {"file-entries": {}}
            )
            content_xml = zf.read("content.xml") if "content.xml" in names else None
            has_thumbnail = any(
                n.startswith(THUMBNAIL_PREFIX) and not n.endswith("/") for n in names
            )
            extra_files: dict[str, bytes] = {}
            for info in zf.infolist():
                if info.is_dir():
                    continue
                if info.filename in STANDARD_ARCHIVE_FILES:
                    continue
                if info.filename.startswith(THUMBNAIL_PREFIX):
                    continue
                extra_files[info.filename] = zf.read(info.filename)
    except (zipfile.BadZipFile, json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
        raise SyncError(f"Failed to parse {path}: {exc}") from exc

    if not isinstance(content, list) or not content:
        raise SyncError(f"Invalid content.json sheet list in {path}")
    if len(content) != 1:
        raise SyncError(
            f"Unsupported multi-sheet XMind workbook in {path} "
            f"(found {len(content)} sheets; expected 1)"
        )
    sheet = content[0]
    if not isinstance(sheet, dict):
        raise SyncError(f"Invalid sheet object in {path}")
    if not isinstance(sheet.get("id"), str) or not sheet["id"]:
        raise SyncError(f"Sheet missing valid string id in {path}")
    if not isinstance(sheet.get("rootTopic"), dict):
        raise SyncError(f"Missing or invalid rootTopic in {path}")
    if not isinstance(metadata, dict):
        raise SyncError(f"Invalid metadata.json (expected object) in {path}")
    if not isinstance(manifest, dict):
        raise SyncError(f"Invalid manifest.json (expected object) in {path}")
    _validate_relationships(sheet, path)

    return XMindArchive(
        content=content,
        metadata=metadata,
        manifest=manifest,
        content_xml=content_xml,
        extra_files=extra_files,
        has_thumbnail=has_thumbnail,
    )


def _iter_child_topics(node: dict[str, Any]):
    children = node.get("children")
    if isinstance(children, dict):
        for group_nodes in children.values():
            if isinstance(group_nodes, list):
                for child in group_nodes:
                    if isinstance(child, dict):
                        yield child


def collect_topic_ids(node: dict[str, Any]) -> set[str]:
    """Collect all topic/summary/boundary IDs under `node`, ensuring uniqueness."""
    ids: set[str] = set()

    def walk(curr: dict[str, Any]) -> None:
        nid = curr.get("id")
        if not isinstance(nid, str) or not nid:
            raise SyncError(f"Topic missing valid id: {curr.get('title')!r}")
        if nid in ids:
            raise SyncError(f"Duplicate topic id detected: {nid}")
        ids.add(nid)
        for item_list_key in ("summaries", "boundaries"):
            items = curr.get(item_list_key)
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict) and isinstance(item.get("id"), str):
                        if item["id"] in ids:
                            raise SyncError(f"Duplicate {item_list_key} id: {item['id']}")
                        ids.add(item["id"])
        for child in _iter_child_topics(curr):
            walk(child)

    walk(node)
    return ids


def _has_attached_children(node: dict[str, Any]) -> bool:
    children = node.get("children")
    if not isinstance(children, dict):
        return False
    attached = children.get("attached")
    return isinstance(attached, list) and len(attached) > 0


def normalize_fold_state(root_topic: dict[str, Any]) -> None:
    """Keep root unfolded, fold every descendant with attached children, clear branch otherwise."""

    def walk(node: dict[str, Any], depth: int) -> None:
        if depth == 0:
            node.pop("branch", None)
        elif _has_attached_children(node):
            node["branch"] = "folded"
        else:
            node.pop("branch", None)
        for child in _iter_child_topics(node):
            walk(child, depth + 1)

    walk(root_topic, 0)


def compute_arrangeable_layer_order(sheet: dict[str, Any]) -> list[str]:
    """Build arrangeableLayerOrder containing rootTopic and any floating (detached) topics."""
    root = sheet["rootTopic"]
    root_id = root["id"]
    children = root.get("children")
    detached_ids: list[str] = []
    if isinstance(children, dict) and isinstance(children.get("detached"), list):
        for item in children["detached"]:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                detached_ids.append(item["id"])

    valid_ids = {root_id, *detached_ids}
    ordered: list[str] = []
    existing = sheet.get("arrangeableLayerOrder")
    if isinstance(existing, list):
        for eid in existing:
            if isinstance(eid, str) and eid in valid_ids and eid not in ordered:
                ordered.append(eid)
    if root_id not in ordered:
        ordered.insert(0, root_id)
    for did in detached_ids:
        if did not in ordered:
            ordered.append(did)
    return ordered


def set_sheet_structure(sheet: dict[str, Any], structure_class: str) -> None:
    """Set rootTopic.structureClass and matching skeleton extension."""
    sheet["rootTopic"]["structureClass"] = structure_class
    extensions = sheet.get("extensions")
    if isinstance(extensions, list):
        for ext in extensions:
            if (
                isinstance(ext, dict)
                and ext.get("provider") == SKELETON_EXT_PROVIDER
                and isinstance(ext.get("content"), dict)
                and "centralTopic" in ext["content"]
            ):
                ext["content"]["centralTopic"] = structure_class


def _filter_extra_files_for_sheet(
    sheet: dict[str, Any], extra_files: dict[str, bytes]
) -> dict[str, bytes]:
    """Keep non-thumbnail archive files referenced by this sheet (or non-resource files)."""
    if not extra_files:
        return {}
    serialized = json.dumps(sheet, ensure_ascii=False, separators=(",", ":"))
    kept: dict[str, bytes] = {}
    for filename, data in extra_files.items():
        if filename.startswith("resources/"):
            quoted = urllib.parse.quote(filename, safe="/")
            if filename in serialized or quoted in serialized:
                kept[filename] = data
        else:
            kept[filename] = data
    return kept


def serialize_xmind_bytes(
    content: list[dict[str, Any]],
    metadata: dict[str, Any],
    content_xml: bytes | None,
    extra_files: dict[str, bytes],
) -> bytes:
    """Deterministically serialize a single-sheet XMind archive into compressed ZIP bytes."""
    sheet = content[0]
    if metadata.get("activeSheetId") != sheet.get("id"):
        raise SyncError("metadata.activeSheetId does not match content[0].id")

    topic_ids = collect_topic_ids(sheet["rootTopic"])
    for rel in sheet.get("relationships", []):
        e1, e2 = rel.get("end1Id"), rel.get("end2Id")
        if e1 not in topic_ids or e2 not in topic_ids:
            raise SyncError(
                f"Dangling relationship {rel.get('id')}: end1Id={e1}, end2Id={e2}"
            )

    manifest_entries: dict[str, dict[str, Any]] = {
        "content.json": {},
        "metadata.json": {},
    }
    for filename in sorted(extra_files):
        manifest_entries[filename] = {}

    manifest = {"file-entries": manifest_entries}

    payloads: list[tuple[str, bytes]] = [
        (
            "content.json",
            json.dumps(content, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
        ),
        (
            "metadata.json",
            json.dumps(metadata, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
        ),
        (
            "manifest.json",
            json.dumps(manifest, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
        ),
    ]
    if content_xml is not None:
        payloads.append(("content.xml", content_xml))
    for filename in sorted(extra_files):
        payloads.append((filename, extra_files[filename]))

    buf = io.BytesIO()
    with zipfile.ZipFile(
        buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as zout:
        for arcname, data in payloads:
            info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_DATETIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zout.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return buf.getvalue()


def atomic_write_bytes(path: Path, data: bytes) -> bool:
    """Atomically write bytes to `path` if content differs, preserving file permissions."""
    existed = path.is_file()
    if existed and path.read_bytes() == data:
        return False
    target_mode = stat.S_IMODE(path.stat().st_mode) if existed else 0o644
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp_path, target_mode)
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise
    return True


def _existing_sheet_meta(path: Path) -> tuple[str | None, str | None]:
    """Return existing (sheet.id, sheet.revisionId) from an existing `.xmind` if readable."""
    if not path.is_file():
        return None, None
    try:
        arc = read_xmind(path)
        sheet = arc.content[0]
        sid = sheet.get("id") if isinstance(sheet.get("id"), str) else None
        rid = sheet.get("revisionId") if isinstance(sheet.get("revisionId"), str) else None
        return sid, rid
    except SyncError:
        return None, None


def _is_bold(props: dict[str, Any]) -> bool:
    weight = props.get("fo:font-weight")
    if isinstance(weight, int):
        return weight >= 600
    if isinstance(weight, str):
        w = weight.strip().lower()
        if w == "bold":
            return True
        if w.isdigit():
            return int(w) >= 600
    return False


def _is_italic(props: dict[str, Any]) -> bool:
    style = props.get("fo:font-style")
    return isinstance(style, str) and style.strip().lower() == "italic"


def _safe_str(val: Any) -> str:
    return "" if val is None else str(val)


def _escape_md_text(text: str) -> str:
    """Escape literal asterisks and collapse hard newlines inside a topic title."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")
    return text.replace("*", r"\*")


def _merge_adjacent_runs(runs: list[tuple[str, bool, bool]]) -> list[tuple[str, bool, bool]]:
    merged: list[tuple[str, bool, bool]] = []
    for text, b, i in runs:
        if not text:
            continue
        if merged and merged[-1][1] == b and merged[-1][2] == i:
            merged[-1] = (merged[-1][0] + text, b, i)
        else:
            merged.append((text, b, i))
    return merged


def _normalize_styled_runs(runs: list[tuple[str, bool, bool]]) -> list[tuple[str, bool, bool]]:
    """Move boundary whitespace out of opening/closing emphasis runs for valid CommonMark."""
    runs = _merge_adjacent_runs(runs)
    if not runs:
        return []

    # 1. Strip redundant styles on whitespace-only runs (iterate to fixed point
    # so consecutive boundary whitespace-only runs all settle to plain)
    while True:
        ws_fixed: list[tuple[str, bool, bool]] = []
        for idx, (text, b, i) in enumerate(runs):
            if text.strip() == "":
                prev_b, prev_i = (
                    (runs[idx - 1][1], runs[idx - 1][2]) if idx > 0 else (False, False)
                )
                next_b, next_i = (
                    (runs[idx + 1][1], runs[idx + 1][2])
                    if idx + 1 < len(runs)
                    else (False, False)
                )
                ws_fixed.append((text, b and prev_b and next_b, i and prev_i and next_i))
            else:
                ws_fixed.append((text, b, i))
        new_runs = _merge_adjacent_runs(ws_fixed)
        if new_runs == runs:
            break
        runs = new_runs

    # 2. Split leading/trailing whitespace outside emphasis boundaries
    split_runs: list[tuple[str, bool, bool]] = []
    for idx, (text, b, i) in enumerate(runs):
        if not b and not i:
            split_runs.append((text, False, False))
            continue
        if text.strip() == "":
            split_runs.append((text, b, i))
            continue

        prev_b, prev_i = (runs[idx - 1][1], runs[idx - 1][2]) if idx > 0 else (False, False)
        next_b, next_i = (
            (runs[idx + 1][1], runs[idx + 1][2]) if idx + 1 < len(runs) else (False, False)
        )

        lead_len = len(text) - len(text.lstrip())
        trail_len = len(text) - len(text.rstrip())
        lead_ws = text[:lead_len]
        core = text[lead_len : len(text) - trail_len if trail_len else len(text)]
        trail_ws = text[len(text) - trail_len :] if trail_len else ""

        # Move leading whitespace out whenever a style opens, or across a true
        # cross-overlap transition (e.g. Bold -> Bold+Italic -> Italic).
        prev2_b, prev2_i = (
            (runs[idx - 2][1], runs[idx - 2][2]) if idx > 1 else (False, False)
        )
        opening_here = (b and not prev_b) or (i and not prev_i)
        true_overlap_from_prev = (
            (prev_b and prev_i)
            and ((b and not i and prev2_i and not prev2_b) or (i and not b and prev2_b and not prev2_i))
        )
        if lead_ws and (opening_here or true_overlap_from_prev):
            if true_overlap_from_prev:
                split_runs.append((lead_ws, False, False))
            else:
                split_runs.append((lead_ws, b and prev_b, i and prev_i))
            lead_ws = ""

        # Move trailing whitespace out whenever any active style closes here
        closing_here = (b and not next_b) or (i and not next_i)
        overlapping_to_next = (next_b and next_i) and ((b and not i) or (i and not b))
        if trail_ws and (closing_here or (not overlapping_to_next and (b != next_b or i != next_i))):
            split_runs.append((lead_ws + core, b, i))
            split_runs.append((trail_ws, b and next_b, i and next_i))
        else:
            split_runs.append((lead_ws + core + trail_ws, b, i))

    return _merge_adjacent_runs(split_runs)


def _needs_html_emphasis_tags(runs: list[tuple[str, bool, bool]]) -> bool:
    """Return True if Markdown `*`/`**`/`***` delimiters would be ambiguous in CommonMark.

    Triggers on:
    - Cross-overlapping bold/italic transitions (`(T,F)->(T,T)->(F,T)` or reverse).
    - Direct adjacent close+open style switches (`(T,F)->(F,T)` or `(F,T)->(T,F)`),
      which merge `**` + `*` into an ambiguous intraword `***`.
    - Splitting a simultaneously-opened `***` (`(F,F)->(T,T)`) where only one of
      bold/italic closes while the other continues.
    """
    stack: list[str] = []
    opened_together = False

    for _, want_b, want_i in runs:
        has_b = "**" in stack
        has_i = "*" in stack

        # Direct style swap merges closing and opening asterisks into `***`
        if (has_b and not has_i and want_i and not want_b) or (
            has_i and not has_b and want_b and not want_i
        ):
            return True

        # Splitting a simultaneously opened `***` (only one style turns off)
        if opened_together and has_b and has_i and (want_b != want_i):
            return True

        # Cross-overlap (closing the bottom of the stack while top stays active)
        if has_b and not want_b and has_i and want_i and stack[-1] == "*":
            return True
        if has_i and not want_i and has_b and want_b and stack[-1] == "**":
            return True

        if has_b and not want_b and has_i and not want_i:
            stack.clear()
            opened_together = False
        elif has_b and not want_b:
            while stack and stack.pop() != "**":
                pass
            opened_together = False
        elif has_i and not want_i:
            while stack and stack.pop() != "*":
                pass
            opened_together = False

        opening_b = want_b and "**" not in stack
        opening_i = want_i and "*" not in stack
        if opening_b and opening_i:
            opened_together = True
        if opening_b:
            stack.append("**")
        if opening_i:
            stack.append("*")

    return False


def _render_runs_html_tags(runs: list[tuple[str, bool, bool]]) -> str:
    """Render overlapping bold/italic runs cleanly using CommonMark-safe HTML tags."""
    out: list[str] = []
    stack: list[str] = []  # "strong" or "em"

    def close_until(tag: str) -> list[str]:
        reopen: list[str] = []
        while stack:
            top = stack.pop()
            out.append(f"</{top}>")
            if top == tag:
                break
            reopen.append(top)
        return list(reversed(reopen))

    for raw_text, want_b, want_i in runs:
        has_b = "strong" in stack
        has_i = "em" in stack
        reopen: list[str] = []
        if has_b and not want_b and has_i and not want_i:
            while stack:
                out.append(f"</{stack.pop()}>")
        elif has_b and not want_b:
            reopen.extend(close_until("strong"))
        elif has_i and not want_i:
            reopen.extend(close_until("em"))

        for tag in reopen:
            if (tag == "strong" and want_b) or (tag == "em" and want_i):
                if tag not in stack:
                    out.append(f"<{tag}>")
                    stack.append(tag)
        if want_b and "strong" not in stack:
            out.append("<strong>")
            stack.append("strong")
        if want_i and "em" not in stack:
            out.append("<em>")
            stack.append("em")
        out.append(_escape_md_text(raw_text))

    while stack:
        out.append(f"</{stack.pop()}>")
    return "".join(out)


def _render_runs_markdown_stars(runs: list[tuple[str, bool, bool]]) -> str:
    """Render non-overlapping bold/italic runs using standard Markdown `*`/`**`/`***`."""
    out: list[str] = []
    stack: list[str] = []  # "**" or "*"

    for raw_text, want_b, want_i in runs:
        has_b = "**" in stack
        has_i = "*" in stack

        if has_b and not want_b and has_i and not want_i:
            while stack:
                out.append(stack.pop())
        elif has_b and not want_b:
            while stack:
                top = stack.pop()
                out.append(top)
                if top == "**":
                    break
        elif has_i and not want_i:
            while stack:
                top = stack.pop()
                out.append(top)
                if top == "*":
                    break

        if want_b and "**" not in stack:
            out.append("**")
            stack.append("**")
        if want_i and "*" not in stack:
            out.append("*")
            stack.append("*")

        out.append(_escape_md_text(raw_text))

    while stack:
        out.append(stack.pop())
    return "".join(out)


def format_topic_title_md(node: dict[str, Any], *, is_list_item: bool = False) -> str:
    """Render an XMind topic title (with `attributedTitle` spans) to valid CommonMark."""
    runs = node.get("attributedTitle")
    raw_runs: list[tuple[str, bool, bool]] = []
    if isinstance(runs, list):
        for run in runs:
            if not isinstance(run, dict):
                continue
            raw_text = _safe_str(run.get("text"))
            if raw_text:
                raw_runs.append((raw_text, _is_bold(run), _is_italic(run)))

    normalized = _normalize_styled_runs(raw_runs)
    if not normalized:
        rendered = _escape_md_text(_safe_str(node.get("title")))
    elif _needs_html_emphasis_tags(normalized):
        rendered = _render_runs_html_tags(normalized)
    else:
        rendered = _render_runs_markdown_stars(normalized)

    # Prevent `- 1. Foo` from being parsed as a nested ordered list in Markdown/Markmap.
    if is_list_item:
        rendered = re.sub(r"^(\d+)\.(?=\s)", r"\1\\.", rendered)
    return rendered


def format_yaml_scalar(value: str) -> str:
    """Format a YAML scalar value, quoting only when needed for safe YAML parsing."""
    if not value:
        return '""'
    needs_quote = (
        value != value.strip()
        or value[0] in YAML_LEADING_INDICATORS
        or value.endswith(":")
        or ": " in value
        or " #" in value
        or "\t" in value
        or value.lower() in YAML_SPECIAL_LITERALS
        or re.fullmatch(r"[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?", value) is not None
        or re.fullmatch(r"[+-]?0[xXoObB][0-9a-fA-F_]+", value) is not None
        or re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:[T\s].*)?", value) is not None
        or re.fullmatch(r"[+-]?\d+(?::\d+)+(?:\.\d+)?", value) is not None
    )
    if needs_quote:
        return json.dumps(value, ensure_ascii=False)
    return value


def _extract_existing_frontmatter_and_backticks(
    existing_md_text: str | None,
) -> tuple[str | None, dict[str, str]]:
    """Extract existing YAML frontmatter body (minus top-level title) and backticked lines."""
    if not existing_md_text:
        return None, {}

    frontmatter_body: str | None = None
    lines = existing_md_text.splitlines()
    body_start = 0
    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                fm_lines = [
                    ln for ln in lines[1:idx] if not ln.startswith("title:")
                ]
                frontmatter_body = "\n".join(fm_lines) + ("\n" if fm_lines else "")
                body_start = idx + 1
                break

    backtick_candidates: dict[str, str | None] = {}
    for ln in lines[body_start:]:
        if "`" in ln:
            stripped = ln.replace("`", "")
            if stripped not in backtick_candidates:
                backtick_candidates[stripped] = ln
            elif backtick_candidates[stripped] != ln:
                backtick_candidates[stripped] = None
    backtick_map = {k: v for k, v in backtick_candidates.items() if v is not None}
    return frontmatter_body, backtick_map


def render_markdown(
    root_topic: dict[str, Any], existing_md_text: str | None = None
) -> str:
    """Render `root_topic` into Markmap-compatible Markdown matching repo style."""
    existing_fm_body, backtick_map = _extract_existing_frontmatter_and_backticks(
        existing_md_text
    )
    fm_body = existing_fm_body if existing_fm_body is not None else DEFAULT_FRONTMATTER_BODY

    title = _safe_str(root_topic.get("title")).replace("\r", " ").replace("\n", " ")
    lines: list[str] = ["---", f"title: {format_yaml_scalar(title)}"]
    if fm_body:
        lines.extend(fm_body.rstrip("\n").splitlines())
    lines.append("---")

    def emit_line(candidate: str) -> None:
        lines.append(backtick_map.get(candidate, candidate))

    def walk(node: dict[str, Any], depth: int) -> None:
        text = format_topic_title_md(node, is_list_item=(depth >= 2))
        if depth == 1:
            lines.append("")
            emit_line(f"## {text}")
        elif depth >= 2:
            emit_line(f"{'  ' * (depth - 2)}- {text}")
        children = node.get("children")
        attached = children.get("attached") if isinstance(children, dict) else None
        if isinstance(attached, list):
            for child in attached:
                if isinstance(child, dict):
                    walk(child, depth + 1)

    root_children = root_topic.get("children")
    root_attached = (
        root_children.get("attached") if isinstance(root_children, dict) else None
    )
    if isinstance(root_attached, list):
        for branch in root_attached:
            if isinstance(branch, dict):
                walk(branch, 1)

    return "\n".join(lines) + "\n"


def detect_source(cfg: LangConfig, xmind_dir: Path) -> tuple[str, str]:
    """Detect whether to sync from `full` or `parts`, aborting on conflict."""
    full_path = xmind_dir / cfg.full_filename
    part_paths = [xmind_dir / p for p in cfg.part_filenames]

    if not full_path.is_file():
        raise SyncError(f"Full map missing: {full_path}")
    missing_parts = [p for p in part_paths if not p.is_file()]
    if missing_parts:
        return "full", f"split files missing ({', '.join(p.name for p in missing_parts)})"

    full_arc = read_xmind(full_path)
    part_arcs = [(p, read_xmind(p)) for p in part_paths]

    full_mtime = full_path.stat().st_mtime
    part_mtimes = {p: p.stat().st_mtime for p in part_paths}
    newest_part = max(part_paths, key=lambda p: part_mtimes[p])

    full_dirty = full_arc.has_thumbnail
    dirty_parts = [p for p, arc in part_arcs if arc.has_thumbnail]

    if full_dirty and dirty_parts:
        raise SyncError(
            f"[{cfg.lang}] Conflict: both full map ({full_path.name}) and split "
            f"map(s) ({', '.join(p.name for p in dirty_parts)}) contain XMind "
            f"thumbnails (both were edited). Re-run explicitly with "
            f"--source full or --source parts."
        )
    if full_dirty:
        if part_mtimes[newest_part] > full_mtime + MTIME_EPSILON:
            raise SyncError(
                f"[{cfg.lang}] Conflict: {full_path.name} has an XMind thumbnail, "
                f"but {newest_part.name} has a newer modification time. Re-run "
                f"explicitly with --source full or --source parts."
            )
        return "full", f"{full_path.name} was saved by XMind"
    if dirty_parts:
        newest_dirty_mtime = max(part_mtimes[p] for p in dirty_parts)
        if full_mtime > newest_dirty_mtime + MTIME_EPSILON:
            raise SyncError(
                f"[{cfg.lang}] Conflict: split map(s) "
                f"({', '.join(p.name for p in dirty_parts)}) have XMind thumbnails, "
                f"but {full_path.name} has a newer modification time. Re-run "
                f"explicitly with --source full or --source parts."
            )
        return "parts", f"split map(s) saved by XMind: {', '.join(p.name for p in dirty_parts)}"

    # Neither has thumbnails: rely on mtime (sync guarantees full_mtime >= max(part_mtimes))
    if part_mtimes[newest_part] > full_mtime + MTIME_EPSILON:
        return "parts", f"{newest_part.name} is newer than {full_path.name}"
    return "full", f"{full_path.name} is up to date or newest"


def _merge_parts_into_full(cfg: LangConfig, xmind_dir: Path) -> XMindArchive:
    """Merge the 3 split section maps into the full map archive."""
    full_path = xmind_dir / cfg.full_filename
    part_paths = [xmind_dir / p for p in cfg.part_filenames]

    base_full = read_xmind(full_path)
    part_arcs = [read_xmind(p) for p in part_paths]

    merged_sheet = copy.deepcopy(base_full.content[0])
    merged_root = merged_sheet["rootTopic"]
    if not isinstance(merged_root.get("children"), dict):
        merged_root["children"] = {}

    base_attached = merged_root["children"].get("attached")
    base_branch_structures: dict[str, str] = {}
    if isinstance(base_attached, list):
        for b in base_attached:
            if (
                isinstance(b, dict)
                and isinstance(b.get("id"), str)
                and isinstance(b.get("structureClass"), str)
            ):
                base_branch_structures[b["id"]] = b["structureClass"]

    merged_root["class"] = "topic"
    set_sheet_structure(merged_sheet, FULL_STRUCTURE_CLASS)

    new_branches: list[dict[str, Any]] = []
    part_branch_id_sets: list[set[str]] = []
    merged_rels: list[dict[str, Any]] = []
    seen_rel_ids: set[str] = set()
    merged_extra_files = dict(base_full.extra_files)
    hoisted_detached: list[dict[str, Any]] = []

    for part_arc in part_arcs:
        part_sheet = part_arc.content[0]
        branch = copy.deepcopy(part_sheet["rootTopic"])

        # Hoist any floating (detached) topics added in a split part onto full rootTopic
        branch_children = branch.get("children")
        if isinstance(branch_children, dict) and "detached" in branch_children:
            detached_items = branch_children.pop("detached")
            if isinstance(detached_items, list):
                hoisted_detached.extend(
                    item for item in detached_items if isinstance(item, dict)
                )
            if not branch_children:
                branch.pop("children", None)

        # Demote split rootTopic back to normal level-1 branch
        branch.pop("class", None)
        bid = branch.get("id")
        if branch.get("structureClass") == PART_STRUCTURE_CLASS:
            if isinstance(bid, str) and bid in base_branch_structures:
                branch["structureClass"] = base_branch_structures[bid]
            else:
                branch.pop("structureClass", None)

        branch_ids = collect_topic_ids(branch)
        part_branch_id_sets.append(branch_ids)
        new_branches.append(branch)

        for rel in part_sheet.get("relationships", []):
            rid = rel.get("id")
            if isinstance(rid, str):
                if rid in seen_rel_ids:
                    continue
                seen_rel_ids.add(rid)
            merged_rels.append(copy.deepcopy(rel))

        merged_extra_files.update(part_arc.extra_files)

    merged_root["children"]["attached"] = new_branches
    if hoisted_detached:
        existing_detached = merged_root["children"].get("detached")
        if not isinstance(existing_detached, list):
            existing_detached = []
        existing_det_ids = {
            d.get("id") for d in existing_detached if isinstance(d, dict)
        }
        for item in hoisted_detached:
            if item.get("id") not in existing_det_ids:
                existing_detached.append(item)
                existing_det_ids.add(item.get("id"))
        merged_root["children"]["detached"] = existing_detached

    all_ids = collect_topic_ids(merged_root)

    # Preserve any valid cross-branch relationships that existed in base full map
    for rel in base_full.content[0].get("relationships", []):
        rid = rel.get("id")
        e1, e2 = rel.get("end1Id"), rel.get("end2Id")
        if isinstance(rid, str) and rid in seen_rel_ids:
            continue
        if e1 in all_ids and e2 in all_ids:
            same_branch = any(e1 in bset and e2 in bset for bset in part_branch_id_sets)
            if not same_branch:
                if isinstance(rid, str):
                    seen_rel_ids.add(rid)
                merged_rels.append(copy.deepcopy(rel))

    final_rels = [
        r
        for r in merged_rels
        if r.get("end1Id") in all_ids and r.get("end2Id") in all_ids
    ]

    # Preserve original relationship ordering where possible
    base_rel_order = {
        r["id"]: idx
        for idx, r in enumerate(base_full.content[0].get("relationships", []))
        if isinstance(r.get("id"), str)
    }
    final_rels.sort(
        key=lambda r: base_rel_order.get(
            r.get("id") if isinstance(r.get("id"), str) else "", len(base_rel_order)
        )
    )
    merged_sheet["relationships"] = final_rels
    merged_sheet["arrangeableLayerOrder"] = compute_arrangeable_layer_order(merged_sheet)

    merged_meta = copy.deepcopy(base_full.metadata)
    merged_meta["activeSheetId"] = merged_sheet["id"]

    return XMindArchive(
        content=[merged_sheet],
        metadata=merged_meta,
        manifest=base_full.manifest,
        content_xml=base_full.content_xml,
        extra_files=merged_extra_files,
        has_thumbnail=False,
    )


def sync_language(
    mindmap_dir: Path,
    lang: str,
    source_mode: str = "auto",
    check_only: bool = False,
) -> SyncReport:
    """Synchronize all 4 XMind files and the Markdown file for one language."""
    if lang not in LANG_CONFIGS:
        raise SyncError(f"Unsupported language: {lang}")

    cfg = LANG_CONFIGS[lang]
    xmind_dir = mindmap_dir / cfg.xmind_subdir
    full_path = xmind_dir / cfg.full_filename
    part_paths = [xmind_dir / p for p in cfg.part_filenames]
    md_path = mindmap_dir / cfg.md_filename

    if source_mode == "auto":
        resolved_source, reason = detect_source(cfg, xmind_dir)
    elif source_mode in ("full", "parts"):
        resolved_source, reason = source_mode, f"explicit --source {source_mode}"
    else:
        raise SyncError(f"Invalid source mode: {source_mode}")

    if resolved_source == "parts":
        full_arc = _merge_parts_into_full(cfg, xmind_dir)
    else:
        full_arc = read_xmind(full_path)

    # Prepare normalized full map
    full_sheet = copy.deepcopy(full_arc.content[0])
    full_root = full_sheet["rootTopic"]
    root_children = full_root.get("children")
    branches = root_children.get("attached") if isinstance(root_children, dict) else None
    if not isinstance(branches, list) or len(branches) != len(cfg.part_filenames):
        got = len(branches) if isinstance(branches, list) else 0
        raise SyncError(
            f"[{lang}] Expected {len(cfg.part_filenames)} top-level branches in "
            f"{full_path}, found {got}"
        )

    full_root["class"] = "topic"
    set_sheet_structure(full_sheet, FULL_STRUCTURE_CLASS)
    normalize_fold_state(full_root)
    full_sheet["arrangeableLayerOrder"] = compute_arrangeable_layer_order(full_sheet)

    full_ids = collect_topic_ids(full_root)
    full_rels = [
        copy.deepcopy(r)
        for r in full_sheet.get("relationships", [])
        if r.get("end1Id") in full_ids and r.get("end2Id") in full_ids
    ]
    full_sheet["relationships"] = full_rels

    full_meta = copy.deepcopy(full_arc.metadata)
    full_meta["activeSheetId"] = full_sheet["id"]
    full_extra = _filter_extra_files_for_sheet(full_sheet, full_arc.extra_files)
    full_bytes = serialize_xmind_bytes(
        [full_sheet], full_meta, full_arc.content_xml, full_extra
    )

    # Prepare 3 split section maps
    used_sheet_ids = {full_sheet["id"]}
    part_payloads: list[tuple[Path, bytes]] = []
    assigned_rel_indices: set[int] = set()

    for idx, (part_path, branch_orig) in enumerate(zip(part_paths, branches)):
        branch = copy.deepcopy(branch_orig)
        branch["class"] = "topic"
        normalize_fold_state(branch)
        branch_ids = collect_topic_ids(branch)

        existing_sid, existing_rid = _existing_sheet_meta(part_path)
        if existing_sid and existing_sid not in used_sheet_ids:
            part_sheet_id = existing_sid
        else:
            part_sheet_id = str(
                uuid.uuid5(uuid.NAMESPACE_URL, f"neolution-xmind:{lang}:{branch['id']}")
            )
        used_sheet_ids.add(part_sheet_id)

        part_rev_id = existing_rid or str(
            uuid.uuid5(uuid.NAMESPACE_URL, f"neolution-xmind-rev:{lang}:{branch['id']}")
        )

        part_sheet = copy.deepcopy(full_sheet)
        part_sheet["id"] = part_sheet_id
        part_sheet["revisionId"] = part_rev_id
        part_sheet["title"] = _safe_str(branch.get("title")) or f"Part {idx + 1}"
        part_sheet["rootTopic"] = branch
        set_sheet_structure(part_sheet, PART_STRUCTURE_CLASS)
        part_sheet["arrangeableLayerOrder"] = compute_arrangeable_layer_order(part_sheet)

        part_rels: list[dict[str, Any]] = []
        for r_idx, rel in enumerate(full_rels):
            if rel.get("end1Id") in branch_ids and rel.get("end2Id") in branch_ids:
                assigned_rel_indices.add(r_idx)
                part_rels.append(copy.deepcopy(rel))
        part_sheet["relationships"] = part_rels

        part_meta = copy.deepcopy(full_meta)
        part_meta["activeSheetId"] = part_sheet_id
        part_extra = _filter_extra_files_for_sheet(part_sheet, full_arc.extra_files)
        part_bytes = serialize_xmind_bytes(
            [part_sheet], part_meta, full_arc.content_xml, part_extra
        )
        part_payloads.append((part_path, part_bytes))

    dropped_cross_branch = len(full_rels) - len(assigned_rel_indices)

    # Prepare Markdown
    existing_md = md_path.read_text(encoding="utf-8") if md_path.is_file() else None
    md_bytes = render_markdown(full_root, existing_md_text=existing_md).encode("utf-8")

    # Write parts first, then full map, then MD
    outputs: list[tuple[Path, bytes]] = [
        *part_payloads,
        (full_path, full_bytes),
        (md_path, md_bytes),
    ]

    written_files: list[Path] = []
    changed_files: list[Path] = []
    for target_path, data in outputs:
        differs = (not target_path.is_file()) or (target_path.read_bytes() != data)
        if differs:
            changed_files.append(target_path)
            if not check_only:
                atomic_write_bytes(target_path, data)
                written_files.append(target_path)

    # Guarantee post-sync invariant: full_mtime >= max(part_mtimes), even when full_path
    # had identical bytes and was not rewritten.
    if not check_only and full_path.is_file() and all(p.is_file() for p in part_paths):
        max_part_mtime = max(p.stat().st_mtime for p in part_paths)
        if full_path.stat().st_mtime < max_part_mtime:
            bumped = max(time.time(), max_part_mtime)
            os.utime(full_path, (bumped, bumped))

    return SyncReport(
        lang=lang,
        source=resolved_source,
        source_reason=reason,
        node_count=len(full_ids),
        relationship_count=len(full_rels),
        dropped_cross_branch_rels=dropped_cross_branch,
        written_files=written_files,
        changed_files=changed_files,
    )


def default_mindmap_dir() -> Path:
    return Path(__file__).resolve().parent.parent


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Synchronize Neolution XMind maps (full + 3 split parts) and "
            "Markdown exports (NEOLUTION.md / NEOLUTION.ru.md)."
        )
    )
    parser.add_argument(
        "--lang",
        choices=("all", "en", "ru"),
        default="all",
        help="Language edition to sync (default: all).",
    )
    parser.add_argument(
        "--source",
        choices=("auto", "full", "parts"),
        default="auto",
        help=(
            "Source of truth: 'full' (neolution*.xmind), 'parts' (3 split maps), "
            "or 'auto' (detect via XMind thumbnail / mtime, default)."
        ),
    )
    parser.add_argument(
        "--mindmap-dir",
        type=Path,
        default=default_mindmap_dir(),
        help="Path to the mindmap/ directory (default: parent of scripts/).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Dry-run check: exit with status 1 if any file is out of sync.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    langs = ["en", "ru"] if args.lang == "all" else [args.lang]

    any_out_of_sync = False
    try:
        for lang in langs:
            report = sync_language(
                mindmap_dir=args.mindmap_dir,
                lang=lang,
                source_mode=args.source,
                check_only=args.check,
            )
            status = "OUT OF SYNC" if report.changed_files else "UP TO DATE"
            action = "checked" if args.check else "synced"
            print(
                f"[{report.lang}] {action} ({status}) | source={report.source} "
                f"({report.source_reason}) | nodes={report.node_count} | "
                f"rels={report.relationship_count} | "
                f"changed={len(report.changed_files)}"
            )
            for path in report.changed_files:
                verb = "would update" if args.check else "updated"
                print(f"  - {verb}: {path.relative_to(args.mindmap_dir)}")
            if report.dropped_cross_branch_rels:
                print(
                    f"  ! warning: {report.dropped_cross_branch_rels} cross-branch "
                    f"relationship(s) kept in full map but omitted from split maps",
                    file=sys.stderr,
                )
            if report.changed_files:
                any_out_of_sync = True
    except SyncError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.check and any_out_of_sync:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
