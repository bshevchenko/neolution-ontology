#!/usr/bin/env python3
"""Automated tests for mindmap/scripts/sync_xmind.py (stdlib unittest only)."""

from __future__ import annotations

import copy
import json
import os
import shutil
import stat
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
MINDMAP_DIR = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sync_xmind  # noqa: E402


def _make_sample_sheet() -> dict:
    return {
        "id": "sheet-full-001",
        "revisionId": "rev-full-001",
        "class": "sheet",
        "title": "Map",
        "arrangeableLayerOrder": ["root-id"],
        "zones": [],
        "extensions": [
            {
                "provider": sync_xmind.SKELETON_EXT_PROVIDER,
                "content": {"centralTopic": sync_xmind.FULL_STRUCTURE_CLASS},
            },
            {
                "provider": "org.xmind.ui.background-texture",
                "content": {"style": "dots"},
            },
        ],
        "style": {"id": "sheet-style", "properties": {"svg:fill": "#333333FF"}},
        "theme": {"map": {"id": "theme-map", "properties": {"svg:fill": "#ffffff"}}},
        "rootTopic": {
            "id": "root-id",
            "class": "topic",
            "title": "∞ Test Map",
            "structureClass": sync_xmind.FULL_STRUCTURE_CLASS,
            "children": {
                "attached": [
                    {
                        "id": "b1",
                        "title": "1. First Branch",
                        "branch": "folded",
                        "children": {
                            "attached": [
                                {
                                    "id": "b1-c1",
                                    "title": "1. Numbered bullet with *star*",
                                    "style": {
                                        "id": "st-1",
                                        "properties": {"fo:font-style": "italic"},
                                    },
                                    "children": {
                                        "attached": [
                                            {
                                                "id": "b1-c1-leaf",
                                                "title": "Leaf with stale folded flag",
                                                "branch": "folded",
                                                "notes": {"plain": {"content": "Keep note"}},
                                                "image": {"src": "xap:resources/my%20img.png"},
                                            }
                                        ]
                                    },
                                },
                                {
                                    "id": "b1-c2",
                                    "title": "See first item",
                                    "labels": ["important"],
                                },
                            ]
                        },
                    },
                    {
                        "id": "b2",
                        "title": "2. Second Branch",
                        "children": {
                            "attached": [
                                {
                                    "id": "b2-c1",
                                    "title": "Bold and italic nested (2.15)",
                                    "attributedTitle": [
                                        {"text": "Bold and ", "fo:font-weight": "700"},
                                        {
                                            "text": "italic",
                                            "fo:font-weight": "700",
                                            "fo:font-style": "italic",
                                        },
                                        {"text": " nested", "fo:font-weight": "700"},
                                        {"text": " (2.15)"},
                                    ],
                                    "children": {
                                        "attached": [
                                            {
                                                "id": "b2-c1-sub",
                                                "title": "Code token KARMA.md here",
                                            }
                                        ]
                                    },
                                },
                                {
                                    "id": "b2-c2",
                                    "title": "Target node",
                                    "children": {
                                        "callout": [
                                            {"id": "b2-callout", "title": "Callout note"}
                                        ]
                                    },
                                },
                            ]
                        },
                    },
                    {
                        "id": "b3",
                        "title": "3. Third Branch",
                        "children": {
                            "attached": [
                                {
                                    "id": "b3-c1",
                                    "title": "Line 1\nLine 2",
                                    "markers": [{"markerId": "star-red"}],
                                }
                            ]
                        },
                    },
                ]
            },
        },
        "relationships": [
            {
                "id": "rel-b1",
                "end1Id": "b1-c2",
                "end2Id": "b1-c1",
            },
            {
                "id": "rel-b2",
                "end1Id": "b2-c1-sub",
                "end2Id": "b2-c2",
                "controlPoints": {"0": {"x": -10.5, "y": 20.0}},
                "lineEndPoints": {"1": {"x": 5.0, "y": -3.0}},
            },
        ],
    }


