from __future__ import annotations

import re
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]


class SkillContractTests(unittest.TestCase):
    def test_skill_frontmatter_and_no_placeholders(self) -> None:
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(
            text.startswith("---\nname: sloth-2d-act-mapcreate-skill\n")
        )
        self.assertIn("\ndescription:", text)
        self.assertIn("world/background", text)
        self.assertIn("grunt roster", text)
        self.assertIn("Boss mechanics", text)
        self.assertIn("interactive HTML", text)
        self.assertIn("chapter jump", text)
        self.assertIn("auto-tour", text)
        self.assertIn("explicit user approval", text)
        self.assertIn("--mode generate", text)
        self.assertNotIn("[TODO", text)
        self.assertNotIn("TODO:", text)
        self.assertLess(len(text.splitlines()), 500)

    def test_direct_references_exist(self) -> None:
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        relative_paths = re.findall(r"\]\((references/[^)]+)\)", text)
        self.assertGreaterEqual(len(relative_paths), 7)
        for relative_path in relative_paths:
            self.assertTrue((SKILL_ROOT / relative_path).is_file(), relative_path)

    def test_openai_metadata_matches_skill(self) -> None:
        text = (SKILL_ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn('display_name: "Sloth 2D ACT Map Creator"', text)
        self.assertIn("$sloth-2d-act-mapcreate-skill", text)
        self.assertNotIn("[TODO", text)

    def test_runtime_script_has_no_machine_specific_path(self) -> None:
        text = (SKILL_ROOT / "scripts" / "act_map_tool.py").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("/Users/", text)
        self.assertNotIn("john", text.lower())

    def test_html_preview_template_is_offline_and_has_data_markers(self) -> None:
        text = (
            SKILL_ROOT / "assets" / "html-preview-template.html"
        ).read_text(encoding="utf-8")
        self.assertIn("__ACT_PREVIEW_DATA_JSON__", text)
        self.assertIn("__ACT_PREVIEW_DATA_SHA256__", text)
        self.assertIn("__ACT_PREVIEW_PLAYER_SPRITE_DATA_URI__", text)
        self.assertIn('id="chapterStrip"', text)
        self.assertIn('id="autoTour"', text)
        self.assertIn('id="scopeScrubber"', text)
        self.assertIn('id="auditCard"', text)
        self.assertIn('id="reviewDecision"', text)
        self.assertIn('id="copyReviewFeedback"', text)
        self.assertIn("localStorage", text)
        self.assertNotIn("https://", text)
        self.assertNotIn("http://", text)
        self.assertNotIn("<script src=", text)

    def test_expected_repositories_files_exist(self) -> None:
        expected = (
            "AGENTS.md",
            "SKILL.md",
            "agents/openai.yaml",
            "scripts/act_map_tool.py",
            "references/workflow.md",
            "references/game-context-and-roster.md",
            "references/classic-act-grammar.md",
            "references/measurement-and-validation.md",
            "references/artifact-contract.md",
            "references/review-rubric.md",
            "references/star-tide-adapter.md",
            "references/html-preview-gate.md",
            "references/campaign-html-preview.md",
            "assets/html-preview-template.html",
        )
        for relative_path in expected:
            self.assertTrue((SKILL_ROOT / relative_path).is_file(), relative_path)


if __name__ == "__main__":
    unittest.main()
