#!/usr/bin/env python3
"""Build, validate, and optionally publish the NEOlution Hugging Face Dataset.

Reads only git-tracked, explicitly allowlisted files from the repository, writes
output strictly outside the source tree, validates all 5 JSONL configurations
against explicit PyArrow schemas (unexpected_field_behavior="error"), and
generates a dynamic Hugging Face Dataset Card (README.md).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml

# Canonical allowlist of tracked files included verbatim in `documents.jsonl`.
DOCUMENT_SPECS: list[dict[str, str]] = [
    {
        "doc_id": "preprint_en",
        "path": "README.md",
        "language": "en",
        "category": "preprint",
        "title": "Beyond Materialist Determinism: Limits of Agency and the Psychophysiological Mechanics of Disidentification",
    },
    {
        "doc_id": "preprint_ru",
        "path": "README.ru.md",
        "language": "ru",
        "category": "preprint",
        "title": "За пределами материалистического детерминизма: Границы агентности и психофизиологическая механика разотождествления",
    },
    {
        "doc_id": "manifesto_en",
        "path": "GENESIS.md",
        "language": "en",
        "category": "manifesto",
        "title": "THE INVISIBLE COLLEGE 2.0: Manifesto & Genesis Architecture",
    },
    {
        "doc_id": "manifesto_ru",
        "path": "GENESIS.ru.md",
        "language": "ru",
        "category": "manifesto",
        "title": "НЕВИДИМЫЙ КОЛЛЕДЖ 2.0: Манифест и Архитектура Генезиса",
    },
    {
        "doc_id": "formal_readme_en",
        "path": "formal/README.md",
        "language": "en",
        "category": "formal_appendix",
        "title": "NEOlution — Mathematical Appendix: Machine-Checked Proofs of Cited No-Go Theorems (Lean 4)",
    },
    {
        "doc_id": "formal_readme_ru",
        "path": "formal/README.ru.md",
        "language": "ru",
        "category": "formal_appendix",
        "title": "НЕОлюция — Математическое приложение: машинная верификация цитируемых no-go теорем (Lean 4)",
    },
    {
        "doc_id": "lean_root",
        "path": "formal/NEOlution.lean",
        "language": "lean4",
        "category": "lean4_source",
        "title": "NEOlution Lean 4 Root Module",
    },
    {
        "doc_id": "lean_node1",
        "path": "formal/NEOlution/Node1_VolitionalRegress.lean",
        "language": "lean4",
        "category": "lean4_source",
        "title": "Node 1 (§1.1): Well-Founded Volitional Regress (Lean 4)",
    },
    {
        "doc_id": "lean_node2",
        "path": "formal/NEOlution/Node2_QuantumContextuality.lean",
        "language": "lean4",
        "category": "lean4_source",
        "title": "Node 2 (§2.1): Quantum Contextuality, Bell–CHSH & Non-Separability (Lean 4)",
    },
    {
        "doc_id": "lean_node4",
        "path": "formal/NEOlution/Node4_MetaLogicalLimits.lean",
        "language": "lean4",
        "category": "lean4_source",
        "title": "Node 4 (§4.1): Definable-Class Lawvere Fixed-Point & Tarski Undefinability (Lean 4)",
    },
    {
        "doc_id": "karma_ledger",
        "path": "KARMA.md",
        "language": "en",
        "category": "ledger",
        "title": "KARMA LEDGER — Contextual Memory of the Invisible College",
    },
    {
        "doc_id": "llms_index",
        "path": "llms.txt",
        "language": "multilingual",
        "category": "index",
        "title": "NEOlution & Invisible College 2.0 — llms.txt Index",
    },
    {
        "doc_id": "yoga_sutras_en",
        "path": "patanjali/YOGA_SUTRAS.md",
        "language": "en",
        "category": "primary_source",
        "title": "Patanjali's Yoga Sutras (Pātañjala-Yoga-Sūtrāṇi) — Grammar-Grounded English Edition",
    },
    {
        "doc_id": "yoga_sutras_ru",
        "path": "patanjali/YOGA_SUTRAS.ru.md",
        "language": "ru",
        "category": "primary_source",
        "title": "Йога-сутры Патанджали (Pātañjala-Yoga-Sūtrāṇi) — Грамматически точное русское издание",
    },
    {
        "doc_id": "mindmap_en",
        "path": "mindmap/NEOLUTION.md",
        "language": "en",
        "category": "mindmap",
        "title": "NEOlution Complete Visual Mindmap (English Markdown Export)",
    },
    {
        "doc_id": "mindmap_ru",
        "path": "mindmap/NEOLUTION.ru.md",
        "language": "ru",
        "category": "mindmap",
        "title": "Неолюция — Полная структурированная карта (русский Markdown-экспорт)",
    },
]

# Additional git-tracked metadata/config inputs read during build (not emitted in documents.jsonl).
EXTRA_TRACKED_INPUTS: list[str] = [
    "formal/lean-toolchain",
    "formal/lake-manifest.json",
    "CITATION.cff",
    "LICENSE",
]

FORBIDDEN_PATHS: set[str] = {
    "mindmap/speech.md",
    "SUPPORT.md",
    "SUPPORT.ru.md",
}

LEAN_MODULES: list[dict[str, str]] = [
    {
        "path": "formal/NEOlution/Node1_VolitionalRegress.lean",
        "module": "NEOlution.Node1_VolitionalRegress",
        "namespace": "NEOlution.Node1",
        "preprint_section": "§1.1",
    },
    {
        "path": "formal/NEOlution/Node2_QuantumContextuality.lean",
        "module": "NEOlution.Node2_QuantumContextuality",
        "namespace": "NEOlution.Node2",
        "preprint_section": "§2.1",
    },
    {
        "path": "formal/NEOlution/Node4_MetaLogicalLimits.lean",
        "module": "NEOlution.Node4_MetaLogicalLimits",
        "namespace": "NEOlution.Node4",
        "preprint_section": "§4.1",
    },
]

MINDMAP_FILES: list[tuple[str, str]] = [
    ("en", "mindmap/NEOLUTION.md"),
    ("ru", "mindmap/NEOLUTION.ru.md"),
]

PREPRINT_SECTION_META: list[tuple[str, str | None, str | None]] = [
    ("preprint.abstract", None, None),
    ("preprint.1", "Node1", None),
    ("preprint.1.1", "Node1", "NEOlution.Node1_VolitionalRegress"),
    ("preprint.1.2", "Node1", None),
    ("preprint.2", "Node2", None),
    ("preprint.2.1", "Node2", "NEOlution.Node2_QuantumContextuality"),
    ("preprint.2.2", "Node2", None),
    ("preprint.3", "Node3", None),
    ("preprint.3.1", "Node3", None),
    ("preprint.3.2", "Node3", None),
    ("preprint.3.3", "Node3", None),
    ("preprint.4", "Node4", "NEOlution.Node4_MetaLogicalLimits"),
    ("preprint.5", "Node5", None),
    ("preprint.5.1", "Node5", None),
    ("preprint.5.2", "Node5", None),
    ("preprint.5.2.stroke_1", "Node5", None),
    ("preprint.5.2.stroke_2", "Node5", None),
    ("preprint.5.3", "Node5", None),
    ("preprint.5.3.route_a", "Node5", None),
    ("preprint.5.3.route_b", "Node5", None),
    ("preprint.5.4", "Node5", None),
    ("preprint.6", None, None),
]

MANIFESTO_SECTION_IDS: list[str] = [
    "manifesto.I",
    "manifesto.II",
    "manifesto.III",
    "manifesto.IV",
    "manifesto.V",
    "manifesto.VI",
]

FORMAL_SECTION_IDS: list[str] = [
    "formal.epistemic_boundary",
    "formal.modules_theorems",
    "formal.local_verification",
]


def get_tracked_files(source_dir: Path) -> set[str]:
    result = subprocess.run(
        ["git", "-C", str(source_dir), "ls-files"],
        check=True,
        capture_output=True,
        text=True,
    )
    return {line.strip() for line in result.stdout.splitlines() if line.strip()}


def verify_allowlist(source_dir: Path) -> set[str]:
    tracked = get_tracked_files(source_dir)
    all_inputs = [spec["path"] for spec in DOCUMENT_SPECS] + EXTRA_TRACKED_INPUTS
    for rel in all_inputs:
        if rel in FORBIDDEN_PATHS or "speech.md" in rel.lower() or "support" in rel.lower():
            raise RuntimeError(f"Forbidden path requested in allowlist: {rel}")
        if rel not in tracked:
            raise RuntimeError(f"Refusing untracked file outside git ls-files: {rel}")
        if not (source_dir / rel).is_file():
            raise RuntimeError(f"Missing source file: {source_dir / rel}")
    return tracked


def parse_citation_metadata(source_dir: Path) -> dict[str, Any]:
    cff_path = source_dir / "CITATION.cff"
    data = yaml.safe_load(cff_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise RuntimeError("CITATION.cff did not parse to a YAML mapping")

    required = ["version", "doi", "date-released", "license", "title", "authors", "repository-code", "url"]
    missing = [k for k in required if not data.get(k)]
    if missing:
        raise RuntimeError(f"CITATION.cff missing required fields: {missing}")

    raw_date = data["date-released"]
    if isinstance(raw_date, (dt.date, dt.datetime)):
        date_released = raw_date.isoformat()[:10]
    else:
        date_released = str(raw_date).strip()

    authors_formatted: list[str] = []
    bibtex_authors: list[str] = []
    for author in data["authors"]:
        given = str(author.get("given-names", "")).strip()
        family = str(author.get("family-names", "")).strip()
        if given and family:
            authors_formatted.append(f"{given} {family}")
            bibtex_authors.append(f"{family}, {given}")
        elif family:
            authors_formatted.append(family)
            bibtex_authors.append(family)

    return {
        "version": str(data["version"]).strip(),
        "doi": str(data["doi"]).strip(),
        "date_released": date_released,
        "year": date_released[:4],
        "license": str(data["license"]).strip(),
        "title": str(data["title"]).strip(),
        "authors_display": ", ".join(authors_formatted),
        "authors_bibtex": " and ".join(bibtex_authors),
        "repository_code": str(data["repository-code"]).strip().rstrip("/"),
        "url": str(data["url"]).strip(),
    }


def parse_lean_version(source_dir: Path) -> str:
    raw = (source_dir / "formal/lean-toolchain").read_text(encoding="utf-8").strip()
    if ":" not in raw:
        raise RuntimeError(f"Unexpected lean-toolchain format: {raw!r}")
    return raw.split(":", 1)[1].strip()


def has_lean_external_packages(source_dir: Path) -> bool:
    manifest = json.loads((source_dir / "formal/lake-manifest.json").read_text(encoding="utf-8"))
    packages = manifest.get("packages")
    if not isinstance(packages, list):
        raise RuntimeError("Unexpected formal/lake-manifest.json format: missing 'packages' list")
    return len(packages) > 0


def strip_lean_comments(text: str) -> str:
    """Remove Lean block comments (`/- ... -/`, nested) and line comments (`-- ...`)."""
    out: list[str] = []
    i = 0
    n = len(text)
    depth = 0
    while i < n:
        if depth == 0 and text[i : i + 2] == "--":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if text[i : i + 2] == "/-":
            depth += 1
            i += 2
            continue
        if depth > 0 and text[i : i + 2] == "-/":
            depth -= 1
            i += 2
            continue
        if depth == 0:
            out.append(text[i])
        i += 1
    return "".join(out)


def size_category_for_count(total_rows: int) -> str:
    if total_rows < 1_000:
        return "n<1K"
    if total_rows < 10_000:
        return "1K<n<10K"
    if total_rows < 100_000:
        return "10K<n<100K"
    if total_rows < 1_000_000:
        return "100K<n<1M"
    return "1M<n<10M"


REL_LINK_RE = re.compile(r"\[([^\]]+)\]\(((?![a-zA-Z][a-zA-Z0-9+.-]*:|#|/)[^)\s]+)\)")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def rewrite_relative_links(markdown_text: str, repo_url: str, branch: str = "main") -> str:
    """Convert relative Markdown links (`./...`, `../...`, or bare `path/file.md`) to absolute GitHub URLs."""
    base = f"{repo_url.rstrip('/')}/blob/{branch}"

    def _replace(match: re.Match[str]) -> str:
        label = match.group(1)
        rel_target = match.group(2).strip()
        normalized = rel_target
        while normalized.startswith("./"):
            normalized = normalized[2:]
        while normalized.startswith("../"):
            normalized = normalized[3:]
        return f"[{label}]({base}/{normalized})"

    return REL_LINK_RE.sub(_replace, markdown_text)


def extract_abstract(file_path: Path, heading_pattern: str, repo_url: str) -> str:
    text = file_path.read_text(encoding="utf-8")
    m = re.search(rf"^##\s+{heading_pattern}\s*\n+(.*?)\n+---\s*$", text, re.M | re.S)
    if not m:
        raise RuntimeError(f"Could not extract Abstract matching {heading_pattern!r} from {file_path}")
    abstract = m.group(1).strip()
    if not abstract:
        raise RuntimeError(f"Empty Abstract extracted from {file_path}")
    return rewrite_relative_links(abstract, repo_url)


def build_documents(source_dir: Path, meta: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for spec in DOCUMENT_SPECS:
        file_path = source_dir / spec["path"]
        raw_bytes = file_path.read_bytes()
        text = raw_bytes.decode("utf-8")
        rows.append(
            {
                "doc_id": spec["doc_id"],
                "path": spec["path"],
                "language": spec["language"],
                "category": spec["category"],
                "title": spec["title"],
                "version": meta["version"],
                "doi": meta["doi"],
                "license": meta["license"],
                "line_count": len(text.splitlines()),
                "char_count": len(text),
                "sha256": hashlib.sha256(raw_bytes).hexdigest(),
                "text": text,
            }
        )
    return rows


def split_markdown_sections(
    text: str,
    *,
    min_level: int = 2,
    max_level: int = 4,
    skip_titles: set[str] | None = None,
) -> list[dict[str, Any]]:
    """Split Markdown deterministically at heading boundaries in [min_level, max_level], ignoring fenced code blocks."""
    skip_titles = skip_titles or set()
    heading_re = re.compile(rf"^(#{{{min_level},{max_level}}})\s+(.*)$")
    fence_re = re.compile(r"^\s*(`{3,}|~{3,})")
    sections: list[dict[str, Any]] = []
    current_level: int | None = None
    current_title: str | None = None
    current_lines: list[str] = []
    active_fence_char: str | None = None
    active_fence_len = 0

    def flush() -> None:
        if current_title is None or current_level is None:
            return
        if current_title in skip_titles:
            return
        body = "\n".join(current_lines).strip()
        body = re.sub(r"(?:\n+---\s*)+$", "", body).strip()
        sections.append(
            {
                "level": current_level,
                "title": current_title,
                "text": body,
            }
        )

    for line in text.splitlines():
        fm = fence_re.match(line)
        if fm:
            marker = fm.group(1)
            if active_fence_char is None:
                active_fence_char = marker[0]
                active_fence_len = len(marker)
            elif marker[0] == active_fence_char and len(marker) >= active_fence_len and line.strip() == marker:
                active_fence_char = None
                active_fence_len = 0
            if current_title is not None:
                current_lines.append(line)
            continue

        if active_fence_char is None:
            m = heading_re.match(line)
            if m:
                flush()
                current_level = len(m.group(1))
                current_title = m.group(2).strip()
                current_lines = []
                continue

        if current_title is not None:
            current_lines.append(line)

    flush()
    return sections


def strip_support_footer(text: str) -> str:
    """Remove trailing SUPPORT*.md workshop/donation footer from References section."""
    return re.sub(
        r"\n*---\n+\*(?:Live workshops|Живые практикумы)[^\n]*SUPPORT(?:\.ru)?\.md[^\n]*\*\s*$",
        "",
        text,
    ).strip()


def build_sections(source_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    preprint_en = split_markdown_sections(
        (source_dir / "README.md").read_text(encoding="utf-8"),
        min_level=2,
        max_level=4,
        skip_titles={"Table of Contents"},
    )
    preprint_ru = split_markdown_sections(
        (source_dir / "README.ru.md").read_text(encoding="utf-8"),
        min_level=2,
        max_level=4,
        skip_titles={"Содержание"},
    )
    if len(preprint_en) != len(PREPRINT_SECTION_META) or len(preprint_ru) != len(PREPRINT_SECTION_META):
        raise RuntimeError(
            f"Preprint section count mismatch: EN={len(preprint_en)}, RU={len(preprint_ru)}, expected={len(PREPRINT_SECTION_META)}"
        )

    for (sec_id, node, lean_mod), en_sec, ru_sec in zip(PREPRINT_SECTION_META, preprint_en, preprint_ru):
        if en_sec["level"] != ru_sec["level"]:
            raise RuntimeError(f"Heading level mismatch in {sec_id}: EN={en_sec['level']} vs RU={ru_sec['level']}")
        text_en = strip_support_footer(en_sec["text"]) if sec_id == "preprint.6" else en_sec["text"]
        text_ru = strip_support_footer(ru_sec["text"]) if sec_id == "preprint.6" else ru_sec["text"]
        if not text_en or not text_ru:
            raise RuntimeError(f"Empty section text in {sec_id}")
        rows.append(
            {
                "section_id": sec_id,
                "document": "preprint",
                "node": node,
                "heading_level": en_sec["level"],
                "title_en": en_sec["title"],
                "title_ru": ru_sec["title"],
                "text_en": text_en,
                "text_ru": text_ru,
                "char_count_en": len(text_en),
                "char_count_ru": len(text_ru),
                "lean_module": lean_mod,
            }
        )

    manifesto_en = split_markdown_sections(
        (source_dir / "GENESIS.md").read_text(encoding="utf-8"),
        min_level=2,
        max_level=2,
    )
    manifesto_ru = split_markdown_sections(
        (source_dir / "GENESIS.ru.md").read_text(encoding="utf-8"),
        min_level=2,
        max_level=2,
    )
    if len(manifesto_en) != len(MANIFESTO_SECTION_IDS) or len(manifesto_ru) != len(MANIFESTO_SECTION_IDS):
        raise RuntimeError(
            f"Manifesto section count mismatch: EN={len(manifesto_en)}, RU={len(manifesto_ru)}"
        )

    for sec_id, en_sec, ru_sec in zip(MANIFESTO_SECTION_IDS, manifesto_en, manifesto_ru):
        if not en_sec["text"] or not ru_sec["text"]:
            raise RuntimeError(f"Empty manifesto section text in {sec_id}")
        rows.append(
            {
                "section_id": sec_id,
                "document": "manifesto",
                "node": None,
                "heading_level": 2,
                "title_en": en_sec["title"],
                "title_ru": ru_sec["title"],
                "text_en": en_sec["text"],
                "text_ru": ru_sec["text"],
                "char_count_en": len(en_sec["text"]),
                "char_count_ru": len(ru_sec["text"]),
                "lean_module": None,
            }
        )

    formal_en = split_markdown_sections(
        (source_dir / "formal/README.md").read_text(encoding="utf-8"),
        min_level=2,
        max_level=2,
    )
    formal_ru = split_markdown_sections(
        (source_dir / "formal/README.ru.md").read_text(encoding="utf-8"),
        min_level=2,
        max_level=2,
    )
    if len(formal_en) != len(FORMAL_SECTION_IDS) or len(formal_ru) != len(FORMAL_SECTION_IDS):
        raise RuntimeError(
            f"Formal README section count mismatch: EN={len(formal_en)}, RU={len(formal_ru)}"
        )

    for sec_id, en_sec, ru_sec in zip(FORMAL_SECTION_IDS, formal_en, formal_ru):
        if not en_sec["text"] or not ru_sec["text"]:
            raise RuntimeError(f"Empty formal README section text in {sec_id}")
        rows.append(
            {
                "section_id": sec_id,
                "document": "formal_appendix",
                "node": None,
                "heading_level": 2,
                "title_en": en_sec["title"],
                "title_ru": ru_sec["title"],
                "text_en": en_sec["text"],
                "text_ru": ru_sec["text"],
                "char_count_en": len(en_sec["text"]),
                "char_count_ru": len(ru_sec["text"]),
                "lean_module": None,
            }
        )

    return rows


def clean_sutra_translation(raw: str) -> str | None:
    stripped = raw.strip()
    if stripped == "—":
        return None
    cleaned = re.sub(
        r"<sup>([^<]+)</sup>",
        lambda m: f"[{html.unescape(m.group(1))}]",
        stripped,
    )
    cleaned = html.unescape(cleaned)
    if "<" in cleaned or ">" in cleaned or "&#" in cleaned:
        raise RuntimeError(f"Residual HTML/entity in sutra translation: {cleaned!r}")
    return cleaned


def parse_sutra_file(file_path: Path) -> list[dict[str, Any]]:
    lines = file_path.read_text(encoding="utf-8").splitlines()
    chapter_re = re.compile(r"^##\s+(.+)$")
    sutra_re = re.compile(r"^\*\*(\d+)\.(\d+)\.\*\*\s+(.*)$")
    quote_re = re.compile(r"^>\s*`([^`]+)`(.*)$")

    current_chapter_title: str | None = None
    parsed: list[dict[str, Any]] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        cm = chapter_re.match(line)
        if cm:
            current_chapter_title = cm.group(1).strip()
            i += 1
            continue
        sm = sutra_re.match(line)
        if sm:
            if current_chapter_title is None:
                raise RuntimeError(f"Sutra before chapter header in {file_path} line {i + 1}")
            chapter = int(sm.group(1))
            sutra_num = int(sm.group(2))
            sutra_id = f"{chapter}.{sutra_num}"
            translation = clean_sutra_translation(sm.group(3))
            if i + 1 >= len(lines):
                raise RuntimeError(f"Missing Sanskrit quote line after sutra {sutra_id}")
            qm = quote_re.match(lines[i + 1])
            if not qm:
                raise RuntimeError(f"Malformed quote line for sutra {sutra_id}: {lines[i + 1]!r}")
            sanskrit_iast = qm.group(1).strip()
            tail = qm.group(2).strip()
            footnotes: list[str] = []
            if tail:
                parts = [p.strip() for p in tail.split("<br>") if p.strip()]
                for part in parts:
                    fn = html.unescape(part).strip()
                    fn = re.sub(r"^(\*+)\s+", lambda m: f"[{m.group(1)}] ", fn)
                    if "<" in fn or ">" in fn or "&#" in fn:
                        raise RuntimeError(f"Residual HTML/entity in footnote of {sutra_id}: {fn!r}")
                    footnotes.append(fn)
            parsed.append(
                {
                    "sutra_id": sutra_id,
                    "chapter": chapter,
                    "sutra_number": sutra_num,
                    "chapter_title": current_chapter_title,
                    "sanskrit_iast": sanskrit_iast,
                    "translation": translation,
                    "footnotes": footnotes,
                }
            )
            i += 2
            continue
        i += 1

    return parsed


def build_yoga_sutras(source_dir: Path) -> list[dict[str, Any]]:
    en_sutras = parse_sutra_file(source_dir / "patanjali/YOGA_SUTRAS.md")
    ru_sutras = parse_sutra_file(source_dir / "patanjali/YOGA_SUTRAS.ru.md")
    if len(en_sutras) != 195 or len(ru_sutras) != 195:
        raise RuntimeError(f"Expected 195 sutras, got EN={len(en_sutras)}, RU={len(ru_sutras)}")

    rows: list[dict[str, Any]] = []
    for en, ru in zip(en_sutras, ru_sutras):
        if en["sutra_id"] != ru["sutra_id"]:
            raise RuntimeError(f"Sutra ID mismatch: EN={en['sutra_id']} vs RU={ru['sutra_id']}")
        if en["sanskrit_iast"] != ru["sanskrit_iast"]:
            raise RuntimeError(
                f"Sanskrit mismatch in {en['sutra_id']}: {en['sanskrit_iast']!r} vs {ru['sanskrit_iast']!r}"
            )
        is_tr_en = en["translation"] is not None
        is_tr_ru = ru["translation"] is not None
        if is_tr_en != is_tr_ru:
            raise RuntimeError(f"Translation status mismatch in {en['sutra_id']}: EN={is_tr_en} vs RU={is_tr_ru}")
        rows.append(
            {
                "sutra_id": en["sutra_id"],
                "chapter": en["chapter"],
                "sutra_number": en["sutra_number"],
                "chapter_title_en": en["chapter_title"],
                "chapter_title_ru": ru["chapter_title"],
                "sanskrit_iast": en["sanskrit_iast"],
                "is_translated": is_tr_en,
                "translation_en": en["translation"],
                "translation_ru": ru["translation"],
                "footnotes_en": en["footnotes"],
                "footnotes_ru": ru["footnotes"],
            }
        )
    return rows


def extract_lean_theorems(
    source_dir: Path,
    mod_spec: dict[str, str],
    lean_version: str,
    depends_on_mathlib: bool,
) -> list[dict[str, Any]]:
    file_path = source_dir / mod_spec["path"]
    raw_text = file_path.read_text(encoding="utf-8")
    code_only = strip_lean_comments(raw_text)

    has_custom_axiom = bool(re.search(r"^\s*(?:private\s+|protected\s+)?axiom\b", code_only, re.M))
    if has_custom_axiom:
        raise RuntimeError(f"Custom `axiom` declaration detected in {mod_spec['path']}")
    if re.search(r"\bsorry\b", code_only):
        raise RuntimeError(f"`sorry` detected in code of {mod_spec['path']}")

    lines = raw_text.splitlines()
    n = len(lines)
    boundary_re = re.compile(
        r"^(?:/--|/-!|theorem |lemma |def |structure |abbrev |inductive |private |namespace |end )"
    )
    thm_re = re.compile(r"^theorem\s+([A-Za-z0-9_']+)")

    rows: list[dict[str, Any]] = []
    for idx, line in enumerate(lines):
        m = thm_re.match(line)
        if not m:
            continue
        name = m.group(1)

        doc_start: int | None = None
        doc_end: int | None = None
        j = idx - 1
        while j >= 0 and lines[j].strip() == "":
            j -= 1
        if j >= 0 and lines[j].rstrip().endswith("-/"):
            doc_end = j
            k = j
            while k >= 0:
                if lines[k].startswith("/--"):
                    doc_start = k
                    break
                k -= 1
            if doc_start is None:
                doc_end = None

        docstring = ""
        if doc_start is not None and doc_end is not None:
            raw_doc = "\n".join(lines[doc_start : doc_end + 1])
            raw_doc = re.sub(r"^/--\s*", "", raw_doc)
            raw_doc = re.sub(r"\s*-/$", "", raw_doc)
            docstring = raw_doc.strip()

        end_idx = idx + 1
        while end_idx < n and not boundary_re.match(lines[end_idx]):
            end_idx += 1
        decl_end = end_idx - 1
        while decl_end > idx and lines[decl_end].strip() == "":
            decl_end -= 1

        decl_lines = lines[idx : decl_end + 1]
        decl_text = "\n".join(decl_lines)

        split_line_idx: int | None = None
        is_tactic_by = False
        for rel_i, dl in enumerate(decl_lines):
            stripped = dl.strip()
            if stripped.startswith("let "):
                continue
            if re.search(r":=\s*by\s*$", dl):
                split_line_idx = rel_i
                is_tactic_by = True
                break
            if re.search(r":=\s*$", dl):
                split_line_idx = rel_i
                is_tactic_by = False
                break

        if split_line_idx is None:
            raise RuntimeError(f"Could not locate statement/proof separator `:=` in {mod_spec['path']}:{idx + 1} ({name})")

        stmt_lines = list(decl_lines[: split_line_idx + 1])
        if is_tactic_by:
            stmt_lines[-1] = re.sub(r"\s*:=\s*by\s*$", "", stmt_lines[-1])
            proof_lines = ["by"] + decl_lines[split_line_idx + 1 :]
        else:
            stmt_lines[-1] = re.sub(r"\s*:=\s*$", "", stmt_lines[-1])
            proof_lines = decl_lines[split_line_idx + 1 :]

        statement = "\n".join(stmt_lines).strip()
        proof = "\n".join(proof_lines).strip()
        if not statement or not proof:
            raise RuntimeError(f"Empty statement or proof in {name}")

        block_start = doc_start if doc_start is not None else idx
        full_declaration = "\n".join(lines[block_start : decl_end + 1]).strip()
        sorry_free = not bool(re.search(r"\bsorry\b", strip_lean_comments(decl_text)))
        if not sorry_free:
            raise RuntimeError(f"Found `sorry` in theorem {name}!")

        rows.append(
            {
                "theorem_id": f"{mod_spec['namespace']}.{name}",
                "name": name,
                "module": mod_spec["module"],
                "file_path": mod_spec["path"],
                "preprint_section": mod_spec["preprint_section"],
                "lean_version": lean_version,
                "line_start": idx + 1,
                "line_end": decl_end + 1,
                "docstring": docstring,
                "statement": statement,
                "proof": proof,
                "full_declaration": full_declaration,
                "depends_on_mathlib": depends_on_mathlib,
                "sorry_free": sorry_free,
                "custom_axioms": has_custom_axiom,
            }
        )

    return rows


def build_lean4_proofs(source_dir: Path, lean_version: str) -> list[dict[str, Any]]:
    depends_on_mathlib = has_lean_external_packages(source_dir)
    if depends_on_mathlib:
        raise RuntimeError("Expected formal/lake-manifest.json to have empty `packages` list (zero external dependencies)")
    rows: list[dict[str, Any]] = []
    for mod_spec in LEAN_MODULES:
        rows.extend(extract_lean_theorems(source_dir, mod_spec, lean_version, depends_on_mathlib))
    return rows


def unescape_mindmap_text(text: str) -> str:
    """Clean markmap backslash escapes (`\\.` and `\\*`) into readable text."""
    return text.replace(r"\.", ".").replace(r"\*", "*").strip()


def parse_mindmap_language_file(source_dir: Path, language: str, rel_path: str) -> list[dict[str, Any]]:
    lines = (source_dir / rel_path).read_text(encoding="utf-8").splitlines()
    i = 0
    if lines and lines[0].strip() == "---":
        i = 1
        while i < len(lines) and lines[i].strip() != "---":
            i += 1
        if i >= len(lines):
            raise RuntimeError(f"Unterminated YAML frontmatter in {rel_path}")
        i += 1

    branch_re = re.compile(r"^##\s+(\d+)\.\s+(.+)$")
    bullet_re = re.compile(r"^( *)- (.*)$")

    rows: list[dict[str, Any]] = []
    current_branch_idx: int | None = None
    current_branch_title: str | None = None
    branch_seq = 0
    order_index = 0
    # Stack holds tuples of (depth, node_id, text) for active ancestors under current branch.
    stack: list[tuple[int, str, str]] = []
    seen_branches: set[int] = set()

    for line_idx in range(i, len(lines)):
        line = lines[line_idx]
        line_number = line_idx + 1
        if not line.strip():
            continue
        if line.startswith("# "):
            # Optional root heading if present in future exports
            continue
        bm = branch_re.match(line)
        if bm:
            current_branch_idx = int(bm.group(1))
            current_branch_title = unescape_mindmap_text(f"{current_branch_idx}. {bm.group(2).strip()}")
            seen_branches.add(current_branch_idx)
            branch_seq = 0
            stack = []
            continue
        m = bullet_re.match(line)
        if not m:
            raise RuntimeError(f"Unexpected non-bullet line in {rel_path}:{line_number}: {line!r}")
        if current_branch_idx is None or current_branch_title is None:
            raise RuntimeError(f"Bullet before `##` branch header in {rel_path}:{line_number}")

        indent = len(m.group(1))
        if indent % 2 != 0:
            raise RuntimeError(f"Odd indentation ({indent} spaces) in {rel_path}:{line_number}")
        depth = indent // 2 + 1  # 1-based depth under branch

        prev_depth = stack[-1][0] if stack else 0
        if depth > prev_depth + 1:
            raise RuntimeError(
                f"Invalid depth jump ({prev_depth} -> {depth}) in {rel_path}:{line_number}: {line!r}"
            )

        while stack and stack[-1][0] >= depth:
            stack.pop()

        text = unescape_mindmap_text(m.group(2))
        if not text:
            raise RuntimeError(f"Empty mindmap bullet in {rel_path}:{line_number}")

        branch_seq += 1
        order_index += 1
        node_id = f"{language}:{current_branch_idx}:{branch_seq:04d}"
        parent_node_id = stack[-1][1] if stack else None
        if depth == 1 and parent_node_id is not None:
            raise RuntimeError(f"Root node unexpectedly has parent in {rel_path}:{line_number}")
        if depth > 1 and parent_node_id is None:
            raise RuntimeError(f"Non-root node missing parent in {rel_path}:{line_number}")

        path = [current_branch_title] + [item[2] for item in stack] + [text]
        stack.append((depth, node_id, text))

        rows.append(
            {
                "node_id": node_id,
                "language": language,
                "source_path": rel_path,
                "branch_index": current_branch_idx,
                "branch_title": current_branch_title,
                "depth": depth,
                "order_index": order_index,
                "line_number": line_number,
                "parent_node_id": parent_node_id,
                "path": path,
                "text": text,
            }
        )

    if not ({1, 2, 3}.issubset(seen_branches)):
        raise RuntimeError(f"Expected branches 1..3 in {rel_path}, found {sorted(seen_branches)}")

    return rows


def build_mindmap_nodes(source_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for language, rel_path in MINDMAP_FILES:
        rows.extend(parse_mindmap_language_file(source_dir, language, rel_path))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def render_dataset_card(
    *,
    repo_id: str,
    meta: dict[str, Any],
    lean_version: str,
    abstract_en: str,
    abstract_ru: str,
    counts: dict[str, int],
    sections_by_doc: dict[str, int],
    sutra_chapter_stats: dict[int, tuple[int, int]],
    proofs_by_module: dict[str, int],
    mindmap_by_lang: dict[str, int],
) -> str:
    total_rows = sum(counts.values())
    size_cat = size_category_for_count(total_rows)
    translated_sutras = sum(tr for tr, _ in sutra_chapter_stats.values())
    untranslated_sutras = counts["yoga_sutras"] - translated_sutras
    chapter_breakdown = ", ".join(
        f"Ch. {ch}: {tr}/{tot}" for ch, (tr, tot) in sorted(sutra_chapter_stats.items())
    )
    node1_cnt = proofs_by_module.get("NEOlution.Node1_VolitionalRegress", 0)
    node2_cnt = proofs_by_module.get("NEOlution.Node2_QuantumContextuality", 0)
    node4_cnt = proofs_by_module.get("NEOlution.Node4_MetaLogicalLimits", 0)
    sec_preprint = sections_by_doc.get("preprint", 0)
    sec_manifesto = sections_by_doc.get("manifesto", 0)
    sec_formal = sections_by_doc.get("formal_appendix", 0)
    mm_en = mindmap_by_lang.get("en", 0)
    mm_ru = mindmap_by_lang.get("ru", 0)
    repo_url = meta["repository_code"]

    return f"""---