def _write_raw_xmind(
    path: Path,
    sheet_or_sheets: dict | list,
    *,
    with_thumbnail: bool = False,
    extra_resources: dict[str, bytes] | None = None,
    compress: int = zipfile.ZIP_STORED,
    metadata_override: object = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    sheets = sheet_or_sheets if isinstance(sheet_or_sheets, list) else [sheet_or_sheets]
    active_id = sheets[0].get("id") if sheets and isinstance(sheets[0], dict) else "s0"
    metadata = (
        metadata_override
        if metadata_override is not None
        else {
            "dataStructureVersion": "3",
            "creator": {"name": "Vana", "version": "27.01.05089"},
            "activeSheetId": active_id,
            "layoutEngineVersion": "5",
        }
    )
    manifest_entries = {"content.json": {}, "metadata.json": {}}
    if with_thumbnail:
        manifest_entries["Thumbnails/thumbnail.png"] = {}
    if extra_resources:
        for name in extra_resources:
            manifest_entries[name] = {}
    manifest = {"file-entries": manifest_entries}

    with zipfile.ZipFile(path, "w", compression=compress) as zf:
        zf.writestr("content.json", json.dumps(sheets, ensure_ascii=False).encode("utf-8"))
        zf.writestr("metadata.json", json.dumps(metadata, ensure_ascii=False).encode("utf-8"))
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False).encode("utf-8"))
        zf.writestr("content.xml", b"<xmap-content/>")
        if with_thumbnail:
            zf.writestr("Thumbnails/thumbnail.png", b"\x89PNG\r\nfake-thumb-bytes" * 200)
        if extra_resources:
            for name, payload in extra_resources.items():
                zf.writestr(name, payload)


