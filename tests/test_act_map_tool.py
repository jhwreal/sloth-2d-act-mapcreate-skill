from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List


SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_ROOT / "scripts" / "act_map_tool.py"
SPEC = importlib.util.spec_from_file_location("act_map_tool", SCRIPT)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Unable to load act_map_tool module")
TOOL = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = TOOL
SPEC.loader.exec_module(TOOL)


class ActMapToolTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            check=False,
            capture_output=True,
            text=True,
        )

    def init_package(self, output: Path) -> subprocess.CompletedProcess[str]:
        return self.run_cli(
            "init",
            "--output",
            str(output),
            "--act-id",
            "act_01_redesign",
            "--source-scene",
            "res://levels/act_01.tscn",
            "--redesign-scene",
            "res://levels/act_01_redesign_greybox.tscn",
            "--viewport-width",
            "640",
            "--viewport-height",
            "360",
        )

    def add_valid_design_context(self, manifest: Dict[str, Any]) -> None:
        manifest["design_context"] = {
            "background": {
                "source_paths": ["docs/world/moon_archive.md"],
                "summary": (
                    "A moonlit archive is being rewritten by a mechanical binder."
                ),
                "act_purpose": (
                    "Climb from public stacks to the sealed index and stop the rewrite."
                ),
                "location_progression": [
                    "public stacks",
                    "broken catalog lift",
                    "sealed index",
                ],
                "landmarks": ["tilted moon dial", "hanging index bell"],
            },
            "player_verbs": ["run", "jump", "sword_attack"],
            "grunt_roster": [
                {
                    "id": "shield_clerk",
                    "source_paths": ["res://enemies/shield_clerk.gd"],
                    "role": "front-facing space holder",
                    "locomotion": "slow ground patrol",
                    "attack_pattern": "guard then short counter",
                    "telegraph": "raises a glowing ledger",
                    "counterplay": "use the upper bypass or attack after the counter",
                    "terrain_synergy": "wide lower platform below an optional ledge",
                }
            ],
            "no_grunt_rationale": "",
            "boss": {
                "required": True,
                "id": "archive_binder",
                "source_paths": ["res://bosses/archive_binder.gd"],
                "phases": ["index sweep", "page lock"],
                "mechanics": ["horizontal sweep", "temporary route lock"],
                "arena_requirements": ["wide floor", "two safe upper shelves"],
                "foreshadowing_requirements": ["sweep_warning"],
                "not_required_rationale": "",
            },
            "classic_inspirations": [
                {
                    "source": "classic action-platform teaching analysis",
                    "abstract_principles": [
                        "show a rule safely before combining it",
                        "tie enemy roles to approach surfaces",
                    ],
                    "copies_specific_expression": False,
                }
            ],
        }
        manifest["cells"][0].update(
            {
                "environment_story_beat": (
                    "The public stacks visibly bend toward the sealed index."
                ),
                "landmark": "tilted moon dial",
                "enemy_roles": ["shield_clerk"],
                "boss_foreshadowing": ["sweep_warning"],
                "boss_encounter": False,
            }
        )
        first = manifest["cells"][0]
        manifest["cells"].append(
            {
                "id": first["id"].replace("CELL01", "CELL02"),
                "order": 2,
                "purpose": "Examine learned positioning against the Archive Binder.",
                "decision": (
                    "Stay low for a direct punish or use the shelves for a safer reset."
                ),
                "primary_mechanic": "orientation",
                "teaching_stage": "exam",
                "supporting_mechanics": ["attack"],
                "environment_story_beat": (
                    "The sealed index opens and the hanging bell starts the final rewrite."
                ),
                "landmark": "hanging index bell",
                "enemy_roles": [],
                "boss_foreshadowing": [],
                "boss_encounter": True,
                "start_x": 640.0,
                "end_x": 1280.0,
                "pressure": "high",
                "threats": ["boss_sweep"],
                "jumps": [],
                "camera_previews_action": True,
                "failure_readable": True,
                "recovery_after": True,
                "checkpoint": False,
                "exit_cue": "The restored moon dial illuminates the exit.",
                "exception_rationale": "",
            }
        )
        manifest["plan_evidence"]["context_path"] = (
            "docs/level_design/act_01/game_context.md"
        )

    def measured_manifest(self) -> Dict[str, Any]:
        manifest = TOOL.build_manifest(
            "act_01_redesign",
            "res://levels/act_01.tscn",
            "res://levels/act_01_redesign_greybox.tscn",
            640.0,
            360.0,
        )
        self.add_valid_design_context(manifest)
        manifest["player_metrics"].update(
            {
                "measured": True,
                "measurement_sources": [
                    "res://tests/act_01_movement_measurement.gd",
                    "docs/level_design/act_01/jump_envelope.csv",
                ],
                "collider_width": 32.0,
                "collider_height": 48.0,
                "run_speed": 240.0,
                "max_run_jump_distance": 200.0,
                "max_jump_height": 64.0,
                "attack_reach": 72.0,
            }
        )
        manifest["plan_evidence"].update(
            {
                "authored": True,
                "score_status": "measured",
                "audit_path": "docs/level_design/act_01/current_act_audit.md",
                "context_path": "docs/level_design/act_01/game_context.md",
                "beat_sheet_path": "docs/level_design/act_01/beat_sheet.csv",
                "candidate_scorecard_path": (
                    "docs/level_design/act_01/candidate_scorecard.md"
                ),
                "selected_candidate_id": "balanced",
                "selection_rationale": (
                    "The balanced candidate scored highest and passed viability gates."
                ),
            }
        )
        return manifest

    def add_ready_preview(
        self, manifest: Dict[str, Any], approved: bool = False
    ) -> None:
        selected = manifest["plan_evidence"]["selected_candidate_id"]
        digest = "a" * 64
        systems = [
            "traversal_geometry",
            "camera_and_visibility",
            "routes_and_rewards",
            "cell_pacing",
            "checkpoints_and_recovery",
            "world_landmarks",
            "grunt_encounters",
            "boss_encounter",
        ]
        manifest["design_preview"].update(
            {
                "authored": True,
                "status": "approved" if approved else "ready_for_review",
                "html_path": "docs/level_design/act_01/scene_preview.html",
                "data_path": "docs/level_design/act_01/scene_preview_data.json",
                "data_sha256": digest,
                "selected_candidate_id": selected,
                "covered_cell_ids": [
                    cell["id"] for cell in manifest["cells"]
                ],
                "simulated_systems": systems,
                "uses_measured_metrics": True,
                "user_approval": {
                    "approved": approved,
                    "approved_by": "user" if approved else "",
                    "approved_candidate_id": selected if approved else "",
                    "approved_data_sha256": digest if approved else "",
                    "evidence": (
                        "user_message: approved the exact HTML preview"
                        if approved
                        else ""
                    ),
                },
            }
        )

    def write_preview_artifacts(
        self,
        directory: Path,
        manifest: Dict[str, Any],
    ) -> tuple[Path, Path, str]:
        selected = manifest["plan_evidence"]["selected_candidate_id"]
        data = TOOL._build_preview_scaffold_data(
            manifest["act_id"],
            manifest["player_metrics"]["viewport_width"],
            manifest["player_metrics"]["viewport_height"],
        )
        data["title"] = "Measured preview fixture"
        data["revision"] = "test-01"
        data["selected_candidate_id"] = selected
        data["player"].update(
            {
                "width": 32.0,
                "height": 48.0,
                "run_speed": 240.0,
                "jump_height": 64.0,
                "jump_distance": 200.0,
                "attack_reach": 72.0,
            }
        )
        candidate = data["candidates"][0]
        candidate["id"] = selected
        candidate["label"] = "Balanced"
        candidate["world"]["width"] = max(
            cell["end_x"] for cell in manifest["cells"]
        )
        candidate["cells"] = [
            {
                "id": cell["id"],
                "start_x": cell["start_x"],
                "end_x": cell["end_x"],
                "purpose": cell["purpose"],
                "decision": cell["decision"],
                "stage": cell["teaching_stage"],
                "pressure": cell["pressure"],
                "story_beat": cell["environment_story_beat"],
                "landmark": cell["landmark"],
            }
            for cell in manifest["cells"]
        ]
        candidate["platforms"][0]["width"] = candidate["world"]["width"]
        candidate["enemies"] = [
            {
                "id": "shield_clerk",
                "x": 420.0,
                "y": 295.0,
                "activation_range": 96.0,
            }
        ]
        candidate["bosses"] = [
            {
                "id": "archive_binder",
                "x": 1040.0,
                "y": 295.0,
                "activation_range": 180.0,
            }
        ]

        data_bytes = (
            json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        ).encode("utf-8")
        digest = hashlib.sha256(data_bytes).hexdigest()
        data_path = directory / "scene_preview_data.json"
        html_path = directory / "scene_preview.html"
        data_path.write_bytes(data_bytes)
        html_path.write_text(
            TOOL._render_preview_document(data, digest),
            encoding="utf-8",
        )
        manifest["design_preview"].update(
            {
                "data_path": data_path.name,
                "html_path": html_path.name,
                "data_sha256": digest,
            }
        )
        approval = manifest["design_preview"]["user_approval"]
        if approval["approved"]:
            approval["approved_data_sha256"] = digest
        return data_path, html_path, digest

    def test_init_creates_scaffold_that_fails_until_authored(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "act-package"
            result = self.init_package(output)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in TOOL.SCAFFOLD_FILES:
                self.assertTrue((output / name).is_file(), name)

            report_path = output / "validation_report.md"
            validation = self.run_cli(
                "validate",
                "--manifest",
                str(output / "act_manifest.json"),
                "--phase",
                "plan",
                "--report",
                str(report_path),
            )
            self.assertEqual(validation.returncode, 1, validation.stdout)
            self.assertIn("Validation FAIL", validation.stdout)
            self.assertIn("plan.scaffold_incomplete", validation.stdout)
            self.assertIn("metrics.unmeasured", validation.stdout)
            self.assertTrue(report_path.is_file())
            self.assertTrue((output / "scene_preview_data.json").is_file())
            self.assertTrue((output / "scene_preview.html").is_file())
            self.assertIn(
                "HTML DESIGN GATE",
                (output / "scene_preview.html").read_text(encoding="utf-8"),
            )

    def test_init_refuses_overwrite_and_preserves_unknown_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "act-package"
            first = self.init_package(output)
            self.assertEqual(first.returncode, 0, first.stderr)
            unknown = output / "human-notes.md"
            unknown.write_text("keep me\n", encoding="utf-8")

            second = self.init_package(output)
            self.assertEqual(second.returncode, 2)
            self.assertIn("refusing to overwrite", second.stderr)
            self.assertEqual(unknown.read_text(encoding="utf-8"), "keep me\n")

            forced = self.run_cli(
                "init",
                "--output",
                str(output),
                "--act-id",
                "act_01_redesign",
                "--source-scene",
                "res://levels/act_01.tscn",
                "--redesign-scene",
                "res://levels/act_01_redesign_greybox.tscn",
                "--viewport-width",
                "640",
                "--viewport-height",
                "360",
                "--force",
            )
            self.assertEqual(forced.returncode, 0, forced.stderr)
            self.assertEqual(unknown.read_text(encoding="utf-8"), "keep me\n")

    def test_authored_unmeasured_plan_passes_with_warnings(self) -> None:
        manifest = TOOL.build_manifest(
            "act_01_redesign",
            "res://levels/act_01.tscn",
            "res://levels/act_01_redesign_greybox.tscn",
            640.0,
            360.0,
        )
        self.add_valid_design_context(manifest)
        manifest["plan_evidence"].update(
            {
                "authored": True,
                "audit_path": "current_act_audit.md",
                "context_path": "game_context.md",
                "beat_sheet_path": "beat_sheet.csv",
                "candidate_scorecard_path": "act_redesign_plan.md",
                "selected_candidate_id": "balanced",
                "selection_rationale": (
                    "The balanced candidate passed the weighted viability review."
                ),
            }
        )
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        errors = [finding for finding in findings if finding.severity == "error"]
        warnings = [finding for finding in findings if finding.severity == "warning"]
        self.assertEqual(errors, [])
        self.assertTrue(warnings)
        self.assertIn("metrics.unmeasured", {finding.code for finding in warnings})

    def test_unmeasured_candidate_score_cannot_claim_measured_status(self) -> None:
        manifest = TOOL.build_manifest(
            "act_01_redesign",
            "res://levels/act_01.tscn",
            "res://levels/act_01_redesign_greybox.tscn",
            640.0,
            360.0,
        )
        self.add_valid_design_context(manifest)
        manifest["plan_evidence"].update(
            {
                "authored": True,
                "score_status": "measured",
                "audit_path": "current_act_audit.md",
                "context_path": "game_context.md",
                "beat_sheet_path": "beat_sheet.csv",
                "candidate_scorecard_path": "act_redesign_plan.md",
                "selected_candidate_id": "balanced",
                "selection_rationale": (
                    "The balanced candidate passed provisional structural scoring."
                ),
            }
        )
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        self.assertIn(
            "plan.unmeasured_score_status",
            {finding.code for finding in findings},
        )

    def test_blind_overlong_and_narrow_main_jump_fail(self) -> None:
        manifest = self.measured_manifest()
        manifest["cells"][0]["threats"] = [
            "precision_landing",
            "off_axis_projectile",
            "moving_platform",
        ]
        manifest["cells"][0]["jumps"] = [
            {
                "id": "jump_01",
                "distance": 160.0,
                "classification": "normal",
                "landing_width": 40.0,
                "landing_visible": False,
                "main_route": True,
                "exception_rationale": "",
            }
        ]
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        codes = {finding.code for finding in findings}
        self.assertIn("jump.blind_main_route", codes)
        self.assertIn("jump.normal_limit", codes)
        self.assertIn("jump.landing_too_narrow", codes)
        self.assertIn("cell.threat_limit", codes)

    def test_teaching_regression_and_pressure_limit_fail(self) -> None:
        manifest = self.measured_manifest()
        first = manifest["cells"][0]
        first.update(
            {
                "primary_mechanic": "wall_jump",
                "teaching_stage": "show",
                "pressure": "high",
                "recovery_after": False,
            }
        )
        second = dict(first)
        second.update(
            {
                "id": "ACT-01-REDESIGN-CELL02",
                "order": 2,
                "purpose": "Test the wall jump in isolation.",
                "decision": "Choose an early or late wall release for different landings.",
                "teaching_stage": "test",
                "start_x": 640.0,
                "end_x": 1280.0,
                "checkpoint": False,
            }
        )
        third = dict(second)
        third.update(
            {
                "id": "ACT-01-REDESIGN-CELL03",
                "order": 3,
                "purpose": "Incorrectly show the same mechanic again.",
                "decision": "Choose between two visible approach walls.",
                "teaching_stage": "show",
                "start_x": 1280.0,
                "end_x": 1920.0,
            }
        )
        manifest["cells"] = [first, second, third]
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        codes = {finding.code for finding in findings}
        self.assertIn("mechanic.stage_regression", codes)
        self.assertIn("pressure.limit", codes)
        self.assertIn("pressure.exit_recovery", codes)

    def test_greybox_gate_requires_runtime_evidence(self) -> None:
        manifest = self.measured_manifest()
        self.add_ready_preview(manifest, approved=True)
        findings, _ = TOOL.validate_manifest_data(manifest, "greybox")
        codes = {finding.code for finding in findings}
        self.assertIn("evidence.gate_boolean", codes)
        self.assertIn("evidence.list_missing", codes)
        self.assertIn("evidence.string_missing", codes)
        self.assertIn("review.incomplete", codes)

    def test_valid_greybox_passes(self) -> None:
        manifest = self.measured_manifest()
        self.add_ready_preview(manifest, approved=True)
        manifest["phase"] = "greybox"
        manifest["validation_evidence"].update(
            {
                "runtime_load_passed": True,
                "main_route_passed": True,
                "test_commands": [
                    "./scripts/godot-headless.sh --path \"$PWD\" --script res://tests/act_01_greybox_contract.gd"
                ],
                "screenshots": [
                    "docs/level_design/act_01/screenshots/cell01.png"
                ],
                "movement_trace": (
                    "docs/level_design/act_01/traces/main_route.jsonl"
                ),
                "playtest_log": "docs/level_design/act_01/playtest_log.csv",
                "independent_review": {
                    "completed": True,
                    "p0_open": 0,
                    "p1_open": 0,
                },
            }
        )
        findings, _ = TOOL.validate_manifest_data(manifest)
        errors = [finding for finding in findings if finding.severity == "error"]
        self.assertEqual(errors, [], [finding.as_dict() for finding in findings])

    def test_preview_gate_passes_before_user_approval(self) -> None:
        manifest = self.measured_manifest()
        self.add_ready_preview(manifest, approved=False)
        findings, _ = TOOL.validate_manifest_data(manifest, "preview")
        errors = [finding for finding in findings if finding.severity == "error"]
        self.assertEqual(errors, [], [finding.as_dict() for finding in findings])

    def test_greybox_gate_requires_explicit_user_preview_approval(self) -> None:
        manifest = self.measured_manifest()
        self.add_ready_preview(manifest, approved=False)
        findings, _ = TOOL.validate_manifest_data(manifest, "greybox")
        self.assertIn(
            "preview.user_approval_required",
            {finding.code for finding in findings},
        )

    def test_greybox_gate_rejects_stale_preview_approval(self) -> None:
        manifest = self.measured_manifest()
        self.add_ready_preview(manifest, approved=True)
        manifest["design_preview"]["data_sha256"] = "b" * 64
        findings, _ = TOOL.validate_manifest_data(manifest, "greybox")
        self.assertIn(
            "preview.stale_approval",
            {finding.code for finding in findings},
        )

    def test_preview_command_generates_standalone_html_and_hash(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "act-package"
            initialized = self.init_package(output)
            self.assertEqual(initialized.returncode, 0, initialized.stderr)
            data_path = output / "scene_preview_data.json"
            data = json.loads(data_path.read_text(encoding="utf-8"))
            data["selected_candidate_id"] = data["candidates"][0]["id"]
            data["player"].update(
                {
                    "width": 32.0,
                    "height": 48.0,
                    "run_speed": 240.0,
                    "jump_height": 64.0,
                    "jump_distance": 180.0,
                    "attack_reach": 72.0,
                }
            )
            data_path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            html_path = output / "approved-preview.html"
            result = self.run_cli(
                "preview",
                "--data",
                str(data_path),
                "--output",
                str(html_path),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertRegex(result.stdout, r"Preview data SHA-256: [a-f0-9]{64}")
            html = html_path.read_text(encoding="utf-8")
            self.assertIn("HTML DESIGN GATE", html)
            self.assertNotIn(TOOL.PREVIEW_DATA_MARKER, html)
            self.assertNotIn(TOOL.PREVIEW_HASH_MARKER, html)
            self.assertIn(data["selected_candidate_id"], html)

    def test_cli_preview_gate_checks_current_preview_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            manifest = self.measured_manifest()
            self.add_ready_preview(manifest, approved=False)
            self.write_preview_artifacts(directory, manifest)
            manifest_path = directory / "act_manifest.json"
            manifest_path.write_text(
                json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            result = self.run_cli(
                "validate",
                "--manifest",
                str(manifest_path),
                "--phase",
                "preview",
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cli_greybox_rejects_changed_preview_file_after_approval(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            manifest = self.measured_manifest()
            self.add_ready_preview(manifest, approved=True)
            data_path, _, _ = self.write_preview_artifacts(directory, manifest)
            manifest_path = directory / "act_manifest.json"
            manifest_path.write_text(
                json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            data_path.write_bytes(data_path.read_bytes() + b"\n")
            result = self.run_cli(
                "validate",
                "--manifest",
                str(manifest_path),
                "--phase",
                "greybox",
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("preview.data_file_hash_mismatch", result.stdout)
            self.assertIn("preview.html_hash_mismatch", result.stdout)

    def test_source_and_redesign_scene_must_differ(self) -> None:
        manifest = self.measured_manifest()
        manifest["redesign_scene"] = manifest["source_scene"]
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        self.assertIn(
            "protection.scene_overwrite", {finding.code for finding in findings}
        )

    def test_legacy_schema_one_manifest_remains_readable(self) -> None:
        manifest = self.measured_manifest()
        manifest.pop("task_mode")
        manifest.pop("design_context")
        manifest.pop("design_preview")
        manifest["plan_evidence"].pop("context_path")
        for cell in manifest["cells"]:
            for key in (
                "environment_story_beat",
                "landmark",
                "enemy_roles",
                "boss_foreshadowing",
                "boss_encounter",
            ):
                cell.pop(key)
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        errors = [finding for finding in findings if finding.severity == "error"]
        self.assertEqual(errors, [], [finding.as_dict() for finding in findings])
        self.assertIn(
            "context.legacy_missing",
            {finding.code for finding in findings},
        )
        self.assertIn(
            "preview.legacy_missing",
            {finding.code for finding in findings},
        )
        greybox_findings, _ = TOOL.validate_manifest_data(
            manifest, "greybox"
        )
        self.assertIn(
            "preview.legacy_missing",
            {
                finding.code
                for finding in greybox_findings
                if finding.severity == "error"
            },
        )

    def test_generate_init_allows_no_source_scene(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "act-package"
            result = self.run_cli(
                "init",
                "--output",
                str(output),
                "--act-id",
                "moon_archive",
                "--mode",
                "generate",
                "--output-scene",
                "res://levels/moon_archive_greybox.tscn",
                "--viewport-width",
                "640",
                "--viewport-height",
                "360",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads(
                (output / "act_manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["task_mode"], "generate")
            self.assertEqual(manifest["source_scene"], "")
            self.assertEqual(
                manifest["redesign_scene"],
                "res://levels/moon_archive_greybox.tscn",
            )
            self.assertTrue((output / "game_context.md").is_file())
            self.assertTrue((output / "roster_boss_matrix.csv").is_file())

    def test_redesign_init_requires_source_scene(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            result = self.run_cli(
                "init",
                "--output",
                str(Path(temp_dir) / "act-package"),
                "--act-id",
                "act_01_redesign",
                "--output-scene",
                "res://levels/act_01_redesign_greybox.tscn",
                "--viewport-width",
                "640",
                "--viewport-height",
                "360",
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("source-scene is required", result.stderr)

    def test_authored_plan_requires_game_context(self) -> None:
        manifest = TOOL.build_manifest(
            "act_01_redesign",
            "res://levels/act_01.tscn",
            "res://levels/act_01_redesign_greybox.tscn",
            640.0,
            360.0,
        )
        manifest["plan_evidence"].update(
            {
                "authored": True,
                "audit_path": "current_act_audit.md",
                "context_path": "game_context.md",
                "beat_sheet_path": "beat_sheet.csv",
                "candidate_scorecard_path": "act_redesign_plan.md",
                "selected_candidate_id": "balanced",
                "selection_rationale": "Selected after source-backed scoring.",
            }
        )
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        codes = {finding.code for finding in findings}
        self.assertIn("context.background_missing", codes)
        self.assertIn("context.grunt_roster_missing", codes)
        self.assertIn("context.inspirations_missing", codes)

    def test_context_must_link_grunts_and_boss_to_cells(self) -> None:
        manifest = self.measured_manifest()
        manifest["cells"][0]["enemy_roles"] = ["unknown_grunt"]
        manifest["cells"][0]["boss_foreshadowing"] = []
        for cell in manifest["cells"]:
            cell["boss_encounter"] = False
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        codes = {finding.code for finding in findings}
        self.assertIn("cell.enemy_role_unknown", codes)
        self.assertIn("context.grunt_unused", codes)
        self.assertIn("context.boss_foreshadowing_missing", codes)
        self.assertIn("context.boss_encounter_missing", codes)

    def test_boss_foreshadowing_must_precede_boss_cell(self) -> None:
        manifest = self.measured_manifest()
        manifest["cells"][0]["boss_foreshadowing"] = []
        manifest["cells"][1]["boss_foreshadowing"] = ["sweep_warning"]
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        self.assertIn(
            "context.boss_foreshadowing_late",
            {finding.code for finding in findings},
        )

    def test_classic_inspiration_cannot_copy_specific_expression(self) -> None:
        manifest = self.measured_manifest()
        manifest["design_context"]["classic_inspirations"][0][
            "copies_specific_expression"
        ] = True
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        self.assertIn(
            "context.inspiration_copy",
            {finding.code for finding in findings},
        )

    def test_documented_manifest_example_is_a_valid_plan(self) -> None:
        contract = (
            SKILL_ROOT / "references" / "artifact-contract.md"
        ).read_text(encoding="utf-8")
        match = re.search(r"```json\n(.*?)\n```", contract, re.DOTALL)
        self.assertIsNotNone(match)
        manifest = json.loads(match.group(1))
        findings, _ = TOOL.validate_manifest_data(manifest, "plan")
        errors = [finding for finding in findings if finding.severity == "error"]
        self.assertEqual(errors, [], [finding.as_dict() for finding in findings])

    def test_strict_mode_fails_on_pending_measurement_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "act-package"
            initialized = self.init_package(output)
            self.assertEqual(initialized.returncode, 0, initialized.stderr)
            manifest_path = output / "act_manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.add_valid_design_context(manifest)
            manifest["plan_evidence"].update(
                {
                    "authored": True,
                    "audit_path": "current_act_audit.md",
                    "context_path": "game_context.md",
                    "beat_sheet_path": "beat_sheet.csv",
                    "candidate_scorecard_path": "act_redesign_plan.md",
                    "selected_candidate_id": "balanced",
                    "selection_rationale": (
                        "The balanced candidate passed the weighted viability review."
                    ),
                }
            )
            manifest_path.write_text(
                json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            result = self.run_cli(
                "validate",
                "--manifest",
                str(manifest_path),
                "--strict",
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("metrics.unmeasured", result.stdout)


if __name__ == "__main__":
    unittest.main()