pretty_name: "NEOlution & Invisible College 2.0: Bilingual Ontology, Lean 4 Proofs, Patanjali Yoga Sutras & Mindmap"
language:
  - en
  - ru
  - sa
license: {meta["license"].lower()}
size_categories:
  - {size_cat}
task_categories:
  - translation
  - text-retrieval
tags:
  - ontology
  - philosophy-of-mind
  - consciousness
  - lean4
  - formal-verification
  - theorem-proving
  - quantum-contextuality
  - bell-inequality
  - yoga-sutras
  - patanjali
  - sanskrit
  - mindmap
  - knowledge-graph
  - bilingual
  - parallel-corpus
  - post-cartesian
configs:
  - config_name: documents
    default: true
    data_files:
      - split: train
        path: data/documents.jsonl
  - config_name: sections
    data_files:
      - split: train
        path: data/sections.jsonl
  - config_name: yoga_sutras
    data_files:
      - split: train
        path: data/yoga_sutras.jsonl
  - config_name: lean4_proofs
    data_files:
      - split: train
        path: data/lean4_proofs.jsonl
  - config_name: mindmap_nodes
    data_files:
      - split: train
        path: data/mindmap_nodes.jsonl
---

# NEOlution & Invisible College 2.0 Dataset (`v{meta["version"]}`)