class TestMarkdownFormatting(unittest.TestCase):
    def test_nested_bold_italic_and_merging(self) -> None:
        node = {
            "title": "Для различающего всё лишь страдание (2.15)",
            "attributedTitle": [
                {"text": "Для различающего вс", "fo:font-weight": "700"},
                {"text": "ё", "fo:font-weight": "700", "fo:font-style": "italic"},
                {"text": " лишь страдание", "fo:font-weight": "700"},
                {"text": " (2.15)"},
            ],
        }
        self.assertEqual(
            sync_xmind.format_topic_title_md(node, is_list_item=True),
            "**Для различающего вс*ё* лишь страдание** (2.15)",
        )

    def test_combined_bold_italic_single_word(self) -> None:
        node = {
            "title": "accumulation of antihabits",
            "attributedTitle": [
                {"text": "accumulation of "},
                {"text": "antihabits", "fo:font-weight": "700", "fo:font-style": "italic"},
            ],
        }
        self.assertEqual(
            sync_xmind.format_topic_title_md(node, is_list_item=True),
            "accumulation of ***antihabits***",
        )

    def test_overlapping_bold_italic_and_whitespace_boundaries(self) -> None:
        # Overlapping transitions without whitespace use clean HTML tags (no ****)
        ov1 = {
            "title": "abc",
            "attributedTitle": [
                {"text": "a", "fo:font-weight": "700"},
                {"text": "b", "fo:font-weight": "700", "fo:font-style": "italic"},
                {"text": "c", "fo:font-style": "italic"},
            ],
        }
        self.assertEqual(
            sync_xmind.format_topic_title_md(ov1), "<strong>a<em>b</em></strong><em>c</em>"
        )

        ov2 = {
            "title": "abc",
            "attributedTitle": [
                {"text": "a", "fo:font-style": "italic"},
                {"text": "b", "fo:font-weight": "700", "fo:font-style": "italic"},
                {"text": "c", "fo:font-weight": "700"},
            ],
        }
        self.assertEqual(
            sync_xmind.format_topic_title_md(ov2), "<em>a<strong>b</strong></em><strong>c</strong>"
        )

        # Trailing / leading / whitespace-only styled runs
        ws1 = {
            "title": "Bold normal",
            "attributedTitle": [
                {"text": "Bold ", "fo:font-weight": "700"},
                {"text": "normal"},
            ],
        }
        self.assertEqual(sync_xmind.format_topic_title_md(ws1), "**Bold** normal")

        ws2 = {
            "title": "normal italic",
            "attributedTitle": [
                {"text": "normal"},
                {"text": " italic", "fo:font-style": "italic"},
            ],
        }
        self.assertEqual(sync_xmind.format_topic_title_md(ws2), "normal *italic*")

        ws3 = {
            "title": "a b",
            "attributedTitle": [
                {"text": "a"},
                {"text": " ", "fo:font-weight": "700"},
                {"text": "b"},
            ],
        }
        self.assertEqual(sync_xmind.format_topic_title_md(ws3), "a b")

        ws4 = {
            "title": "Bold both italic",
            "attributedTitle": [
                {"text": "Bold ", "fo:font-weight": "700"},
                {"text": "both", "fo:font-weight": "700", "fo:font-style": "italic"},
                {"text": " italic", "fo:font-style": "italic"},
            ],
        }
        self.assertEqual(
            sync_xmind.format_topic_title_md(ws4), "**Bold *both*** *italic*"
        )

        # Whitespace-only run between styled neighbors must NOT duplicate space
        ws_between = {
            "title": "w1 w3",
            "attributedTitle": [
                {"text": "w1", "fo:font-weight": "700", "fo:font-style": "italic"},
                {"text": " ", "fo:font-weight": "700"},
                {"text": "w3", "fo:font-weight": "700", "fo:font-style": "italic"},
            ],
        }
        out_ws_between = sync_xmind.format_topic_title_md(ws_between)
        self.assertNotIn("  ", out_ws_between)
        self.assertEqual(
            out_ws_between, "<strong><em>w1</em> <em>w3</em></strong>"
        )

        # Consecutive boundary whitespace-only styled runs settle to plain spaces
        ws_consec = {
            "title": "   ",
            "attributedTitle": [
                {"text": " ", "fo:font-weight": "700"},
                {"text": " ", "fo:font-weight": "700", "fo:font-style": "italic"},
                {"text": " ", "fo:font-weight": "700"},
            ],
        }
        self.assertEqual(sync_xmind.format_topic_title_md(ws_consec), "   ")

        # Intraword style swap / split-*** routes safely to HTML tags
        swap1 = {
            "title": "w1w2w3",
            "attributedTitle": [
                {"text": "w1", "fo:font-weight": "700"},
                {"text": "w2", "fo:font-style": "italic"},
                {"text": "w3", "fo:font-weight": "700", "fo:font-style": "italic"},
            ],
        }
        self.assertEqual(
            sync_xmind.format_topic_title_md(swap1),
            "<strong>w1</strong><em>w2<strong>w3</strong></em>",
        )
        split_tri = {
            "title": "w1w2w3",
            "attributedTitle": [
                {"text": "w1", "fo:font-weight": "700", "fo:font-style": "italic"},
                {"text": "w2", "fo:font-weight": "700"},
                {"text": "w3", "fo:font-weight": "700", "fo:font-style": "italic"},
            ],
        }
        self.assertEqual(
            sync_xmind.format_topic_title_md(split_tri),
            "<strong><em>w1</em>w2<em>w3</em></strong>",
        )

        # Empty attributedTitle falls back to title; None title becomes ""
        self.assertEqual(
            sync_xmind.format_topic_title_md(
                {"title": "Fallback", "attributedTitle": [{"text": ""}]}
            ),
            "Fallback",
        )
        self.assertEqual(sync_xmind.format_topic_title_md({"title": None}), "")

    def test_star_and_ordered_list_escaping(self) -> None:
        node = {"title": "1. Item with * and **"}
        self.assertEqual(
            sync_xmind.format_topic_title_md(node, is_list_item=True),
            r"1\. Item with \* and \*\*",
        )
        # Headings must NOT escape leading "1."
        self.assertEqual(
            sync_xmind.format_topic_title_md(node, is_list_item=False),
            r"1. Item with \* and \*\*",
        )
        # Dotted section numbers like "1.2." must NOT be escaped
        sutra = {"title": "1.2. Yoga"}
        self.assertEqual(
            sync_xmind.format_topic_title_md(sutra, is_list_item=True),
            "1.2. Yoga",
        )

    def test_multiline_collapsed_to_br(self) -> None:
        node = {"title": "Alpha\r\nBeta\nGamma"}
        self.assertEqual(
            sync_xmind.format_topic_title_md(node, is_list_item=True),
            "Alpha<br>Beta<br>Gamma",
        )

    def test_yaml_title_quoting_and_indented_frontmatter_key(self) -> None:
        self.assertEqual(sync_xmind.format_yaml_scalar("∞ Neolution"), "∞ Neolution")
        self.assertEqual(
            sync_xmind.format_yaml_scalar("Neolution: A Map"), '"Neolution: A Map"'
        )
        self.assertEqual(sync_xmind.format_yaml_scalar("Map #1"), '"Map #1"')
        self.assertEqual(sync_xmind.format_yaml_scalar('"Quoted"'), '"\\"Quoted\\""')
        self.assertEqual(sync_xmind.format_yaml_scalar("true"), '"true"')
        self.assertEqual(sync_xmind.format_yaml_scalar("123"), '"123"')
        self.assertEqual(sync_xmind.format_yaml_scalar("0x10"), '"0x10"')
        self.assertEqual(sync_xmind.format_yaml_scalar("2026-01-01"), '"2026-01-01"')
        self.assertEqual(sync_xmind.format_yaml_scalar("12:30"), '"12:30"')
        self.assertEqual(sync_xmind.format_yaml_scalar("1:20:30"), '"1:20:30"')
        self.assertEqual(sync_xmind.format_yaml_scalar(""), '""')

        existing_md = (
            "---\n"
            "title: Old\n"
            "markmap:\n"
            "  title: KeepNestedTitle\n"
            "  foldLevel: 2\n"
            "---\n"
        )
        rendered = sync_xmind.render_markdown(
            {"id": "r", "title": "Neolution: Map #1", "children": {"attached": []}},
            existing_md_text=existing_md,
        )
        self.assertIn('title: "Neolution: Map #1"\n', rendered)
        self.assertIn("  title: KeepNestedTitle\n", rendered)

    def test_backtick_preservation_and_collision_safety(self) -> None:
        sheet = _make_sample_sheet()
        existing_md = (
            "---\n"
            "title: Old Title\n"
            "markmap:\n"
            "  foldLevel: 3\n"
            "  customOpt: true\n"
            "---\n\n"
            "## 1. First Branch\n"
            "  - Code token `KARMA.md` here\n"
            "- Ambiguous `A` B\n"
            "- Ambiguous A `B`\n"
        )
        rendered = sync_xmind.render_markdown(sheet["rootTopic"], existing_md_text=existing_md)
        self.assertIn("title: ∞ Test Map\n", rendered)
        self.assertIn("  foldLevel: 3\n  customOpt: true\n", rendered)
        self.assertIn("  - Code token `KARMA.md` here\n", rendered)
        self.assertIn("## 1. First Branch\n", rendered)
        self.assertIn(r"- 1\. Numbered bullet with \*star\*" + "\n", rendered)
        self.assertIn("- **Bold and *italic* nested** (2.15)\n", rendered)
        self.assertIn("- Line 1<br>Line 2\n", rendered)

        _, bt_map = sync_xmind._extract_existing_frontmatter_and_backticks(existing_md)
        self.assertNotIn("- Ambiguous A B", bt_map)


class TestSyncWorkflow(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.mindmap_dir = Path(self._tmp.name)
        self.en_dir = self.mindmap_dir / "xmind" / "en"
        self.full_path = self.en_dir / "neolution.xmind"
        self.part_paths = [
            self.en_dir / p for p in sync_xmind.LANG_CONFIGS["en"].part_filenames
        ]
        self.md_path = self.mindmap_dir / "NEOLUTION.md"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _assert_clean_archive(
        self, path: Path, expected_structure: str, expected_rel_count: int
    ) -> dict:
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o644)
        with zipfile.ZipFile(path, "r") as zf:
            self.assertIsNone(zf.testzip())
            names = zf.namelist()
            self.assertFalse(any(n.startswith("Thumbnails/") for n in names))
            for info in zf.infolist():
                self.assertEqual(info.compress_type, zipfile.ZIP_DEFLATED)
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
            self.assertNotIn("Thumbnails/thumbnail.png", manifest["file-entries"])
            for entry in manifest["file-entries"]:
                self.assertIn(entry, names)
            content = json.loads(zf.read("content.json").decode("utf-8"))
            metadata = json.loads(zf.read("metadata.json").decode("utf-8"))

        sheet = content[0]
        self.assertEqual(metadata["activeSheetId"], sheet["id"])
        rt = sheet["rootTopic"]
        self.assertIn(rt["id"], sheet["arrangeableLayerOrder"])
        self.assertEqual(rt["structureClass"], expected_structure)
        ext_vals = [
            e["content"]["centralTopic"]
            for e in sheet["extensions"]
            if e.get("provider") == sync_xmind.SKELETON_EXT_PROVIDER
        ]
        self.assertEqual(ext_vals, [expected_structure])
        self.assertEqual(len(sheet["relationships"]), expected_rel_count)

        # Verify fold state invariants: only nodes with attached children are folded
        self.assertNotIn("branch", rt)

        def check_fold(node: dict, depth: int) -> None:
            has_attached = sync_xmind._has_attached_children(node)
            if depth >= 1 and has_attached:
                self.assertEqual(node.get("branch"), "folded", node.get("title"))
            elif depth >= 1:
                self.assertNotIn("branch", node, node.get("title"))
            for child in sync_xmind._iter_child_topics(node):
                check_fold(child, depth + 1)

        check_fold(rt, 0)
        return sheet

    def test_full_sync_preserves_everything_and_is_idempotent(self) -> None:
        sheet = _make_sample_sheet()
        _write_raw_xmind(
            self.full_path,
            sheet,
            with_thumbnail=True,
            extra_resources={"resources/my img.png": b"PNGDATA"},
        )
        os.chmod(self.full_path, 0o644)
        raw_size = self.full_path.stat().st_size

        report = sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="auto")
        self.assertEqual(report.source, "full")
        self.assertEqual(report.node_count, 12)
        self.assertEqual(report.relationship_count, 2)
        self.assertEqual(report.dropped_cross_branch_rels, 0)
        self.assertEqual(len(report.written_files), 5)
        self.assertLess(self.full_path.stat().st_size, raw_size)
        self.assertEqual(stat.S_IMODE(self.md_path.stat().st_mode), 0o644)

        full_s = self._assert_clean_archive(
            self.full_path, sync_xmind.FULL_STRUCTURE_CLASS, 2
        )
        p1_s = self._assert_clean_archive(
            self.part_paths[0], sync_xmind.PART_STRUCTURE_CLASS, 1
        )
        p2_s = self._assert_clean_archive(
            self.part_paths[1], sync_xmind.PART_STRUCTURE_CLASS, 1
        )
        p3_s = self._assert_clean_archive(
            self.part_paths[2], sync_xmind.PART_STRUCTURE_CLASS, 0
        )

        self.assertEqual(len({full_s["id"], p1_s["id"], p2_s["id"], p3_s["id"]}), 4)

        # Callout-only node b2-c2 must NOT be folded
        b2_c2 = p2_s["rootTopic"]["children"]["attached"][1]
        self.assertNotIn("branch", b2_c2)
        self.assertEqual(b2_c2["children"]["callout"][0]["id"], "b2-callout")

        # Styles, notes, labels, markers, relationships & controlPoints preserved
        b1_c1 = p1_s["rootTopic"]["children"]["attached"][0]
        self.assertEqual(b1_c1["style"]["properties"]["fo:font-style"], "italic")
        self.assertEqual(
            b1_c1["children"]["attached"][0]["notes"]["plain"]["content"], "Keep note"
        )
        self.assertEqual(
            p1_s["rootTopic"]["children"]["attached"][1]["labels"], ["important"]
        )
        self.assertEqual(
            p2_s["relationships"][0]["controlPoints"], {"0": {"x": -10.5, "y": 20.0}}
        )
        self.assertEqual(
            p2_s["relationships"][0]["lineEndPoints"], {"1": {"x": 5.0, "y": -3.0}}
        )
        self.assertEqual(
            p3_s["rootTopic"]["children"]["attached"][0]["markers"],
            [{"markerId": "star-red"}],
        )

        # URL-encoded resource kept in full & part 1, omitted from parts 2 & 3
        with zipfile.ZipFile(self.full_path, "r") as zf:
            self.assertIn("resources/my img.png", zf.namelist())
        with zipfile.ZipFile(self.part_paths[0], "r") as zf:
            self.assertIn("resources/my img.png", zf.namelist())
        with zipfile.ZipFile(self.part_paths[1], "r") as zf:
            self.assertNotIn("resources/my img.png", zf.namelist())

        # Second run is 100% idempotent, and --check exits 0
        report2 = sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="auto")
        self.assertEqual(report2.changed_files, [])
        self.assertEqual(report2.written_files, [])
        self.assertEqual(
            sync_xmind.main(
                ["--lang", "en", "--mindmap-dir", str(self.mindmap_dir), "--check"]
            ),
            0,
        )

    def test_parts_roundtrip_merges_deletions_resources_and_custom_branch_structure(
        self,
    ) -> None:
        sheet = _make_sample_sheet()
        sheet["rootTopic"]["children"]["attached"][0]["structureClass"] = (
            "org.xmind.ui.tree.right"
        )
        sheet["relationships"].append(
            {"id": "rel-cross", "end1Id": "b1-c2", "end2Id": "b3-c1"}
        )
        sheet["relationships"].append(
            {"end1Id": "b1-c2", "end2Id": "b1-c1"}  # relationship without id
        )
        _write_raw_xmind(
            self.full_path,
            sheet,
            with_thumbnail=True,
            extra_resources={"resources/my img.png": b"PNGDATA"},
        )

        r1 = sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")
        self.assertEqual(r1.relationship_count, 4)
        self.assertEqual(r1.dropped_cross_branch_rels, 1)  # only rel-cross, NOT id-less rel

        # Edit Part 2 on iPad: add node + image resource, delete existing rel-b2, add new rel
        part2_arc = sync_xmind.read_xmind(self.part_paths[1])
        p2_sheet = copy.deepcopy(part2_arc.content[0])
        p2_sheet["rootTopic"]["children"]["attached"].append(
            {
                "id": "b2-new",
                "title": "Added on iPad",
                "image": {"src": "xap:resources/ipad.png"},
            }
        )
        p2_sheet["relationships"] = [
            {"id": "rel-b2-new", "end1Id": "b2-new", "end2Id": "b2-c2"}
        ]
        _write_raw_xmind(
            self.part_paths[1],
            p2_sheet,
            with_thumbnail=True,
            extra_resources={"resources/ipad.png": b"IPADPNG"},
        )

        r2 = sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="auto")
        self.assertEqual(r2.source, "parts")
        self.assertEqual(r2.node_count, 13)
        self.assertEqual(r2.relationship_count, 4)

        full_arc = sync_xmind.read_xmind(self.full_path)
        full_rel_ids = {r.get("id") for r in full_arc.content[0]["relationships"]}
        # Deleted rel-b2 must NOT be resurrected; rel-cross & rel-b2-new preserved
        self.assertNotIn("rel-b2", full_rel_ids)
        self.assertIn("rel-b2-new", full_rel_ids)
        self.assertIn("rel-cross", full_rel_ids)
        self.assertIn("Added on iPad", self.md_path.read_text(encoding="utf-8"))

        # Custom structureClass on branch 1 preserved; branch 2 has no root-only class/structure
        b1_in_full = full_arc.content[0]["rootTopic"]["children"]["attached"][0]
        b2_in_full = full_arc.content[0]["rootTopic"]["children"]["attached"][1]
        self.assertEqual(b1_in_full.get("structureClass"), "org.xmind.ui.tree.right")
        self.assertNotIn("class", b2_in_full)
        self.assertNotIn("structureClass", b2_in_full)

        # Resource added in Part 2 propagated to full map
        with zipfile.ZipFile(self.full_path, "r") as zf:
            self.assertIn("resources/ipad.png", zf.namelist())
            self.assertIn("resources/my img.png", zf.namelist())

        # Deleting node b3-c1 in Part 3 cleanly prunes dangling rel-cross
        p3_sheet = copy.deepcopy(sync_xmind.read_xmind(self.part_paths[2]).content[0])
        p3_sheet["rootTopic"]["children"]["attached"] = []
        _write_raw_xmind(self.part_paths[2], p3_sheet, with_thumbnail=True)

        r3 = sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="auto")
        self.assertEqual(r3.source, "parts")
        full_arc3 = sync_xmind.read_xmind(self.full_path)
        full_rel_ids3 = {r.get("id") for r in full_arc3.content[0]["relationships"]}
        self.assertNotIn("rel-cross", full_rel_ids3)

    def test_floating_detached_topics_preserved_and_hoisted(self) -> None:
        sheet = _make_sample_sheet()
        sheet["rootTopic"]["children"]["detached"] = [
            {"id": "float-1", "title": "Floating note"}
        ]
        sheet["arrangeableLayerOrder"] = ["root-id", "float-1"]
        _write_raw_xmind(self.full_path, sheet, with_thumbnail=True)

        sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")
        full_sheet = sync_xmind.read_xmind(self.full_path).content[0]
        self.assertEqual(full_sheet["arrangeableLayerOrder"], ["root-id", "float-1"])

        # Add a detached topic inside Part 1 and merge back -> hoisted to full rootTopic
        p1_sheet = copy.deepcopy(sync_xmind.read_xmind(self.part_paths[0]).content[0])
        p1_sheet["rootTopic"]["children"]["detached"] = [
            {"id": "float-from-p1", "title": "Floating from P1"}
        ]
        _write_raw_xmind(self.part_paths[0], p1_sheet, with_thumbnail=True)

        sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="auto")
        merged_full = sync_xmind.read_xmind(self.full_path).content[0]
        b1_merged = merged_full["rootTopic"]["children"]["attached"][0]
        self.assertNotIn("detached", b1_merged.get("children", {}))
        det_ids = [d["id"] for d in merged_full["rootTopic"]["children"]["detached"]]
        self.assertEqual(det_ids, ["float-1", "float-from-p1"])
        self.assertEqual(
            merged_full["arrangeableLayerOrder"],
            ["root-id", "float-1", "float-from-p1"],
        )

    def test_mtime_invariant_and_rapid_no_thumbnail_part_edits(self) -> None:
        sheet = _make_sample_sheet()
        _write_raw_xmind(self.full_path, sheet, with_thumbnail=True)
        sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")

        # Thumbnail-only save on Part 1 (no content diff on full) at T+10
        p1_sheet = sync_xmind.read_xmind(self.part_paths[0]).content[0]
        _write_raw_xmind(self.part_paths[0], p1_sheet, with_thumbnail=True)
        future = time.time() + 10.0
        os.utime(self.part_paths[0], (future, future))

        sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="auto")
        # Full mtime must now be >= max(part mtimes) so next auto run picks full
        self.assertGreaterEqual(
            self.full_path.stat().st_mtime,
            max(p.stat().st_mtime for p in self.part_paths),
        )
        src, _ = sync_xmind.detect_source(sync_xmind.LANG_CONFIGS["en"], self.en_dir)
        self.assertEqual(src, "full")

        # Rapid no-thumbnail edit on Part 3 just 0.05s after full must be detected as parts
        p3_sheet = sync_xmind.read_xmind(self.part_paths[2]).content[0]
        p3_sheet["rootTopic"]["children"]["attached"][0]["title"] = "Rapid edit"
        _write_raw_xmind(self.part_paths[2], p3_sheet, with_thumbnail=False)
        t_rapid = self.full_path.stat().st_mtime + 0.05
        os.utime(self.part_paths[2], (t_rapid, t_rapid))

        r = sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="auto")
        self.assertEqual(r.source, "parts")
        self.assertIn("Rapid edit", self.md_path.read_text(encoding="utf-8"))

    def test_auto_detect_aborts_on_conflicts(self) -> None:
        sheet = _make_sample_sheet()
        _write_raw_xmind(self.full_path, sheet, with_thumbnail=True)
        sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")

        # Conflict 1: both full and part 1 have thumbnails
        full_s = sync_xmind.read_xmind(self.full_path).content[0]
        p1_s = sync_xmind.read_xmind(self.part_paths[0]).content[0]
        _write_raw_xmind(self.full_path, full_s, with_thumbnail=True)
        _write_raw_xmind(self.part_paths[0], p1_s, with_thumbnail=True)

        with self.assertRaises(sync_xmind.SyncError) as ctx:
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="auto")
        self.assertIn("Conflict", str(ctx.exception))
        self.assertEqual(
            sync_xmind.main(["--lang", "en", "--mindmap-dir", str(self.mindmap_dir)]), 2
        )

        # Explicit --source full resolves cleanly and preserves mtime invariant
        r = sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")
        self.assertEqual(r.source, "full")

        # Conflict 2: part 1 has older thumbnail, full has newer mtime without thumbnail
        _write_raw_xmind(self.part_paths[0], p1_s, with_thumbnail=True)
        t_old = time.time() - 10.0
        os.utime(self.part_paths[0], (t_old, t_old))
        t_new = time.time() + 10.0
        os.utime(self.full_path, (t_new, t_new))

        with self.assertRaises(sync_xmind.SyncError) as ctx2:
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="auto")
        self.assertIn("Conflict", str(ctx2.exception))

    def test_validation_and_malformed_json_errors(self) -> None:
        # Multi-sheet workbook rejected (never silently drops sheet 2)
        s1 = _make_sample_sheet()
        s2 = copy.deepcopy(s1)
        s2["id"] = "sheet-2"
        _write_raw_xmind(self.full_path, [s1, s2])
        with self.assertRaises(sync_xmind.SyncError) as ctx:
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")
        self.assertIn("multi-sheet", str(ctx.exception))

        # Wrong branch count (2 instead of 3)
        sheet = _make_sample_sheet()
        sheet["rootTopic"]["children"]["attached"].pop()
        _write_raw_xmind(self.full_path, sheet)
        with self.assertRaises(sync_xmind.SyncError):
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")

        # Duplicate node IDs
        sheet2 = _make_sample_sheet()
        sheet2["rootTopic"]["children"]["attached"][1]["id"] = "b1"
        _write_raw_xmind(self.full_path, sheet2)
        with self.assertRaises(sync_xmind.SyncError):
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")

        # Malformed metadata.json (list instead of dict)
        _write_raw_xmind(self.full_path, _make_sample_sheet(), metadata_override=[])
        with self.assertRaises(sync_xmind.SyncError):
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")

        # rootTopic is None
        bad_rt = _make_sample_sheet()
        bad_rt["rootTopic"] = None
        _write_raw_xmind(self.full_path, bad_rt)
        with self.assertRaises(sync_xmind.SyncError):
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")

        # Missing sheet id
        no_id = _make_sample_sheet()
        del no_id["id"]
        _write_raw_xmind(self.full_path, no_id)
        with self.assertRaises(sync_xmind.SyncError):
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")

        # relationships is non-list
        bad_rels = _make_sample_sheet()
        bad_rels["relationships"] = "invalid"
        _write_raw_xmind(self.full_path, bad_rels)
        with self.assertRaises(sync_xmind.SyncError):
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")

        # relationships is None -> coerced cleanly to []
        none_rels = _make_sample_sheet()
        none_rels["relationships"] = None
        _write_raw_xmind(self.full_path, none_rels)
        r_ok = sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")
        self.assertEqual(r_ok.relationship_count, 0)

        # Corrupt ZIP
        self.full_path.write_bytes(b"not a zip file")
        with self.assertRaises(sync_xmind.SyncError):
            sync_xmind.sync_language(self.mindmap_dir, "en", source_mode="full")

    def test_check_mode_does_not_modify_files(self) -> None:
        sheet = _make_sample_sheet()
        _write_raw_xmind(self.full_path, sheet, with_thumbnail=True)
        before = self.full_path.read_bytes()

        rc = sync_xmind.main(
            ["--lang", "en", "--mindmap-dir", str(self.mindmap_dir), "--check"]
        )
        self.assertEqual(rc, 1)
        self.assertEqual(self.full_path.read_bytes(), before)
        self.assertFalse(self.md_path.exists())
        self.assertFalse(self.part_paths[0].exists())