**{meta["title"]}** — a structured, bilingual (English / Russian + Sanskrit IAST) research corpus combining the post-Cartesian ontological preprint *NEOlution*, the *Invisible College 2.0* manifesto and Git-signed contextual ledger, a standalone **Lean 4** (`{lean_version}`) formal verification appendix (zero Mathlib, zero `sorry`, zero custom axioms), a grammar-grounded Paninian edition of Patanjali's {counts["yoga_sutras"]} *Yoga Sutras*, and the complete hierarchical bilingual mindmap.

- **Author:** {meta["authors_display"]}
- **Source Version:** `v{meta["version"]}` ({meta["date_released"]})
- **DOI (Zenodo / CERN):** [https://doi.org/{meta["doi"]}](https://doi.org/{meta["doi"]})
- **Source Repository:** [{repo_url}]({repo_url})
- **Web Edition:** [{meta["url"]}]({meta["url"]})
- **License:** [{meta["license"]}](https://creativecommons.org/licenses/by/4.0/)

---

## Abstract (English)

{abstract_en}

## Аннотация (Русский)

{abstract_ru}

---

## What's Inside

1. **Five-Node Post-Cartesian Ontology (`README.md` / `README.ru.md`):** Volitional regress & half-finished materialist determinism (Node 1), Bell–CHSH & Kochen–Specker / Peres–Mermin quantum contextuality and holographic determinism (Node 2), brain-as-filter neurobiology & dopaminergic addiction loops (Node 3), Lawvere–Tarski self-reference limits, syntax–semantics divide & hard problem of consciousness (Node 4), and involution→neolution cosmology with Patanjali's two psychophysiological routes to disidentification (Node 5).
2. **Standalone Lean 4 Formal Appendix (`{lean_version}`, {counts["lean4_proofs"]} verified theorems):** Zero external dependencies (no Mathlib), zero `sorry`, zero custom axioms — verifying strictly the cited deductive no-go premises: well-founded volitional regress (`Node1`, {node1_cnt} theorems), the 3×3 Peres–Mermin magic square, Bell–CHSH classical bounds / exact `2√2` quantum violation, and Bell-state non-separability (`Node2`, {node2_cnt} theorems), plus definable-class Lawvere fixed-point and Tarski-style self-truth undefinability (`Node4`, {node4_cnt} theorems). Empirical neurobiology (§3), contemplative practice (§5), and philosophical bridges are intentionally left outside formal syntax.
3. **Invisible College 2.0 & Contextual Karma (`GENESIS.md` / `GENESIS.ru.md` / `KARMA.md`):** Open manifesto, *Disciple* living-education architecture & Panini/Patanjali AI syntactic filter, 12+1 autonomous cell mitosis governance, and the Git-signed relational contribution ledger.
4. **Patanjali's *Yoga Sutras* ({counts["yoga_sutras"]} sutras, Sanskrit IAST + EN/RU):** Grammar-grounded Paninian edition stripped of later *Vyasa-bhashya* accretions, with cleaned explanatory footnotes. All {counts["yoga_sutras"]} sutras include verified Sanskrit IAST; at `v{meta["version"]}`, **{translated_sutras} sutras** ({chapter_breakdown}) include full EN/RU translations (`is_translated: true`) and **{untranslated_sutras} sutras** are Sanskrit-only works-in-progress (`is_translated: false`, `translation_en: null`, `translation_ru: null`).
5. **Bilingual Structured Mindmap Tree (`mindmap_nodes`, {counts["mindmap_nodes"]:,} nodes: {mm_en:,} EN + {mm_ru:,} RU):** Full hierarchical ontology atlas across all three macro-branches (*Diagnosis*, *Mechanics of Liberation*, *Invisible College 2.0*) with explicit parent pointers (`parent_node_id`) and full ancestor `path` chains.

---

## Dataset Structure & Configurations ({total_rows:,} rows total)

All configurations are stored as UTF-8 JSON Lines (`data/*.jsonl`) validated against explicit PyArrow schemas for reliable browsing in the Hugging Face Dataset Viewer:

| Config | File | Rows | Description |
| :--- | :--- | ---: | :--- |
| **`documents`** *(default)* | `data/documents.jsonl` | {counts["documents"]:,} | Full canonical source files (EN/RU preprint, manifesto, formal appendix README, Yoga Sutras, mindmaps, 4 Lean 4 source files, `KARMA.md`, `llms.txt`) with SHA-256 checksums. |
| **`sections`** | `data/sections.jsonl` | {counts["sections"]:,} | Parallel EN/RU aligned sections across the preprint ({sec_preprint} sections: Abstract, Nodes 1–5, References), manifesto ({sec_manifesto} sections: I–VI), and formal appendix overview ({sec_formal} sections). |
| **`yoga_sutras`** | `data/yoga_sutras.jsonl` | {counts["yoga_sutras"]:,} | Complete {counts["yoga_sutras"]}-sutra canon with 100% aligned Sanskrit IAST, Paninian EN/RU translations ({translated_sutras} completed, {untranslated_sutras} Sanskrit-only WIP), and cleaned footnotes. |
| **`lean4_proofs`** | `data/lean4_proofs.jsonl` | {counts["lean4_proofs"]:,} | All {counts["lean4_proofs"]} machine-checked Lean 4 (`{lean_version}`) theorems with docstrings, type statements, proofs, line spans, and preprint section references. |
| **`mindmap_nodes`** | `data/mindmap_nodes.jsonl` | {counts["mindmap_nodes"]:,} | Per-language hierarchical mindmap nodes ({mm_en:,} EN + {mm_ru:,} RU) with branch metadata, depth, `parent_node_id`, and full ancestor `path`. |

> **Excluded files:** Contact/patronage pages (`SUPPORT.md`, `SUPPORT.ru.md`), private drafts, and binary `.xmind` archives are intentionally excluded to keep the corpus strictly research-focused.

---

## Usage (`datasets`)

```python
from datasets import load_dataset

# Default configuration: full canonical documents
docs = load_dataset("{repo_id}", split="train")

# Parallel EN/RU sections (preprint + manifesto + formal appendix)
sections = load_dataset("{repo_id}", "sections", split="train")

# Patanjali's Yoga Sutras (filter for completed EN/RU translations)
sutras = load_dataset("{repo_id}", "yoga_sutras", split="train")
translated = sutras.filter(lambda row: row["is_translated"])

# Machine-checked Lean 4 theorems (zero Mathlib, zero sorry)
proofs = load_dataset("{repo_id}", "lean4_proofs", split="train")

# Hierarchical bilingual mindmap nodes (filter by language="en" or "ru")
mindmap = load_dataset("{repo_id}", "mindmap_nodes", split="train")
```

---

## Schema Summary

- **`documents`**: `doc_id`, `path`, `language`, `category`, `title`, `version`, `doi`, `license`, `line_count`, `char_count`, `sha256`, `text`
- **`sections`**: `section_id`, `document`, `node`, `heading_level`, `title_en`, `title_ru`, `text_en`, `text_ru`, `char_count_en`, `char_count_ru`, `lean_module`
- **`yoga_sutras`**: `sutra_id`, `chapter`, `sutra_number`, `chapter_title_en`, `chapter_title_ru`, `sanskrit_iast`, `is_translated`, `translation_en`, `translation_ru`, `footnotes_en`, `footnotes_ru`
- **`lean4_proofs`**: `theorem_id`, `name`, `module`, `file_path`, `preprint_section`, `lean_version`, `line_start`, `line_end`, `docstring`, `statement`, `proof`, `full_declaration`, `depends_on_mathlib`, `sorry_free`, `custom_axioms`
- **`mindmap_nodes`**: `node_id`, `language`, `source_path`, `branch_index`, `branch_title`, `depth`, `order_index`, `line_number`, `parent_node_id`, `path`, `text`

---

## Citation

```bibtex
@misc{{shevchenko_bogdanov_{meta["year"]}_neolution,
  author       = {{{meta["authors_bibtex"]}}},
  title        = {{{meta["title"]}}},
  year         = {{{meta["year"]}}},
  version      = {{{meta["version"]}}},
  publisher    = {{Zenodo}},
  doi          = {{{meta["doi"]}}},
  url          = {{https://doi.org/{meta["doi"]}}}
}}
```
"""


def get_explicit_arrow_schemas() -> dict[str, Any]:
    import pyarrow as pa  # type: ignore

    return {
        "documents": pa.schema(
            [
                pa.field("doc_id", pa.string(), nullable=False),
                pa.field("path", pa.string(), nullable=False),
                pa.field("language", pa.string(), nullable=False),
                pa.field("category", pa.string(), nullable=False),
                pa.field("title", pa.string(), nullable=False),
                pa.field("version", pa.string(), nullable=False),
                pa.field("doi", pa.string(), nullable=False),
                pa.field("license", pa.string(), nullable=False),
                pa.field("line_count", pa.int64(), nullable=False),
                pa.field("char_count", pa.int64(), nullable=False),
                pa.field("sha256", pa.string(), nullable=False),
                pa.field("text", pa.string(), nullable=False),
            ]
        ),
        "sections": pa.schema(
            [
                pa.field("section_id", pa.string(), nullable=False),
                pa.field("document", pa.string(), nullable=False),
                pa.field("node", pa.string(), nullable=True),
                pa.field("heading_level", pa.int64(), nullable=False),
                pa.field("title_en", pa.string(), nullable=False),
                pa.field("title_ru", pa.string(), nullable=False),
                pa.field("text_en", pa.string(), nullable=False),
                pa.field("text_ru", pa.string(), nullable=False),
                pa.field("char_count_en", pa.int64(), nullable=False),
                pa.field("char_count_ru", pa.int64(), nullable=False),
                pa.field("lean_module", pa.string(), nullable=True),
            ]
        ),
        "yoga_sutras": pa.schema(
            [
                pa.field("sutra_id", pa.string(), nullable=False),
                pa.field("chapter", pa.int64(), nullable=False),
                pa.field("sutra_number", pa.int64(), nullable=False),
                pa.field("chapter_title_en", pa.string(), nullable=False),
                pa.field("chapter_title_ru", pa.string(), nullable=False),
                pa.field("sanskrit_iast", pa.string(), nullable=False),
                pa.field("is_translated", pa.bool_(), nullable=False),
                pa.field("translation_en", pa.string(), nullable=True),
                pa.field("translation_ru", pa.string(), nullable=True),
                pa.field("footnotes_en", pa.list_(pa.string()), nullable=False),
                pa.field("footnotes_ru", pa.list_(pa.string()), nullable=False),
            ]
        ),
        "lean4_proofs": pa.schema(
            [
                pa.field("theorem_id", pa.string(), nullable=False),
                pa.field("name", pa.string(), nullable=False),
                pa.field("module", pa.string(), nullable=False),
                pa.field("file_path", pa.string(), nullable=False),
                pa.field("preprint_section", pa.string(), nullable=False),
                pa.field("lean_version", pa.string(), nullable=False),
                pa.field("line_start", pa.int64(), nullable=False),
                pa.field("line_end", pa.int64(), nullable=False),
                pa.field("docstring", pa.string(), nullable=False),
                pa.field("statement", pa.string(), nullable=False),
                pa.field("proof", pa.string(), nullable=False),
                pa.field("full_declaration", pa.string(), nullable=False),
                pa.field("depends_on_mathlib", pa.bool_(), nullable=False),
                pa.field("sorry_free", pa.bool_(), nullable=False),
                pa.field("custom_axioms", pa.bool_(), nullable=False),
            ]
        ),
        "mindmap_nodes": pa.schema(
            [
                pa.field("node_id", pa.string(), nullable=False),
                pa.field("language", pa.string(), nullable=False),
                pa.field("source_path", pa.string(), nullable=False),
                pa.field("branch_index", pa.int64(), nullable=False),
                pa.field("branch_title", pa.string(), nullable=False),
                pa.field("depth", pa.int64(), nullable=False),
                pa.field("order_index", pa.int64(), nullable=False),
                pa.field("line_number", pa.int64(), nullable=False),
                pa.field("parent_node_id", pa.string(), nullable=True),
                pa.field("path", pa.list_(pa.string()), nullable=False),
                pa.field("text", pa.string(), nullable=False),
            ]
        ),
    }


def validate_bundle(source_dir: Path, output_dir: Path, meta: dict[str, Any]) -> dict[str, Any]:
    """Validate all 5 JSONLs against explicit PyArrow schemas, YAML card, invariants & privacy."""
    import pyarrow.json as pa_json  # type: ignore

    schemas = get_explicit_arrow_schemas()

    readme_path = output_dir / "README.md"
    readme_text = readme_path.read_text(encoding="utf-8")
    fm_match = re.match(r"^---\n(.*?)\n---\n", readme_text, re.S)
    _require(fm_match is not None, "Missing YAML frontmatter in generated README.md")
    card_meta = yaml.safe_load(fm_match.group(1))
    _require(
        card_meta["license"] == meta["license"].lower(),
        f"License mismatch in README.md frontmatter: {card_meta.get('license')!r}",
    )
    _require(
        card_meta["language"] == ["en", "ru", "sa"],
        f"Unexpected language list in README.md frontmatter: {card_meta.get('language')!r}",
    )

    # Zero relative markdown links (including bare relative paths) anywhere in generated HF README.md
    rel_links = [m.group(0) for m in REL_LINK_RE.finditer(readme_text)]
    _require(not rel_links, f"Relative Markdown links found in generated HF README.md: {rel_links}")

    configured_names = [cfg["config_name"] for cfg in card_meta["configs"]]
    _require(set(configured_names) == set(schemas.keys()), f"Config mismatch: {configured_names}")
    defaults = [cfg["config_name"] for cfg in card_meta["configs"] if cfg.get("default")]
    _require(defaults == ["documents"], f"Expected default config ['documents'], got {defaults}")

    stats: dict[str, Any] = {"configs": {}}
    total_rows = 0
    for cfg in card_meta["configs"]:
        cname = cfg["config_name"]
        for df in cfg["data_files"]:
            rel_path = df["path"]
            full_path = output_dir / rel_path
            _require(full_path.is_file(), f"Configured data file missing: {full_path}")
            rows = [json.loads(line) for line in full_path.read_text(encoding="utf-8").splitlines()]
            parse_opts = pa_json.ParseOptions(
                explicit_schema=schemas[cname],
                unexpected_field_behavior="error",
            )
            table = pa_json.read_json(str(full_path), parse_options=parse_opts)
            _require(
                table.num_rows == len(rows),
                f"PyArrow row count mismatch for {cname}: {table.num_rows} != {len(rows)}",
            )
            for field in schemas[cname]:
                if not field.nullable:
                    _require(
                        table.column(field.name).null_count == 0,
                        f"Unexpected null in non-nullable field {cname}.{field.name}",
                    )
            total_rows += len(rows)
            stats["configs"][cname] = {
                "rows": len(rows),
                "columns": table.column_names,
            }

    expected_size_cat = size_category_for_count(total_rows)
    _require(
        card_meta["size_categories"] == [expected_size_cat],
        f"Expected size_categories [{expected_size_cat}], got {card_meta['size_categories']}",
    )

    # Config 1: documents (16 canonical files, exact SHA-256 match)
    docs = [json.loads(l) for l in (output_dir / "data/documents.jsonl").read_text(encoding="utf-8").splitlines()]
    _require(len(docs) == 16, f"Expected 16 docs, got {len(docs)}")
    for d in docs:
        disk_sha = hashlib.sha256((source_dir / d["path"]).read_bytes()).hexdigest()
        _require(d["sha256"] == disk_sha, f"SHA-256 mismatch for {d['path']}")
        _require(d["path"] not in FORBIDDEN_PATHS, f"Forbidden document path included: {d['path']}")
        _require(
            "support" not in d["path"].lower() and "speech.md" not in d["path"].lower(),
            f"Excluded path leaked into documents.jsonl: {d['path']}",
        )

    # Config 2: sections (31 parallel EN/RU sections)
    secs = [json.loads(l) for l in (output_dir / "data/sections.jsonl").read_text(encoding="utf-8").splitlines()]
    _require(len(secs) == 31, f"Expected 31 sections, got {len(secs)}")
    for s in secs:
        _require(
            bool(s["title_en"] and s["title_ru"] and s["text_en"] and s["text_ru"]),
            f"Empty field in section {s.get('section_id')}",
        )
        for text_field in (s["text_en"], s["text_ru"]):
            _require(
                "SUPPORT.md" not in text_field and "SUPPORT.ru.md" not in text_field,
                f"SUPPORT link leaked into section {s['section_id']}",
            )

    # Config 3: yoga_sutras (195 sutras, zero residual HTML/entities)
    sutras = [json.loads(l) for l in (output_dir / "data/yoga_sutras.jsonl").read_text(encoding="utf-8").splitlines()]
    _require(len(sutras) == 195, f"Expected 195 sutras, got {len(sutras)}")
    tr_count = sum(1 for r in sutras if r["is_translated"])
    for r in sutras:
        _require(bool(r["sanskrit_iast"]), f"Missing Sanskrit IAST in sutra {r['sutra_id']}")
        if r["is_translated"]:
            _require(
                bool(r["translation_en"] and r["translation_ru"]),
                f"Missing translation for translated sutra {r['sutra_id']}",
            )
        else:
            _require(
                r["translation_en"] is None and r["translation_ru"] is None,
                f"Unexpected non-null translation for untranslated sutra {r['sutra_id']}",
            )
        for field_val in (r["translation_en"], r["translation_ru"], *r["footnotes_en"], *r["footnotes_ru"]):
            if field_val is not None:
                _require(
                    "&#42;" not in field_val and "<sup>" not in field_val and "<br>" not in field_val,
                    f"Residual HTML/entity in sutra {r['sutra_id']}: {field_val!r}",
                )

    # Config 4: lean4_proofs (20 theorems, zero sorry, zero Mathlib, zero custom axioms)
    proofs = [json.loads(l) for l in (output_dir / "data/lean4_proofs.jsonl").read_text(encoding="utf-8").splitlines()]
    _require(len(proofs) == 20, f"Expected 20 proofs, got {len(proofs)}")
    by_mod: dict[str, int] = {}
    for p in proofs:
        by_mod[p["module"]] = by_mod.get(p["module"], 0) + 1
        _require(
            p["sorry_free"] is True and p["depends_on_mathlib"] is False and p["custom_axioms"] is False,
            f"Formal integrity flag failed for {p['theorem_id']}",
        )
        _require(
            bool(p["statement"] and p["proof"] and p["docstring"]),
            f"Missing statement/proof/docstring in {p['theorem_id']}",
        )
    _require(
        by_mod
        == {
            "NEOlution.Node1_VolitionalRegress": 2,
            "NEOlution.Node2_QuantumContextuality": 14,
            "NEOlution.Node4_MetaLogicalLimits": 4,
        },
        f"Unexpected theorem counts by module: {by_mod}",
    )

    # Config 5: mindmap_nodes (per-language structural tree validation)
    mm_rows = [json.loads(l) for l in (output_dir / "data/mindmap_nodes.jsonl").read_text(encoding="utf-8").splitlines()]
    seen_ids: dict[str, dict[str, Any]] = {}
    branches_by_lang: dict[str, set[int]] = {}
    counts_by_lang: dict[str, int] = {}
    for row in mm_rows:
        nid = row["node_id"]
        _require(nid not in seen_ids, f"Duplicate mindmap node_id: {nid}")
        lang = row["language"]
        bidx = row["branch_index"]
        branches_by_lang.setdefault(lang, set()).add(bidx)
        counts_by_lang[lang] = counts_by_lang.get(lang, 0) + 1
        _require(bool(row["text"] and row["branch_title"]), f"Empty text/branch in mindmap node {nid}")
        _require(row["depth"] >= 1, f"Invalid depth in mindmap node {nid}: {row['depth']}")
        _require(
            len(row["path"]) == row["depth"] + 1,
            f"Path length mismatch in mindmap node {nid}: {len(row['path'])} != {row['depth'] + 1}",
        )
        _require(
            row["path"][0] == row["branch_title"] and row["path"][-1] == row["text"],
            f"Path endpoints mismatch in mindmap node {nid}",
        )
        _require(
            "SUPPORT.md" not in row["text"] and "SUPPORT.ru.md" not in row["text"],
            f"SUPPORT reference found in mindmap node {nid}",
        )
        if row["depth"] == 1:
            _require(row["parent_node_id"] is None, f"Depth-1 mindmap node {nid} must have null parent_node_id")
        else:
            pid = row["parent_node_id"]
            _require(pid in seen_ids, f"Parent {pid} not previously emitted before {nid}")
            parent = seen_ids[pid]
            _require(
                parent["language"] == lang and parent["branch_index"] == bidx,
                f"Parent {pid} language/branch mismatch for {nid}",
            )
            _require(
                parent["depth"] == row["depth"] - 1,
                f"Parent {pid} depth mismatch for {nid}: {parent['depth']} != {row['depth'] - 1}",
            )
        seen_ids[nid] = row

    for lang in ("en", "ru"):
        _require(
            {1, 2, 3}.issubset(branches_by_lang.get(lang, set())),
            f"Missing branches for mindmap language {lang}: {branches_by_lang.get(lang)}",
        )

    # Privacy check across EVERY generated file in output_dir: zero trace of speech.md
    for gen_file in output_dir.rglob("*"):
        if gen_file.is_file():
            content = gen_file.read_text(encoding="utf-8")
            _require("speech.md" not in content.lower(), f"Privacy violation: speech.md found in {gen_file}")

    stats["total_rows"] = total_rows
    stats["size_category"] = expected_size_cat
    stats["translated_sutras"] = tr_count
    stats["untranslated_sutras"] = len(sutras) - tr_count
    stats["proofs_by_module"] = by_mod
    stats["mindmap_by_language"] = counts_by_lang
    return stats


def build_bundle(source_dir: Path, output_dir: Path, repo_id: str) -> tuple[dict[str, Any], dict[str, int]]:
    verify_allowlist(source_dir)
    meta = parse_citation_metadata(source_dir)
    lean_version = parse_lean_version(source_dir)
    abstract_en = extract_abstract(source_dir / "README.md", r"Abstract", meta["repository_code"])
    abstract_ru = extract_abstract(source_dir / "README.ru.md", r"Аннотация\s*\(Abstract\)", meta["repository_code"])

    documents = build_documents(source_dir, meta)
    sections = build_sections(source_dir)
    yoga_sutras = build_yoga_sutras(source_dir)
    lean4_proofs = build_lean4_proofs(source_dir, lean_version)
    mindmap_nodes = build_mindmap_nodes(source_dir)

    if output_dir.exists():
        shutil.rmtree(output_dir)
    (output_dir / "data").mkdir(parents=True, exist_ok=True)

    write_jsonl(output_dir / "data/documents.jsonl", documents)
    write_jsonl(output_dir / "data/sections.jsonl", sections)
    write_jsonl(output_dir / "data/yoga_sutras.jsonl", yoga_sutras)
    write_jsonl(output_dir / "data/lean4_proofs.jsonl", lean4_proofs)
    write_jsonl(output_dir / "data/mindmap_nodes.jsonl", mindmap_nodes)

    shutil.copy2(source_dir / "LICENSE", output_dir / "LICENSE")
    shutil.copy2(source_dir / "CITATION.cff", output_dir / "CITATION.cff")

    counts = {
        "documents": len(documents),
        "sections": len(sections),
        "yoga_sutras": len(yoga_sutras),
        "lean4_proofs": len(lean4_proofs),
        "mindmap_nodes": len(mindmap_nodes),
    }

    sections_by_doc: dict[str, int] = {}
    for sec in sections:
        sections_by_doc[sec["document"]] = sections_by_doc.get(sec["document"], 0) + 1

    sutra_chapter_stats: dict[int, tuple[int, int]] = {}
    for s in yoga_sutras:
        ch = s["chapter"]
        tr, tot = sutra_chapter_stats.get(ch, (0, 0))
        sutra_chapter_stats[ch] = (tr + (1 if s["is_translated"] else 0), tot + 1)

    proofs_by_module: dict[str, int] = {}
    for p in lean4_proofs:
        proofs_by_module[p["module"]] = proofs_by_module.get(p["module"], 0) + 1

    mindmap_by_lang: dict[str, int] = {}
    for m in mindmap_nodes:
        mindmap_by_lang[m["language"]] = mindmap_by_lang.get(m["language"], 0) + 1

    readme_content = render_dataset_card(
        repo_id=repo_id,
        meta=meta,
        lean_version=lean_version,
        abstract_en=abstract_en,
        abstract_ru=abstract_ru,
        counts=counts,
        sections_by_doc=sections_by_doc,
        sutra_chapter_stats=sutra_chapter_stats,
        proofs_by_module=proofs_by_module,
        mindmap_by_lang=mindmap_by_lang,
    )
    (output_dir / "README.md").write_text(readme_content, encoding="utf-8", newline="\n")
    return meta, counts


def upload_bundle(
    *,
    output_dir: Path,
    repo_id: str,
    meta: dict[str, Any],
    dry_run: bool,
) -> dict[str, Any]:
    commit_message = f"Sync NEOlution dataset v{meta['version']} ({meta['date_released']})"
    files = sorted(str(p.relative_to(output_dir)) for p in output_dir.rglob("*") if p.is_file())
    if dry_run:
        return {
            "uploaded": False,
            "dry_run": True,
            "repo_id": repo_id,
            "repo_type": "dataset",
            "commit_message": commit_message,
            "delete_patterns": ["data/*.jsonl"],
            "files": files,
        }

    token = os.environ.get("HF_TOKEN")
    if os.environ.get("CI") and not token:
        raise RuntimeError(
            "HF_TOKEN environment variable is required to publish from CI. "
            "Configure the HF_TOKEN secret in GitHub Settings -> Secrets and variables -> Actions."
        )

    # Lazy import so `--validate` never requires `huggingface_hub`.
    from huggingface_hub import HfApi  # type: ignore

    api = HfApi(token=token or None)
    commit_info = api.upload_folder(
        repo_id=repo_id,
        repo_type="dataset",
        folder_path=str(output_dir),
        delete_patterns=["data/*.jsonl"],
        commit_message=commit_message,
    )
    return {
        "uploaded": True,
        "dry_run": False,
        "repo_id": repo_id,
        "commit_message": commit_message,
        "commit_url": getattr(commit_info, "commit_url", None),
        "files": files,
    }


def ensure_out_dir_outside_source(source_dir: Path, out_dir: Path) -> None:
    resolved_src = source_dir.resolve()
    resolved_out = out_dir.resolve()

    if resolved_out == resolved_out.parent:
        raise RuntimeError(f"Refusing to use filesystem root as build output directory: {resolved_out}")

    try:
        resolved_out.relative_to(resolved_src)
    except ValueError:
        pass
    else:
        raise RuntimeError(
            f"Refusing to write build output inside source repository: {resolved_out} (source: {resolved_src})"
        )

    try:
        resolved_src.relative_to(resolved_out)
    except ValueError:
        pass
    else:
        raise RuntimeError(
            f"Refusing to use an ancestor of source repository as build output directory: {resolved_out} (source: {resolved_src})"
        )


def main() -> int:
    default_source = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Build, validate, and publish the NEOlution Hugging Face Dataset.")
    parser.add_argument(
        "--source-dir",
        type=Path,
        default=default_source,
        help="Path to the source neolution git repository (read-only).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory outside --source-dir (defaults to a temporary directory).",
    )
    parser.add_argument(
        "--repo-id",
        type=str,
        default="bshevchenko/neolution-ontology",
        help="Target Hugging Face dataset repository ID.",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate all 5 JSONLs against explicit PyArrow schemas, YAML card, and privacy invariants.",
    )
    parser.add_argument(
        "--check-tag",
        type=str,
        default=None,
        help="Assert that the provided release tag equals v<CITATION.cff version>.",
    )
    parser.add_argument(
        "--upload",
        action="store_true",
        help="Validate and upload the built bundle to Hugging Face Hub.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="When paired with --upload, validate and report upload plan without network calls.",
    )
    args = parser.parse_args()

    source_dir = args.source_dir.resolve()
    temp_ctx: tempfile.TemporaryDirectory[str] | None = None

    try:
        if args.out_dir is None:
            temp_ctx = tempfile.TemporaryDirectory(prefix="neolution-hf-dataset-")
            output_dir = Path(temp_ctx.name).resolve()
        else:
            output_dir = args.out_dir.resolve()

        ensure_out_dir_outside_source(source_dir, output_dir)

        meta, counts = build_bundle(source_dir, output_dir, args.repo_id)

        if args.check_tag is not None:
            expected_tag = f"v{meta['version']}"
            if args.check_tag != expected_tag:
                raise RuntimeError(
                    f"Release tag mismatch: --check-tag={args.check_tag!r} != CITATION.cff version {expected_tag!r}"
                )

        result: dict[str, Any] = {
            "status": "ok",
            "version": meta["version"],
            "repo_id": args.repo_id,
            "out_dir": str(output_dir) if args.out_dir is not None else "<tempdir>",
            "counts": counts,
        }

        if args.validate or args.upload:
            result["validation"] = validate_bundle(source_dir, output_dir, meta)

        if args.upload:
            result["upload"] = upload_bundle(
                output_dir=output_dir,
                repo_id=args.repo_id,
                meta=meta,
                dry_run=args.dry_run,
            )

        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


if __name__ == "__main__":
    sys.exit(main())