class TestRealRepoSnapshot(unittest.TestCase):
    """Run sync on a temporary copy of the real repository mindmap/ directory."""

    def test_real_en_and_ru_sync_lossless(self) -> None:
        if not (MINDMAP_DIR / "xmind" / "en" / "neolution.xmind").is_file():
            self.skipTest("Real repo mindmap files not present")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_mindmap = Path(tmp) / "mindmap"
            shutil.copytree(MINDMAP_DIR / "xmind", tmp_mindmap / "xmind")
            shutil.copy2(MINDMAP_DIR / "NEOLUTION.md", tmp_mindmap / "NEOLUTION.md")
            shutil.copy2(MINDMAP_DIR / "NEOLUTION.ru.md", tmp_mindmap / "NEOLUTION.ru.md")

            orig_en_md = (tmp_mindmap / "NEOLUTION.md").read_text(encoding="utf-8")
            orig_ru_md = (tmp_mindmap / "NEOLUTION.ru.md").read_text(encoding="utf-8")
            orig_counts: dict[str, int] = {}
            orig_rels: dict[str, int] = {}
            for lang, cfg in sync_xmind.LANG_CONFIGS.items():
                orig_full = sync_xmind.read_xmind(
                    tmp_mindmap / cfg.xmind_subdir / cfg.full_filename
                )
                orig_counts[lang] = len(
                    sync_xmind.collect_topic_ids(orig_full.content[0]["rootTopic"])
                )
                orig_rels[lang] = len(orig_full.content[0]["relationships"])
                self.assertGreaterEqual(orig_counts[lang], 1290)
                self.assertGreaterEqual(orig_rels[lang], 8)

            rc = sync_xmind.main(["--mindmap-dir", str(tmp_mindmap)])
            self.assertEqual(rc, 0)

            self.assertEqual(
                (tmp_mindmap / "NEOLUTION.md").read_text(encoding="utf-8"), orig_en_md
            )
            self.assertEqual(
                (tmp_mindmap / "NEOLUTION.ru.md").read_text(encoding="utf-8"), orig_ru_md
            )

            rc_check = sync_xmind.main(["--mindmap-dir", str(tmp_mindmap), "--check"])
            self.assertEqual(rc_check, 0)

            for lang, cfg in sync_xmind.LANG_CONFIGS.items():
                xdir = tmp_mindmap / cfg.xmind_subdir
                full_arc = sync_xmind.read_xmind(xdir / cfg.full_filename)
                self.assertFalse(full_arc.has_thumbnail)
                full_ids = sync_xmind.collect_topic_ids(full_arc.content[0]["rootTopic"])
                self.assertEqual(len(full_ids), orig_counts[lang])
                self.assertEqual(len(full_arc.content[0]["relationships"]), orig_rels[lang])

                part_node_sum = 0
                part_rel_sum = 0
                for pfn in cfg.part_filenames:
                    parc = sync_xmind.read_xmind(xdir / pfn)
                    self.assertFalse(parc.has_thumbnail)
                    part_node_sum += len(
                        sync_xmind.collect_topic_ids(parc.content[0]["rootTopic"])
                    )
                    part_rel_sum += len(parc.content[0]["relationships"])
                self.assertEqual(part_node_sum + 1, orig_counts[lang])
                self.assertEqual(part_rel_sum, orig_rels[lang])


if __name__ == "__main__":
    unittest.main()
