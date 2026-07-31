#!/usr/bin/env python3
"""Scaffold and validate evidence-backed 2D ACT level-design packages."""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple


SCHEMA_VERSION = 1
PREVIEW_SCHEMA_VERSION = 1
VALID_PHASES = ("plan", "preview", "greybox", "dressed")
VALID_TASK_MODES = ("generate", "redesign")
VALID_STAGES = ("show", "test", "combine", "vary", "exam", "recovery")
VALID_PRESSURES = ("low", "medium", "high")
VALID_JUMP_CLASSES = ("normal", "hard", "optional")
VALID_PREVIEW_STATUSES = (
    "not_ready",
    "ready_for_review",
    "changes_requested",
    "approved",
)
BASE_PREVIEW_SYSTEMS = {
    "traversal_geometry",
    "camera_and_visibility",
    "routes_and_rewards",
    "cell_pacing",
    "checkpoints_and_recovery",
    "world_landmarks",
}
STAGE_ORDER = {
    "show": 0,
    "test": 1,
    "combine": 2,
    "vary": 3,
    "exam": 4,
}
ACT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
STABLE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
GENERIC_DECISIONS = (
    "walk right",
    "move right",
    "kill all enemies",
    "go right and kill",
    "一直向右走",
    "向右走把怪打死",
    "把所有敌人消灭",
)
SCAFFOLD_FILES = (
    "act_manifest.json",
    "act_redesign_plan.md",
    "act_validation_rules.md",
    "beat_sheet.csv",
    "candidate_scorecard.md",
    "combat_spacing_metrics.md",
    "current_act_audit.md",
    "game_context.md",
    "jump_envelope.csv",
    "player_movement_metrics.md",
    "playtest_log.csv",
    "roster_boss_matrix.csv",
    "scene_preview_data.json",
    "scene_preview.html",
)
PREVIEW_TEMPLATE_PATH = (
    Path(__file__).resolve().parents[1] / "assets" / "html-preview-template.html"
)
PREVIEW_DATA_MARKER = "__ACT_PREVIEW_DATA_JSON__"
PREVIEW_HASH_MARKER = "__ACT_PREVIEW_DATA_SHA256__"
PREVIEW_SPRITE_MARKER = "__ACT_PREVIEW_PLAYER_SPRITE_DATA_URI__"
MAX_PREVIEW_SPRITE_BYTES = 5 * 1024 * 1024
DEFAULT_REVIEW_CHECKS = (
    {
        "id": "route_readability",
        "label": "入口、主路线、可选路线与出口在行动前可读",
    },
    {
        "id": "spatial_identity",
        "label": "空间骨架、地标和场景语义形成独立身份",
    },
    {
        "id": "encounter_decision",
        "label": "杂兵、危险与地形共同产生真实玩家决策",
    },
    {
        "id": "camera_fairness",
        "label": "镜头在不可撤销动作前展示落点与关键威胁",
    },
    {
        "id": "pacing_recovery",
        "label": "教学、压力、恢复、检查点和高潮节奏成立",
    },
    {
        "id": "ability_truth",
        "label": "所有教学与应对都来自当前游戏真实能力",
    },
)


class ToolError(Exception):
    """Expected CLI, filesystem, or input failure."""


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    location: str
    message: str

    def as_dict(self) -> Dict[str, str]:
        return {
            "severity": self.severity,
            "code": self.code,
            "location": self.location,
            "message": self.message,
        }


class ManifestValidator:
    """Validate the portable ACT design manifest."""

    def __init__(self, phase_override: Optional[str] = None) -> None:
        self.phase_override = phase_override
        self.findings: List[Finding] = []
        self.phase = "plan"
        self.task_mode = "redesign"
        self.legacy_manifest = False
        self.normal_jump_limit: Optional[float] = None
        self.hard_jump_limit: Optional[float] = None
        self.min_landing_width: Optional[float] = None
        self.preview_status = "missing"
        self.preview_approved = False

    def add(self, severity: str, code: str, location: str, message: str) -> None:
        self.findings.append(Finding(severity, code, location, message))

    def validate(self, manifest: Any) -> List[Finding]:
        if not isinstance(manifest, dict):
            self.add("error", "manifest.type", "$", "Manifest root must be a JSON object.")
            return self.findings

        self._validate_schema_and_identity(manifest)
        self._validate_plan_evidence(manifest)
        context = self._validate_design_context(manifest)
        self._validate_recipe_and_originality(manifest)
        metrics = self._validate_metrics(manifest)
        thresholds = self._validate_thresholds(manifest)
        self._calculate_limits(metrics, thresholds)
        cell_ids, checkpoint_cells = self._validate_cells(
            manifest, metrics, thresholds, context
        )
        self._validate_design_preview(manifest, context, cell_ids)
        self._validate_checkpoints(manifest, cell_ids, checkpoint_cells)
        self._validate_evidence(manifest, metrics)
        return self.findings

    def _validate_schema_and_identity(self, manifest: Dict[str, Any]) -> None:
        schema = manifest.get("schema_version")
        if schema != SCHEMA_VERSION:
            self.add(
                "error",
                "schema.version",
                "$.schema_version",
                "Expected schema_version %d; received %r." % (SCHEMA_VERSION, schema),
            )

        manifest_phase = manifest.get("phase", "plan")
        self.phase = self.phase_override or manifest_phase
        if self.phase not in VALID_PHASES:
            self.add(
                "error",
                "phase.invalid",
                "$.phase",
                "Phase must be one of: %s." % ", ".join(VALID_PHASES),
            )
            self.phase = "plan"
        if (
            self.phase_override is None
            and manifest_phase is not None
            and manifest_phase not in VALID_PHASES
        ):
            self.add(
                "error",
                "phase.manifest_invalid",
                "$.phase",
                "Manifest phase is invalid even though validation fell back to plan.",
            )

        act_id = manifest.get("act_id")
        if not isinstance(act_id, str) or not ACT_ID_RE.fullmatch(act_id):
            self.add(
                "error",
                "identity.act_id",
                "$.act_id",
                "act_id must use lowercase letters, digits, dots, underscores, or hyphens.",
            )

        self.legacy_manifest = "task_mode" not in manifest
        task_mode = manifest.get("task_mode", "redesign")
        if task_mode not in VALID_TASK_MODES:
            self.add(
                "error",
                "identity.task_mode",
                "$.task_mode",
                "task_mode must be one of: %s." % ", ".join(VALID_TASK_MODES),
            )
            task_mode = "redesign"
        self.task_mode = str(task_mode)

        source_scene = manifest.get("source_scene", "")
        redesign_scene = manifest.get("redesign_scene")
        if not isinstance(source_scene, str):
            self.add(
                "error",
                "identity.scene_type",
                "$.source_scene",
                "source_scene must be a string.",
            )
        elif self.task_mode == "redesign" and not source_scene.strip():
            self.add(
                "error",
                "identity.scene_missing",
                "$.source_scene",
                "source_scene is required in redesign mode.",
            )
        elif source_scene.strip() and not source_scene.startswith("res://"):
            self.add(
                "warning",
                "identity.scene_non_resource_path",
                "$.source_scene",
                "source_scene normally starts with res://; verify project intent.",
            )

        if not isinstance(redesign_scene, str) or not redesign_scene.strip():
            self.add(
                "error",
                "identity.scene_missing",
                "$.redesign_scene",
                "redesign_scene must be a nonempty Godot resource path.",
            )
        elif not redesign_scene.startswith("res://"):
            self.add(
                "warning",
                "identity.scene_non_resource_path",
                "$.redesign_scene",
                "redesign_scene normally starts with res://; verify project intent.",
            )
        if (
            isinstance(source_scene, str)
            and isinstance(redesign_scene, str)
            and source_scene.strip()
            and source_scene == redesign_scene
        ):
            self.add(
                "error",
                "protection.scene_overwrite",
                "$.redesign_scene",
                "The generated/redesign scene must differ from source_scene.",
            )

        known = manifest.get("known_mechanics", [])
        if not isinstance(known, list) or any(
            not isinstance(item, str) or not item.strip() for item in known
        ):
            self.add(
                "error",
                "mechanics.known_type",
                "$.known_mechanics",
                "known_mechanics must be a list of nonempty strings.",
            )

    def _validate_design_context(
        self, manifest: Dict[str, Any]
    ) -> Dict[str, Any]:
        authored = manifest.get("plan_evidence", {}).get("authored") is True
        context = manifest.get("design_context")
        if context is None and self.legacy_manifest:
            self.add(
                "warning",
                "context.legacy_missing",
                "$.design_context",
                (
                    "Legacy schema-1 manifest has no design_context. Add background, "
                    "player verbs, grunt roster, Boss, and classic-inspiration inputs "
                    "before the next authored revision."
                ),
            )
            return {
                "enforced": False,
                "authored": authored,
                "grunt_ids": set(),
                "boss_required": False,
                "boss_foreshadowing": set(),
            }
        if not isinstance(context, dict):
            self.add(
                "error",
                "context.type",
                "$.design_context",
                "design_context must be an object.",
            )
            return {
                "enforced": True,
                "authored": authored,
                "grunt_ids": set(),
                "boss_required": False,
                "boss_foreshadowing": set(),
            }

        background = context.get("background")
        if not isinstance(background, dict):
            self.add(
                "error",
                "context.background_type",
                "$.design_context.background",
                "background must be an object.",
            )
        else:
            self._validate_context_string_list(
                background,
                "source_paths",
                "$.design_context.background.source_paths",
                authored,
            )
            for key in ("summary", "act_purpose"):
                value = background.get(key)
                if not isinstance(value, str):
                    self.add(
                        "error",
                        "context.background_string",
                        "$.design_context.background.%s" % key,
                        "%s must be a string." % key,
                    )
                elif authored and not value.strip():
                    self.add(
                        "error",
                        "context.background_missing",
                        "$.design_context.background.%s" % key,
                        "%s is required for an authored plan." % key,
                    )
            for key in ("location_progression", "landmarks"):
                self._validate_context_string_list(
                    background,
                    key,
                    "$.design_context.background.%s" % key,
                    authored,
                )

        self._validate_context_string_list(
            context,
            "player_verbs",
            "$.design_context.player_verbs",
            authored,
        )

        grunt_ids: Set[str] = set()
        grunts = context.get("grunt_roster")
        no_grunt_rationale = context.get("no_grunt_rationale")
        if not isinstance(no_grunt_rationale, str):
            self.add(
                "error",
                "context.no_grunt_rationale_type",
                "$.design_context.no_grunt_rationale",
                "no_grunt_rationale must be a string.",
            )
            no_grunt_rationale = ""
        if not isinstance(grunts, list):
            self.add(
                "error",
                "context.grunt_roster_type",
                "$.design_context.grunt_roster",
                "grunt_roster must be a list.",
            )
            grunts = []
        elif authored and not grunts and not no_grunt_rationale.strip():
            self.add(
                "error",
                "context.grunt_roster_missing",
                "$.design_context.grunt_roster",
                (
                    "An authored plan needs selected grunt roles, or an explicit "
                    "no_grunt_rationale for a deliberately grunt-free ACT."
                ),
            )
        for index, grunt in enumerate(grunts):
            location = "$.design_context.grunt_roster[%d]" % index
            if not isinstance(grunt, dict):
                self.add(
                    "error",
                    "context.grunt_type",
                    location,
                    "Each grunt roster entry must be an object.",
                )
                continue
            grunt_id = grunt.get("id")
            if not isinstance(grunt_id, str) or not STABLE_ID_RE.fullmatch(grunt_id):
                self.add(
                    "error",
                    "context.grunt_id",
                    location + ".id",
                    "Grunt ID must be a stable ASCII identifier.",
                )
            elif grunt_id in grunt_ids:
                self.add(
                    "error",
                    "context.grunt_id_duplicate",
                    location + ".id",
                    "Duplicate grunt ID: %s." % grunt_id,
                )
            else:
                grunt_ids.add(grunt_id)
            self._validate_context_string_list(
                grunt,
                "source_paths",
                location + ".source_paths",
                authored,
            )
            for key in (
                "role",
                "locomotion",
                "attack_pattern",
                "telegraph",
                "counterplay",
                "terrain_synergy",
            ):
                value = grunt.get(key)
                if not isinstance(value, str):
                    self.add(
                        "error",
                        "context.grunt_string",
                        location + "." + key,
                        "%s must be a string." % key,
                    )
                elif authored and not value.strip():
                    self.add(
                        "error",
                        "context.grunt_missing",
                        location + "." + key,
                        "%s is required for an authored roster entry." % key,
                    )

        boss_required = False
        boss_foreshadowing: Set[str] = set()
        boss = context.get("boss")
        if not isinstance(boss, dict):
            self.add(
                "error",
                "context.boss_type",
                "$.design_context.boss",
                "boss must be an object.",
            )
        else:
            required = boss.get("required")
            if not isinstance(required, bool):
                self.add(
                    "error",
                    "context.boss_required_type",
                    "$.design_context.boss.required",
                    "required must be a boolean.",
                )
            else:
                boss_required = required
            rationale = boss.get("not_required_rationale")
            if not isinstance(rationale, str):
                self.add(
                    "error",
                    "context.boss_rationale_type",
                    "$.design_context.boss.not_required_rationale",
                    "not_required_rationale must be a string.",
                )
                rationale = ""
            boss_id = boss.get("id")
            if not isinstance(boss_id, str):
                self.add(
                    "error",
                    "context.boss_id_type",
                    "$.design_context.boss.id",
                    "Boss ID must be a string.",
                )
            elif authored and boss_required and not STABLE_ID_RE.fullmatch(boss_id):
                self.add(
                    "error",
                    "context.boss_id",
                    "$.design_context.boss.id",
                    "A required Boss needs a stable ASCII identifier.",
                )
            if authored and not boss_required and not rationale.strip():
                self.add(
                    "error",
                    "context.boss_rationale_missing",
                    "$.design_context.boss.not_required_rationale",
                    "A Boss-free ACT requires a rationale.",
                )
            for key in (
                "source_paths",
                "phases",
                "mechanics",
                "arena_requirements",
                "foreshadowing_requirements",
            ):
                values = self._validate_context_string_list(
                    boss,
                    key,
                    "$.design_context.boss.%s" % key,
                    authored and boss_required,
                )
                if key == "foreshadowing_requirements":
                    boss_foreshadowing = set(values)

        inspirations = context.get("classic_inspirations")
        if not isinstance(inspirations, list):
            self.add(
                "error",
                "context.inspirations_type",
                "$.design_context.classic_inspirations",
                "classic_inspirations must be a list.",
            )
            inspirations = []
        elif authored and not inspirations:
            self.add(
                "error",
                "context.inspirations_missing",
                "$.design_context.classic_inspirations",
                "Record at least one classic source and the abstract principles extracted.",
            )
        for index, inspiration in enumerate(inspirations):
            location = "$.design_context.classic_inspirations[%d]" % index
            if not isinstance(inspiration, dict):
                self.add(
                    "error",
                    "context.inspiration_type",
                    location,
                    "Each classic inspiration must be an object.",
                )
                continue
            source = inspiration.get("source")
            if not isinstance(source, str):
                self.add(
                    "error",
                    "context.inspiration_source_type",
                    location + ".source",
                    "source must be a string.",
                )
            elif authored and not source.strip():
                self.add(
                    "error",
                    "context.inspiration_source_missing",
                    location + ".source",
                    "source is required for an authored inspiration entry.",
                )
            self._validate_context_string_list(
                inspiration,
                "abstract_principles",
                location + ".abstract_principles",
                authored,
            )
            copied = inspiration.get("copies_specific_expression")
            if not isinstance(copied, bool):
                self.add(
                    "error",
                    "context.inspiration_copy_type",
                    location + ".copies_specific_expression",
                    "copies_specific_expression must be a boolean.",
                )
            elif copied:
                self.add(
                    "error",
                    "context.inspiration_copy",
                    location + ".copies_specific_expression",
                    "Classic sources may contribute only abstract design grammar.",
                )

        return {
            "enforced": True,
            "authored": authored,
            "grunt_ids": grunt_ids,
            "boss_required": boss_required,
            "boss_foreshadowing": boss_foreshadowing,
        }

    def _validate_context_string_list(
        self,
        container: Dict[str, Any],
        key: str,
        location: str,
        required: bool,
    ) -> List[str]:
        value = container.get(key)
        if not isinstance(value, list) or any(
            not isinstance(item, str) or not item.strip() for item in value
        ):
            self.add(
                "error",
                "context.string_list",
                location,
                "%s must be a list of nonempty strings." % key,
            )
            return []
        if required and not value:
            self.add(
                "error",
                "context.list_missing",
                location,
                "%s is required for an authored plan." % key,
            )
        return [str(item) for item in value]

    def _validate_recipe_and_originality(self, manifest: Dict[str, Any]) -> None:
        recipe = manifest.get("design_recipe")
        if not isinstance(recipe, dict):
            self.add(
                "error",
                "recipe.type",
                "$.design_recipe",
                "design_recipe must be an object of numeric weights.",
            )
        else:
            expected = (
                "teaching_clarity",
                "spatial_layering",
                "forward_pressure",
            )
            values: List[float] = []
            for key in expected:
                value = recipe.get(key)
                if not _is_number(value) or float(value) < 0.0:
                    self.add(
                        "error",
                        "recipe.weight",
                        "$.design_recipe.%s" % key,
                        "%s must be a nonnegative number." % key,
                    )
                else:
                    values.append(float(value))
            if len(values) == len(expected) and abs(sum(values) - 1.0) > 0.001:
                self.add(
                    "error",
                    "recipe.sum",
                    "$.design_recipe",
                    "Design-recipe weights must sum to 1.0; received %.6f."
                    % sum(values),
                )

        originality = manifest.get("originality")
        if not isinstance(originality, dict):
            self.add(
                "error",
                "originality.type",
                "$.originality",
                "originality must be an object.",
            )
            return
        copies_layout = originality.get("copies_specific_layout")
        if not isinstance(copies_layout, bool):
            self.add(
                "error",
                "originality.flag_type",
                "$.originality.copies_specific_layout",
                "copies_specific_layout must be a boolean.",
            )
        elif copies_layout:
            self.add(
                "error",
                "originality.layout_copy",
                "$.originality.copies_specific_layout",
                "Recognizable reference-game layouts are outside this Skill's originality boundary.",
            )
        notes = originality.get("notes")
        if not isinstance(notes, str) or not notes.strip():
            self.add(
                "warning",
                "originality.notes_missing",
                "$.originality.notes",
                "Record how the redesign uses abstract principles without copying expression.",
            )

    def _validate_metrics(self, manifest: Dict[str, Any]) -> Dict[str, Any]:
        metrics = manifest.get("player_metrics")
        if not isinstance(metrics, dict):
            self.add(
                "error",
                "metrics.type",
                "$.player_metrics",
                "player_metrics must be an object.",
            )
            return {}

        measured = metrics.get("measured")
        if not isinstance(measured, bool):
            self.add(
                "error",
                "metrics.measured_type",
                "$.player_metrics.measured",
                "measured must be a boolean.",
            )
            measured = False
        elif not measured:
            severity = "warning" if self.phase == "plan" else "error"
            self.add(
                severity,
                "metrics.unmeasured",
                "$.player_metrics.measured",
                (
                    "Active-runtime movement metrics remain pending; the plan can be "
                    "authored, but geometry and playability gates cannot pass."
                    if self.phase == "plan"
                    else "Active-runtime movement metrics are required for the %s gate."
                    % self.phase
                ),
            )

        sources = metrics.get("measurement_sources")
        if not isinstance(sources, list) or any(
            not isinstance(item, str) or not item.strip() for item in sources
        ):
            self.add(
                "error",
                "metrics.sources_type",
                "$.player_metrics.measurement_sources",
                "measurement_sources must be a list of nonempty strings.",
            )
        elif measured and not sources:
            self.add(
                "error",
                "metrics.sources_missing",
                "$.player_metrics.measurement_sources",
                "Measured metrics require at least one trace or test source.",
            )
        elif self.phase in ("preview", "greybox", "dressed") and not sources:
            self.add(
                "error",
                "metrics.sources_gate",
                "$.player_metrics.measurement_sources",
                "The %s gate requires measurement evidence." % self.phase,
            )

        required_positive = (
            "collider_width",
            "collider_height",
            "run_speed",
            "max_run_jump_distance",
            "max_jump_height",
            "attack_reach",
            "viewport_width",
            "viewport_height",
        )
        for key in required_positive:
            value = metrics.get(key)
            location = "$.player_metrics.%s" % key
            if not _is_number(value):
                self.add(
                    "error",
                    "metrics.number",
                    location,
                    "%s must be numeric." % key,
                )
                continue
            numeric = float(value)
            if numeric < 0.0:
                self.add(
                    "error",
                    "metrics.negative",
                    location,
                    "%s cannot be negative." % key,
                )
            elif numeric == 0.0:
                if self.phase == "plan" and not measured:
                    self.add(
                        "warning",
                        "metrics.pending_value",
                        location,
                        (
                            "%s is pending active-runtime measurement; do not use "
                            "this scaffold value to author geometry."
                        )
                        % key,
                    )
                else:
                    self.add(
                        "error",
                        "metrics.zero",
                        location,
                        "%s must be greater than zero for this gate." % key,
                    )
        return metrics

    def _validate_plan_evidence(self, manifest: Dict[str, Any]) -> None:
        evidence = manifest.get("plan_evidence")
        if not isinstance(evidence, dict):
            self.add(
                "error",
                "plan.evidence_type",
                "$.plan_evidence",
                "plan_evidence must be an object.",
            )
            return
        authored = evidence.get("authored")
        if not isinstance(authored, bool):
            self.add(
                "error",
                "plan.authored_type",
                "$.plan_evidence.authored",
                "authored must be a boolean.",
            )
            authored = False
        elif not authored:
            self.add(
                "error",
                "plan.scaffold_incomplete",
                "$.plan_evidence.authored",
                (
                    "The generated scaffold is not an authored plan. Complete the "
                    "game-context synthesis, source audit when applicable, candidate "
                    "scoring, selection, and beat sheet before setting authored=true."
                ),
            )

        required_strings = [
            "beat_sheet_path",
            "candidate_scorecard_path",
            "selected_candidate_id",
            "selection_rationale",
        ]
        if self.legacy_manifest or self.task_mode == "redesign":
            required_strings.append("audit_path")
        if not self.legacy_manifest:
            required_strings.append("context_path")
        typed_strings = set(required_strings)
        typed_strings.add("audit_path")
        if not self.legacy_manifest or "context_path" in evidence:
            typed_strings.add("context_path")
        for key in sorted(typed_strings):
            value = evidence.get(key)
            if not isinstance(value, str):
                self.add(
                    "error",
                    "plan.evidence_string",
                    "$.plan_evidence.%s" % key,
                    "%s must be a string." % key,
                )
            elif authored and key in required_strings and not value.strip():
                self.add(
                    "error",
                    "plan.evidence_missing",
                    "$.plan_evidence.%s" % key,
                    "%s is required for an authored plan." % key,
                )
        score_status = evidence.get("score_status")
        if score_status not in ("provisional", "measured"):
            self.add(
                "error",
                "plan.score_status",
                "$.plan_evidence.score_status",
                'score_status must be "provisional" or "measured".',
            )
        measured = manifest.get("player_metrics", {}).get("measured")
        if authored and measured is not True and score_status != "provisional":
            self.add(
                "error",
                "plan.unmeasured_score_status",
                "$.plan_evidence.score_status",
                "Candidate scoring must remain provisional until active-runtime metrics exist.",
            )
        if (
            authored
            and self.phase in ("preview", "greybox", "dressed")
            and score_status != "measured"
        ):
            self.add(
                "error",
                "plan.measured_score_required",
                "$.plan_evidence.score_status",
                "The %s gate requires candidate scoring refreshed against measured metrics."
                % self.phase,
            )

    def _validate_thresholds(self, manifest: Dict[str, Any]) -> Dict[str, Any]:
        thresholds = manifest.get("thresholds")
        if not isinstance(thresholds, dict):
            self.add(
                "error",
                "thresholds.type",
                "$.thresholds",
                "thresholds must be an object.",
            )
            return {}

        normal = _positive_float(
            thresholds.get("normal_jump_ratio"),
            self,
            "$.thresholds.normal_jump_ratio",
        )
        hard = _positive_float(
            thresholds.get("hard_jump_ratio"),
            self,
            "$.thresholds.hard_jump_ratio",
        )
        landing = _positive_float(
            thresholds.get("min_landing_width_ratio"),
            self,
            "$.thresholds.min_landing_width_ratio",
        )
        if normal is not None and normal > 1.0:
            self.add(
                "error",
                "thresholds.normal_ratio",
                "$.thresholds.normal_jump_ratio",
                "normal_jump_ratio cannot exceed 1.0.",
            )
        if hard is not None and hard > 1.0:
            self.add(
                "error",
                "thresholds.hard_ratio",
                "$.thresholds.hard_jump_ratio",
                "hard_jump_ratio cannot exceed 1.0.",
            )
        if normal is not None and hard is not None and normal >= hard:
            self.add(
                "error",
                "thresholds.jump_order",
                "$.thresholds",
                "normal_jump_ratio must be lower than hard_jump_ratio.",
            )
        if landing is not None and landing < 1.0:
            self.add(
                "warning",
                "thresholds.narrow_default",
                "$.thresholds.min_landing_width_ratio",
                "A landing-width ratio below 1.0 is unusually narrow.",
            )

        for key in (
            "max_concurrent_threats",
            "max_consecutive_high_pressure_cells",
        ):
            value = thresholds.get(key)
            if not _is_int(value) or int(value) < 1:
                self.add(
                    "error",
                    "thresholds.integer",
                    "$.thresholds.%s" % key,
                    "%s must be an integer of at least 1." % key,
                )
        return thresholds

    def _calculate_limits(
        self, metrics: Dict[str, Any], thresholds: Dict[str, Any]
    ) -> None:
        max_jump = _numeric_or_none(metrics.get("max_run_jump_distance"))
        collider_width = _numeric_or_none(metrics.get("collider_width"))
        normal_ratio = _numeric_or_none(thresholds.get("normal_jump_ratio"))
        hard_ratio = _numeric_or_none(thresholds.get("hard_jump_ratio"))
        landing_ratio = _numeric_or_none(
            thresholds.get("min_landing_width_ratio")
        )
        if max_jump is not None and max_jump > 0.0 and normal_ratio is not None:
            self.normal_jump_limit = max_jump * normal_ratio
        if max_jump is not None and max_jump > 0.0 and hard_ratio is not None:
            self.hard_jump_limit = max_jump * hard_ratio
        if (
            collider_width is not None
            and collider_width > 0.0
            and landing_ratio is not None
        ):
            self.min_landing_width = collider_width * landing_ratio

    def _validate_cells(
        self,
        manifest: Dict[str, Any],
        metrics: Dict[str, Any],
        thresholds: Dict[str, Any],
        context: Dict[str, Any],
    ) -> Tuple[Set[str], Set[str]]:
        cells = manifest.get("cells")
        if not isinstance(cells, list) or not cells:
            self.add(
                "error",
                "cells.missing",
                "$.cells",
                "cells must be a nonempty list.",
            )
            return set(), set()

        known_raw = manifest.get("known_mechanics", [])
        known_mechanics = (
            {str(item) for item in known_raw} if isinstance(known_raw, list) else set()
        )
        max_threats = thresholds.get("max_concurrent_threats")
        if not _is_int(max_threats):
            max_threats = None
        max_high = thresholds.get("max_consecutive_high_pressure_cells")
        if not _is_int(max_high):
            max_high = None
        viewport_width = _numeric_or_none(metrics.get("viewport_width"))

        seen_ids: Set[str] = set()
        seen_orders: Set[int] = set()
        checkpoint_cells: Set[str] = set()
        jump_ids: Set[str] = set()
        normalized: List[Tuple[int, Dict[str, Any], int]] = []
        used_grunt_ids: Set[str] = set()
        used_boss_foreshadowing: Set[str] = set()
        boss_encounter_count = 0
        boss_encounter_orders: List[int] = []
        foreshadow_first_order: Dict[str, int] = {}
        context_enforced = context.get("enforced") is True
        authored = context.get("authored") is True
        grunt_ids = set(context.get("grunt_ids", set()))

        for index, raw_cell in enumerate(cells):
            location = "$.cells[%d]" % index
            if not isinstance(raw_cell, dict):
                self.add(
                    "error",
                    "cell.type",
                    location,
                    "Each cell must be an object.",
                )
                continue
            cell = raw_cell
            cell_id = cell.get("id")
            if not isinstance(cell_id, str) or not STABLE_ID_RE.fullmatch(cell_id):
                self.add(
                    "error",
                    "cell.id",
                    location + ".id",
                    "Cell ID must be a nonempty stable ASCII identifier.",
                )
                cell_id = ""
            elif cell_id in seen_ids:
                self.add(
                    "error",
                    "cell.id_duplicate",
                    location + ".id",
                    "Duplicate cell ID: %s." % cell_id,
                )
            else:
                seen_ids.add(cell_id)

            order = cell.get("order")
            if not _is_int(order) or int(order) < 1:
                self.add(
                    "error",
                    "cell.order",
                    location + ".order",
                    "Cell order must be a positive integer.",
                )
                order_value = index + 1
            else:
                order_value = int(order)
                if order_value in seen_orders:
                    self.add(
                        "error",
                        "cell.order_duplicate",
                        location + ".order",
                        "Duplicate cell order: %d." % order_value,
                    )
                seen_orders.add(order_value)

            for key in ("purpose", "decision", "primary_mechanic", "exit_cue"):
                value = cell.get(key)
                if not isinstance(value, str) or not value.strip():
                    self.add(
                        "error",
                        "cell.text",
                        location + "." + key,
                        "%s must be a nonempty string." % key,
                    )
            decision = cell.get("decision")
            if isinstance(decision, str):
                lowered = " ".join(decision.lower().split())
                if any(phrase in lowered for phrase in GENERIC_DECISIONS):
                    self.add(
                        "warning",
                        "cell.generic_decision",
                        location + ".decision",
                        "Decision appears to be generic traversal/combat rather than a tradeoff.",
                    )

            stage = cell.get("teaching_stage")
            if stage not in VALID_STAGES:
                self.add(
                    "error",
                    "cell.stage",
                    location + ".teaching_stage",
                    "teaching_stage must be one of: %s."
                    % ", ".join(VALID_STAGES),
                )
            primary = cell.get("primary_mechanic")
            if primary == "none" and stage != "recovery":
                self.add(
                    "error",
                    "cell.none_mechanic_stage",
                    location + ".teaching_stage",
                    'primary_mechanic "none" requires teaching_stage "recovery".',
                )
            supporting = cell.get("supporting_mechanics", [])
            if not isinstance(supporting, list) or any(
                not isinstance(item, str) or not item.strip() for item in supporting
            ):
                self.add(
                    "error",
                    "cell.supporting_mechanics",
                    location + ".supporting_mechanics",
                    "supporting_mechanics must be a list of nonempty strings.",
                )

            story_beat = cell.get("environment_story_beat", "")
            if not isinstance(story_beat, str):
                self.add(
                    "error",
                    "cell.story_beat_type",
                    location + ".environment_story_beat",
                    "environment_story_beat must be a string.",
                )
            elif context_enforced and authored and not story_beat.strip():
                self.add(
                    "error",
                    "cell.story_beat_missing",
                    location + ".environment_story_beat",
                    "Every authored cell must connect gameplay to the target game's world.",
                )
            landmark = cell.get("landmark", "")
            if not isinstance(landmark, str):
                self.add(
                    "error",
                    "cell.landmark_type",
                    location + ".landmark",
                    "landmark must be a string.",
                )
            enemy_roles = cell.get("enemy_roles", [])
            if not isinstance(enemy_roles, list) or any(
                not isinstance(item, str) or not item.strip() for item in enemy_roles
            ):
                self.add(
                    "error",
                    "cell.enemy_roles_type",
                    location + ".enemy_roles",
                    "enemy_roles must be a list of grunt IDs.",
                )
            else:
                used_grunt_ids.update(enemy_roles)
                for grunt_id in enemy_roles:
                    if context_enforced and grunt_id not in grunt_ids:
                        self.add(
                            "error",
                            "cell.enemy_role_unknown",
                            location + ".enemy_roles",
                            "Unknown grunt ID %r." % grunt_id,
                        )
            foreshadowing = cell.get("boss_foreshadowing", [])
            if not isinstance(foreshadowing, list) or any(
                not isinstance(item, str) or not item.strip()
                for item in foreshadowing
            ):
                self.add(
                    "error",
                    "cell.boss_foreshadowing_type",
                    location + ".boss_foreshadowing",
                    "boss_foreshadowing must be a list of Boss mechanic IDs.",
                )
            else:
                used_boss_foreshadowing.update(foreshadowing)
                for mechanic_id in foreshadowing:
                    foreshadow_first_order[mechanic_id] = min(
                        order_value,
                        foreshadow_first_order.get(mechanic_id, order_value),
                    )
            boss_encounter = cell.get("boss_encounter", False)
            if not isinstance(boss_encounter, bool):
                self.add(
                    "error",
                    "cell.boss_encounter_type",
                    location + ".boss_encounter",
                    "boss_encounter must be a boolean.",
                )
            elif boss_encounter:
                boss_encounter_count += 1
                boss_encounter_orders.append(order_value)

            start_x = _numeric_or_none(cell.get("start_x"))
            end_x = _numeric_or_none(cell.get("end_x"))
            if start_x is None:
                self.add(
                    "error",
                    "cell.start_x",
                    location + ".start_x",
                    "start_x must be numeric.",
                )
            if end_x is None:
                self.add(
                    "error",
                    "cell.end_x",
                    location + ".end_x",
                    "end_x must be numeric.",
                )
            if start_x is not None and end_x is not None and end_x <= start_x:
                self.add(
                    "error",
                    "cell.range",
                    location,
                    "end_x must be greater than start_x.",
                )

            pressure = cell.get("pressure")
            if pressure not in VALID_PRESSURES:
                self.add(
                    "error",
                    "cell.pressure",
                    location + ".pressure",
                    "pressure must be one of: %s." % ", ".join(VALID_PRESSURES),
                )

            rationale = cell.get("exception_rationale", "")
            if not isinstance(rationale, str):
                self.add(
                    "error",
                    "cell.rationale_type",
                    location + ".exception_rationale",
                    "exception_rationale must be a string.",
                )
                rationale = ""

            threats = cell.get("threats")
            if not isinstance(threats, list):
                self.add(
                    "error",
                    "cell.threats_type",
                    location + ".threats",
                    "threats must be a list of independent threat categories.",
                )
            elif max_threats is not None and len(threats) > int(max_threats):
                if rationale.strip():
                    self.add(
                        "warning",
                        "cell.threat_exception",
                        location + ".threats",
                        "Threat count %d exceeds configured maximum %d with a recorded exception."
                        % (len(threats), int(max_threats)),
                    )
                else:
                    self.add(
                        "error",
                        "cell.threat_limit",
                        location + ".threats",
                        "Threat count %d exceeds configured maximum %d."
                        % (len(threats), int(max_threats)),
                    )

            jumps = cell.get("jumps")
            if not isinstance(jumps, list):
                self.add(
                    "error",
                    "cell.jumps_type",
                    location + ".jumps",
                    "jumps must be a list.",
                )
            else:
                for jump_index, jump in enumerate(jumps):
                    self._validate_jump(
                        jump,
                        "%s.jumps[%d]" % (location, jump_index),
                        jump_ids,
                    )

            for key in (
                "camera_previews_action",
                "failure_readable",
                "recovery_after",
                "checkpoint",
            ):
                value = cell.get(key)
                if not isinstance(value, bool):
                    self.add(
                        "error",
                        "cell.boolean",
                        location + "." + key,
                        "%s must be a boolean." % key,
                    )
            if cell.get("camera_previews_action") is False:
                self.add(
                    "error",
                    "camera.preview_missing",
                    location + ".camera_previews_action",
                    "The cell must reveal the required landing, threat, or cue before commitment.",
                )
            if cell.get("failure_readable") is False:
                self.add(
                    "error",
                    "failure.unreadable",
                    location + ".failure_readable",
                    "Main failure causes must be readable and attributable.",
                )
            if cell.get("checkpoint") is True and cell_id:
                checkpoint_cells.add(cell_id)

            normalized.append((order_value, cell, index))

        normalized.sort(key=lambda item: item[0])
        expected_orders = list(range(1, len(normalized) + 1))
        actual_orders = [item[0] for item in normalized]
        if actual_orders != expected_orders:
            self.add(
                "error",
                "cell.order_sequence",
                "$.cells",
                "Cell order must be contiguous from 1; received %s." % actual_orders,
            )

        self._validate_cell_ranges(normalized, viewport_width)
        self._validate_mechanic_progression(normalized, known_mechanics)
        self._validate_pressure_rhythm(normalized, max_high)
        if context_enforced and authored:
            missing_grunts = grunt_ids - used_grunt_ids
            if missing_grunts:
                self.add(
                    "error",
                    "context.grunt_unused",
                    "$.cells",
                    "Selected grunt IDs never appear in a cell: %s."
                    % ", ".join(sorted(missing_grunts)),
                )
            expected_foreshadowing = set(
                context.get("boss_foreshadowing", set())
            )
            missing_foreshadowing = (
                expected_foreshadowing - used_boss_foreshadowing
            )
            if missing_foreshadowing:
                self.add(
                    "error",
                    "context.boss_foreshadowing_missing",
                    "$.cells",
                    "Boss mechanics are not foreshadowed by any cell: %s."
                    % ", ".join(sorted(missing_foreshadowing)),
                )
            if context.get("boss_required") is True and boss_encounter_count == 0:
                self.add(
                    "error",
                    "context.boss_encounter_missing",
                    "$.cells",
                    "A required Boss needs a cell marked boss_encounter=true.",
                )
            elif context.get("boss_required") is True and boss_encounter_orders:
                first_boss_order = min(boss_encounter_orders)
                late_foreshadowing = sorted(
                    mechanic_id
                    for mechanic_id in expected_foreshadowing
                    if mechanic_id in foreshadow_first_order
                    and foreshadow_first_order[mechanic_id] >= first_boss_order
                )
                if late_foreshadowing:
                    self.add(
                        "error",
                        "context.boss_foreshadowing_late",
                        "$.cells",
                        (
                            "Boss mechanics must be foreshadowed before the first "
                            "Boss cell: %s."
                        )
                        % ", ".join(late_foreshadowing),
                    )
        return seen_ids, checkpoint_cells

    def _validate_jump(
        self, jump: Any, location: str, seen_jump_ids: Set[str]
    ) -> None:
        if not isinstance(jump, dict):
            self.add(
                "error",
                "jump.type",
                location,
                "Each jump must be an object.",
            )
            return
        jump_id = jump.get("id")
        if not isinstance(jump_id, str) or not STABLE_ID_RE.fullmatch(jump_id):
            self.add(
                "error",
                "jump.id",
                location + ".id",
                "Jump ID must be a stable ASCII identifier.",
            )
        elif jump_id in seen_jump_ids:
            self.add(
                "error",
                "jump.id_duplicate",
                location + ".id",
                "Duplicate jump ID: %s." % jump_id,
            )
        else:
            seen_jump_ids.add(jump_id)

        distance = _numeric_or_none(jump.get("distance"))
        landing_width = _numeric_or_none(jump.get("landing_width"))
        if distance is None or distance <= 0.0:
            self.add(
                "error",
                "jump.distance",
                location + ".distance",
                "Jump distance must be greater than zero.",
            )
        if landing_width is None or landing_width <= 0.0:
            self.add(
                "error",
                "jump.landing_width",
                location + ".landing_width",
                "Landing width must be greater than zero.",
            )

        classification = jump.get("classification")
        if classification not in VALID_JUMP_CLASSES:
            self.add(
                "error",
                "jump.classification",
                location + ".classification",
                "classification must be one of: %s."
                % ", ".join(VALID_JUMP_CLASSES),
            )
        main_route = jump.get("main_route")
        visible = jump.get("landing_visible")
        if not isinstance(main_route, bool):
            self.add(
                "error",
                "jump.main_route_type",
                location + ".main_route",
                "main_route must be a boolean.",
            )
            main_route = False
        if not isinstance(visible, bool):
            self.add(
                "error",
                "jump.visible_type",
                location + ".landing_visible",
                "landing_visible must be a boolean.",
            )
            visible = False

        rationale = jump.get("exception_rationale", "")
        if not isinstance(rationale, str):
            self.add(
                "error",
                "jump.rationale_type",
                location + ".exception_rationale",
                "exception_rationale must be a string.",
            )
            rationale = ""

        if main_route and not visible:
            self.add(
                "error",
                "jump.blind_main_route",
                location + ".landing_visible",
                "Mandatory main-route jumps cannot be blind.",
            )
        if (
            main_route
            and landing_width is not None
            and self.min_landing_width is not None
            and landing_width < self.min_landing_width
        ):
            self.add(
                "error",
                "jump.landing_too_narrow",
                location + ".landing_width",
                "Landing width %.3f is below the measured minimum %.3f."
                % (landing_width, self.min_landing_width),
            )
        if classification == "optional" and main_route:
            self.add(
                "error",
                "jump.optional_main_route",
                location + ".classification",
                "An optional jump cannot also be marked as main route.",
            )
        if distance is None:
            return
        if (
            classification == "normal"
            and main_route
            and self.normal_jump_limit is not None
            and distance > self.normal_jump_limit
        ):
            self.add(
                "error",
                "jump.normal_limit",
                location + ".distance",
                "Normal jump %.3f exceeds the measured limit %.3f."
                % (distance, self.normal_jump_limit),
            )
        if (
            classification == "hard"
            and main_route
            and self.hard_jump_limit is not None
            and distance > self.hard_jump_limit
        ):
            self.add(
                "error",
                "jump.hard_limit",
                location + ".distance",
                "Hard jump %.3f exceeds the measured limit %.3f."
                % (distance, self.hard_jump_limit),
            )
        if (
            classification == "optional"
            and self.hard_jump_limit is not None
            and distance > self.hard_jump_limit
        ):
            if rationale.strip():
                self.add(
                    "warning",
                    "jump.optional_exception",
                    location + ".distance",
                    "Optional jump exceeds the hard ratio with a recorded rationale.",
                )
            else:
                self.add(
                    "error",
                    "jump.optional_rationale_missing",
                    location + ".exception_rationale",
                    "Optional geometry beyond the hard ratio requires a rationale.",
                )

    def _validate_cell_ranges(
        self,
        normalized: List[Tuple[int, Dict[str, Any], int]],
        viewport_width: Optional[float],
    ) -> None:
        previous: Optional[Tuple[int, Dict[str, Any], int]] = None
        for item in normalized:
            if previous is not None:
                previous_cell = previous[1]
                current_cell = item[1]
                previous_end = _numeric_or_none(previous_cell.get("end_x"))
                current_start = _numeric_or_none(current_cell.get("start_x"))
                if previous_end is not None and current_start is not None:
                    if current_start < previous_end:
                        self.add(
                            "error",
                            "cell.range_overlap",
                            "$.cells[%d].start_x" % item[2],
                            "Cell starts before the previous cell ends.",
                        )
                    elif (
                        viewport_width is not None
                        and viewport_width > 0.0
                        and current_start - previous_end > viewport_width * 1.5
                    ):
                        self.add(
                            "warning",
                            "cell.large_gap",
                            "$.cells[%d].start_x" % item[2],
                            "Unassigned gap exceeds 1.5 viewports; verify it has authored purpose.",
                        )
            previous = item

    def _validate_mechanic_progression(
        self,
        normalized: List[Tuple[int, Dict[str, Any], int]],
        known_mechanics: Set[str],
    ) -> None:
        last_stage: Dict[str, int] = {}
        for _, cell, source_index in normalized:
            primary = cell.get("primary_mechanic")
            stage = cell.get("teaching_stage")
            if not isinstance(primary, str) or primary in ("", "none"):
                continue
            if stage not in STAGE_ORDER:
                continue
            rank = STAGE_ORDER[stage]
            location = "$.cells[%d].teaching_stage" % source_index
            if primary not in last_stage:
                if primary not in known_mechanics and stage != "show":
                    self.add(
                        "error",
                        "mechanic.first_stage",
                        location,
                        "New mechanic %r must first appear at the show stage." % primary,
                    )
            elif rank < last_stage[primary]:
                self.add(
                    "error",
                    "mechanic.stage_regression",
                    location,
                    "Mechanic %r regresses from stage rank %d to %d."
                    % (primary, last_stage[primary], rank),
                )
            last_stage[primary] = max(rank, last_stage.get(primary, rank))

    def _validate_pressure_rhythm(
        self,
        normalized: List[Tuple[int, Dict[str, Any], int]],
        max_high: Any,
    ) -> None:
        if not _is_int(max_high):
            return
        limit = int(max_high)
        run: List[Tuple[int, Dict[str, Any], int]] = []

        def close_run(next_item: Optional[Tuple[int, Dict[str, Any], int]]) -> None:
            if not run:
                return
            last_cell = run[-1][1]
            last_source_index = run[-1][2]
            if len(run) > limit:
                rationale = last_cell.get("exception_rationale", "")
                if isinstance(rationale, str) and rationale.strip():
                    self.add(
                        "warning",
                        "pressure.exception",
                        "$.cells[%d].pressure" % last_source_index,
                        "High-pressure run exceeds the configured limit with a recorded exception.",
                    )
                else:
                    self.add(
                        "error",
                        "pressure.limit",
                        "$.cells[%d].pressure" % last_source_index,
                        "High-pressure run has %d cells; configured maximum is %d."
                        % (len(run), limit),
                    )
            if len(run) >= limit and not bool(last_cell.get("recovery_after")):
                next_cell = next_item[1] if next_item is not None else None
                next_is_recovery = bool(
                    next_cell
                    and (
                        next_cell.get("pressure") == "low"
                        or next_cell.get("teaching_stage") == "recovery"
                    )
                )
                if next_item is None:
                    self.add(
                        "warning",
                        "pressure.exit_recovery",
                        "$.cells[%d].recovery_after" % last_source_index,
                        "The ACT ends after sustained high pressure without an explicit recovery marker.",
                    )
                elif not next_is_recovery:
                    self.add(
                        "error",
                        "pressure.recovery_missing",
                        "$.cells[%d].recovery_after" % last_source_index,
                        "Sustained high pressure must lead to a low-pressure or recovery cell.",
                    )

        for item in normalized:
            if item[1].get("pressure") == "high":
                run.append(item)
            else:
                close_run(item)
                run = []
        close_run(None)

    def _validate_design_preview(
        self,
        manifest: Dict[str, Any],
        context: Dict[str, Any],
        cell_ids: Set[str],
    ) -> None:
        preview = manifest.get("design_preview")
        if preview is None:
            if self.legacy_manifest:
                severity = (
                    "warning" if self.phase == "plan" else "error"
                )
                self.add(
                    severity,
                    "preview.legacy_missing",
                    "$.design_preview",
                    (
                        "Legacy schema-1 manifest has no HTML design-preview record. "
                        "Add and approve a current preview before implementation."
                    ),
                )
                return
            severity = "warning" if self.phase == "plan" else "error"
            self.add(
                severity,
                "preview.missing",
                "$.design_preview",
                (
                    "Create an interactive HTML scene preview and obtain explicit "
                    "user approval before entering the Godot greybox."
                ),
            )
            return
        if not isinstance(preview, dict):
            self.add(
                "error",
                "preview.type",
                "$.design_preview",
                "design_preview must be an object.",
            )
            return

        required = preview.get("required")
        if required is not True:
            self.add(
                "error",
                "preview.required",
                "$.design_preview.required",
                "The interactive HTML design preview is a mandatory Skill gate.",
            )

        authored = preview.get("authored")
        if not isinstance(authored, bool):
            self.add(
                "error",
                "preview.authored_type",
                "$.design_preview.authored",
                "authored must be a boolean.",
            )
            authored = False

        status = preview.get("status")
        if isinstance(status, str):
            self.preview_status = status
        if status not in VALID_PREVIEW_STATUSES:
            self.add(
                "error",
                "preview.status",
                "$.design_preview.status",
                "status must be one of: %s."
                % ", ".join(VALID_PREVIEW_STATUSES),
            )

        for key in ("html_path", "data_path", "data_sha256", "selected_candidate_id"):
            value = preview.get(key)
            if not isinstance(value, str):
                self.add(
                    "error",
                    "preview.string_type",
                    "$.design_preview.%s" % key,
                    "%s must be a string." % key,
                )
            elif authored and not value.strip():
                self.add(
                    "error",
                    "preview.string_missing",
                    "$.design_preview.%s" % key,
                    "%s is required for an authored preview." % key,
                )

        data_sha256 = preview.get("data_sha256")
        if (
            authored
            and isinstance(data_sha256, str)
            and not SHA256_RE.fullmatch(data_sha256)
        ):
            self.add(
                "error",
                "preview.hash",
                "$.design_preview.data_sha256",
                "data_sha256 must be a lowercase SHA-256 digest.",
            )

        selected_candidate = preview.get("selected_candidate_id")
        plan_candidate = manifest.get("plan_evidence", {}).get(
            "selected_candidate_id"
        )
        if (
            authored
            and isinstance(selected_candidate, str)
            and isinstance(plan_candidate, str)
            and selected_candidate != plan_candidate
        ):
            self.add(
                "error",
                "preview.candidate_mismatch",
                "$.design_preview.selected_candidate_id",
                "The HTML preview must show the selected plan candidate.",
            )

        covered = preview.get("covered_cell_ids")
        if not isinstance(covered, list) or any(
            not isinstance(item, str) or not item.strip() for item in covered
        ):
            self.add(
                "error",
                "preview.covered_cells_type",
                "$.design_preview.covered_cell_ids",
                "covered_cell_ids must be a list of nonempty cell IDs.",
            )
            covered_ids: Set[str] = set()
        else:
            covered_ids = set(covered)
            unknown = covered_ids - cell_ids
            if unknown:
                self.add(
                    "error",
                    "preview.covered_cells_unknown",
                    "$.design_preview.covered_cell_ids",
                    "HTML preview references unknown cells: %s."
                    % ", ".join(sorted(unknown)),
                )

        systems = preview.get("simulated_systems")
        if not isinstance(systems, list) or any(
            not isinstance(item, str) or not item.strip() for item in systems
        ):
            self.add(
                "error",
                "preview.systems_type",
                "$.design_preview.simulated_systems",
                "simulated_systems must be a list of nonempty strings.",
            )
            simulated_systems: Set[str] = set()
        else:
            simulated_systems = set(systems)

        uses_measured = preview.get("uses_measured_metrics")
        if not isinstance(uses_measured, bool):
            self.add(
                "error",
                "preview.measured_type",
                "$.design_preview.uses_measured_metrics",
                "uses_measured_metrics must be a boolean.",
            )
            uses_measured = False

        preview_gate = self.phase in ("preview", "greybox", "dressed")
        if preview_gate:
            if not authored:
                self.add(
                    "error",
                    "preview.not_authored",
                    "$.design_preview.authored",
                    "Render the interactive HTML scene preview before this gate.",
                )
            if status not in ("ready_for_review", "approved"):
                self.add(
                    "error",
                    "preview.not_ready",
                    "$.design_preview.status",
                    (
                        "Preview must be ready for review or approved; requested "
                        "changes require a new preview revision."
                    ),
                )
            missing_cells = cell_ids - covered_ids
            if missing_cells:
                self.add(
                    "error",
                    "preview.cells_missing",
                    "$.design_preview.covered_cell_ids",
                    "HTML preview must cover every authored cell: %s."
                    % ", ".join(sorted(missing_cells)),
                )
            required_systems = set(BASE_PREVIEW_SYSTEMS)
            if context.get("grunt_ids"):
                required_systems.add("grunt_encounters")
            if context.get("boss_required") is True:
                required_systems.add("boss_encounter")
            missing_systems = required_systems - simulated_systems
            if missing_systems:
                self.add(
                    "error",
                    "preview.systems_missing",
                    "$.design_preview.simulated_systems",
                    "HTML preview is missing required simulation layers: %s."
                    % ", ".join(sorted(missing_systems)),
                )
            if not uses_measured:
                self.add(
                    "error",
                    "preview.unmeasured",
                    "$.design_preview.uses_measured_metrics",
                    "HTML traversal must use the active measured player envelope.",
                )

        approval = preview.get("user_approval")
        if not isinstance(approval, dict):
            self.add(
                "error",
                "preview.approval_type",
                "$.design_preview.user_approval",
                "user_approval must be an object.",
            )
            return
        approved = approval.get("approved")
        if not isinstance(approved, bool):
            self.add(
                "error",
                "preview.approved_type",
                "$.design_preview.user_approval.approved",
                "approved must be a boolean.",
            )
            approved = False
        self.preview_approved = approved is True
        for key in (
            "approved_by",
            "approved_candidate_id",
            "approved_data_sha256",
            "evidence",
        ):
            if not isinstance(approval.get(key), str):
                self.add(
                    "error",
                    "preview.approval_string_type",
                    "$.design_preview.user_approval.%s" % key,
                    "%s must be a string." % key,
                )

        if self.phase in ("greybox", "dressed"):
            if status != "approved" or not approved:
                self.add(
                    "error",
                    "preview.user_approval_required",
                    "$.design_preview.user_approval.approved",
                    (
                        "Stop before Godot implementation until the user explicitly "
                        "approves the current HTML preview revision."
                    ),
                )
                return
            approved_by = approval.get("approved_by")
            if approved_by != "user":
                self.add(
                    "error",
                    "preview.approved_by",
                    "$.design_preview.user_approval.approved_by",
                    'approved_by must be exactly "user"; the agent cannot self-approve.',
                )
            if approval.get("approved_candidate_id") != selected_candidate:
                self.add(
                    "error",
                    "preview.approved_candidate_mismatch",
                    "$.design_preview.user_approval.approved_candidate_id",
                    "User approval must name the currently selected candidate.",
                )
            approved_hash = approval.get("approved_data_sha256")
            if approved_hash != data_sha256:
                self.add(
                    "error",
                    "preview.stale_approval",
                    "$.design_preview.user_approval.approved_data_sha256",
                    (
                        "Preview data changed after approval. Regenerate the HTML and "
                        "request approval for the new SHA-256 revision."
                    ),
                )
            evidence_text = approval.get("evidence")
            if not isinstance(evidence_text, str) or not evidence_text.strip():
                self.add(
                    "error",
                    "preview.approval_evidence_missing",
                    "$.design_preview.user_approval.evidence",
                    "Record the user's explicit approval message or task-turn reference.",
                )

    def validate_preview_artifacts(
        self,
        manifest: Dict[str, Any],
        manifest_path: Path,
    ) -> None:
        if self.phase not in ("preview", "greybox", "dressed"):
            return
        preview = manifest.get("design_preview")
        if not isinstance(preview, dict) or preview.get("authored") is not True:
            return

        data_path = _resolve_manifest_artifact_path(
            preview.get("data_path"), manifest_path
        )
        html_path = _resolve_manifest_artifact_path(
            preview.get("html_path"), manifest_path
        )
        if data_path is None:
            self.add(
                "error",
                "preview.data_file_path",
                "$.design_preview.data_path",
                "data_path must identify the rendered preview JSON.",
            )
            return
        if html_path is None:
            self.add(
                "error",
                "preview.html_file_path",
                "$.design_preview.html_path",
                "html_path must identify the standalone preview HTML.",
            )
            return

        try:
            data_bytes = data_path.read_bytes()
        except FileNotFoundError:
            self.add(
                "error",
                "preview.data_file_missing",
                "$.design_preview.data_path",
                "Preview data file does not exist: %s." % data_path,
            )
            return
        actual_digest = hashlib.sha256(data_bytes).hexdigest()
        recorded_digest = preview.get("data_sha256")
        if actual_digest != recorded_digest:
            self.add(
                "error",
                "preview.data_file_hash_mismatch",
                "$.design_preview.data_sha256",
                (
                    "Preview JSON differs from the recorded SHA-256. Regenerate "
                    "the HTML and obtain approval for the current data."
                ),
            )

        try:
            data = json.loads(data_bytes.decode("utf-8"))
            _validate_preview_source_data(data)
        except (UnicodeDecodeError, json.JSONDecodeError, ToolError) as exc:
            self.add(
                "error",
                "preview.data_file_invalid",
                "$.design_preview.data_path",
                "Preview data file is invalid: %s." % exc,
            )
            return

        selected_id = preview.get("selected_candidate_id")
        if data.get("selected_candidate_id") != selected_id:
            self.add(
                "error",
                "preview.data_candidate_mismatch",
                "$.design_preview.selected_candidate_id",
                "Preview JSON and manifest select different candidates.",
            )
        selected_data = next(
            (
                item
                for item in data.get("candidates", [])
                if item.get("id") == selected_id
            ),
            None,
        )
        if selected_data is not None:
            manifest_cells = {
                item.get("id")
                for item in manifest.get("cells", [])
                if isinstance(item, dict) and isinstance(item.get("id"), str)
            }
            preview_cells = {
                item.get("id")
                for item in selected_data.get("cells", [])
                if isinstance(item, dict) and isinstance(item.get("id"), str)
            }
            if preview_cells != manifest_cells:
                missing = sorted(manifest_cells - preview_cells)
                extra = sorted(preview_cells - manifest_cells)
                details = []
                if missing:
                    details.append("missing: %s" % ", ".join(missing))
                if extra:
                    details.append("extra: %s" % ", ".join(extra))
                self.add(
                    "error",
                    "preview.data_cells_mismatch",
                    "$.design_preview.covered_cell_ids",
                    "Selected preview cells differ from the manifest (%s)."
                    % "; ".join(details),
                )

            context = manifest.get("design_context")
            if isinstance(context, dict):
                grunt_roster = context.get("grunt_roster")
                if (
                    isinstance(grunt_roster, list)
                    and grunt_roster
                    and not selected_data.get("enemies")
                ):
                    self.add(
                        "error",
                        "preview.data_grunts_missing",
                        "$.design_preview.simulated_systems",
                        "Selected preview data does not contain the chosen grunt encounters.",
                    )
                boss = context.get("boss")
                if (
                    isinstance(boss, dict)
                    and boss.get("required") is True
                    and not selected_data.get("bosses")
                ):
                    self.add(
                        "error",
                        "preview.data_boss_missing",
                        "$.design_preview.simulated_systems",
                        "Selected preview data does not contain the required Boss encounter.",
                    )

        try:
            html = html_path.read_text(encoding="utf-8")
        except FileNotFoundError:
            self.add(
                "error",
                "preview.html_file_missing",
                "$.design_preview.html_path",
                "Standalone preview HTML does not exist: %s." % html_path,
            )
            return
        except UnicodeDecodeError as exc:
            self.add(
                "error",
                "preview.html_file_invalid",
                "$.design_preview.html_path",
                "Standalone preview HTML is not UTF-8: %s." % exc,
            )
            return

        if actual_digest not in html:
            self.add(
                "error",
                "preview.html_hash_mismatch",
                "$.design_preview.html_path",
                "Preview HTML does not identify the current JSON SHA-256.",
            )
        embedded_data = json.dumps(
            data, ensure_ascii=False, separators=(",", ":")
        ).replace("</", "<\\/")
        if embedded_data not in html:
            self.add(
                "error",
                "preview.html_data_mismatch",
                "$.design_preview.html_path",
                "Preview HTML does not embed the current preview JSON.",
            )

    def _validate_checkpoints(
        self,
        manifest: Dict[str, Any],
        cell_ids: Set[str],
        checkpoint_cells: Set[str],
    ) -> None:
        checkpoints = manifest.get("checkpoints")
        if not isinstance(checkpoints, list) or not checkpoints:
            self.add(
                "error",
                "checkpoints.missing",
                "$.checkpoints",
                "At least one checkpoint entry is required.",
            )
            return
        seen: Set[str] = set()
        referenced_cells: Set[str] = set()
        for index, checkpoint in enumerate(checkpoints):
            location = "$.checkpoints[%d]" % index
            if not isinstance(checkpoint, dict):
                self.add(
                    "error",
                    "checkpoint.type",
                    location,
                    "Each checkpoint must be an object.",
                )
                continue
            checkpoint_id = checkpoint.get("id")
            if (
                not isinstance(checkpoint_id, str)
                or not STABLE_ID_RE.fullmatch(checkpoint_id)
            ):
                self.add(
                    "error",
                    "checkpoint.id",
                    location + ".id",
                    "Checkpoint ID must be a stable ASCII identifier.",
                )
            elif checkpoint_id in seen:
                self.add(
                    "error",
                    "checkpoint.id_duplicate",
                    location + ".id",
                    "Duplicate checkpoint ID: %s." % checkpoint_id,
                )
            else:
                seen.add(checkpoint_id)
            after_cell = checkpoint.get("after_cell_id")
            if not isinstance(after_cell, str) or after_cell not in cell_ids:
                self.add(
                    "error",
                    "checkpoint.cell_reference",
                    location + ".after_cell_id",
                    "after_cell_id must reference an existing cell.",
                )
            else:
                referenced_cells.add(after_cell)
            kind = checkpoint.get("kind")
            if not isinstance(kind, str) or not kind.strip():
                self.add(
                    "error",
                    "checkpoint.kind",
                    location + ".kind",
                    "Checkpoint kind must be a nonempty string.",
                )
        for cell_id in sorted(checkpoint_cells - referenced_cells):
            self.add(
                "error",
                "checkpoint.flag_without_entry",
                "$.cells",
                "Cell %s is marked checkpoint=true but has no checkpoint entry."
                % cell_id,
            )

    def _validate_evidence(
        self, manifest: Dict[str, Any], metrics: Dict[str, Any]
    ) -> None:
        evidence = manifest.get("validation_evidence")
        if not isinstance(evidence, dict):
            self.add(
                "error",
                "evidence.type",
                "$.validation_evidence",
                "validation_evidence must be an object.",
            )
            return
        for key in ("runtime_load_passed", "main_route_passed"):
            value = evidence.get(key)
            if not isinstance(value, bool):
                self.add(
                    "error",
                    "evidence.boolean",
                    "$.validation_evidence.%s" % key,
                    "%s must be a boolean." % key,
                )
            elif self.phase in ("greybox", "dressed") and not value:
                self.add(
                    "error",
                    "evidence.gate_boolean",
                    "$.validation_evidence.%s" % key,
                    "%s must be true for the %s gate." % (key, self.phase),
                )

        for key in ("test_commands", "screenshots"):
            value = evidence.get(key)
            if not isinstance(value, list) or any(
                not isinstance(item, str) or not item.strip() for item in value
            ):
                self.add(
                    "error",
                    "evidence.list_type",
                    "$.validation_evidence.%s" % key,
                    "%s must be a list of nonempty strings." % key,
                )
            elif self.phase in ("greybox", "dressed") and not value:
                self.add(
                    "error",
                    "evidence.list_missing",
                    "$.validation_evidence.%s" % key,
                    "%s is required for the %s gate." % (key, self.phase),
                )

        for key in ("movement_trace", "playtest_log"):
            value = evidence.get(key)
            if not isinstance(value, str):
                self.add(
                    "error",
                    "evidence.string_type",
                    "$.validation_evidence.%s" % key,
                    "%s must be a string." % key,
                )
            elif self.phase in ("greybox", "dressed") and not value.strip():
                self.add(
                    "error",
                    "evidence.string_missing",
                    "$.validation_evidence.%s" % key,
                    "%s is required for the %s gate." % (key, self.phase),
                )

        review = evidence.get("independent_review")
        if not isinstance(review, dict):
            self.add(
                "error",
                "review.type",
                "$.validation_evidence.independent_review",
                "independent_review must be an object.",
            )
        else:
            completed = review.get("completed")
            if not isinstance(completed, bool):
                self.add(
                    "error",
                    "review.completed_type",
                    "$.validation_evidence.independent_review.completed",
                    "completed must be a boolean.",
                )
                completed = False
            elif self.phase in ("greybox", "dressed") and not completed:
                self.add(
                    "error",
                    "review.incomplete",
                    "$.validation_evidence.independent_review.completed",
                    "Independent review must be complete for the %s gate." % self.phase,
                )
            for key in ("p0_open", "p1_open"):
                value = review.get(key)
                if not _is_int(value) or int(value) < 0:
                    self.add(
                        "error",
                        "review.count",
                        "$.validation_evidence.independent_review.%s" % key,
                        "%s must be a nonnegative integer." % key,
                    )
                elif self.phase in ("greybox", "dressed") and int(value) != 0:
                    self.add(
                        "error",
                        "review.open_blocker",
                        "$.validation_evidence.independent_review.%s" % key,
                        "%s must be zero for the %s gate." % (key, self.phase),
                    )

        if self.phase == "dressed":
            for key in (
                "greybox_geometry_unchanged",
                "visual_readability_review",
            ):
                value = evidence.get(key)
                if not isinstance(value, bool):
                    self.add(
                        "error",
                        "dressed.boolean",
                        "$.validation_evidence.%s" % key,
                        "%s must be a boolean." % key,
                    )
                elif not value:
                    self.add(
                        "error",
                        "dressed.gate",
                        "$.validation_evidence.%s" % key,
                        "%s must be true for the dressed gate." % key,
                    )
        else:
            for key in (
                "greybox_geometry_unchanged",
                "visual_readability_review",
            ):
                value = evidence.get(key)
                if not isinstance(value, bool):
                    self.add(
                        "error",
                        "evidence.boolean",
                        "$.validation_evidence.%s" % key,
                        "%s must be a boolean." % key,
                    )


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _numeric_or_none(value: Any) -> Optional[float]:
    return float(value) if _is_number(value) else None


def _positive_float(
    value: Any, validator: ManifestValidator, location: str
) -> Optional[float]:
    if not _is_number(value) or float(value) <= 0.0:
        validator.add(
            "error",
            "thresholds.positive_number",
            location,
            "Value must be a number greater than zero.",
        )
        return None
    return float(value)


def _stable_cell_id(act_id: str, order: int) -> str:
    prefix = re.sub(r"[^A-Z0-9]+", "-", act_id.upper()).strip("-") or "ACT"
    return "%s-CELL%02d" % (prefix, order)


def _checkpoint_id(act_id: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "_", act_id.lower()).strip("_")
    return (normalized or "act") + "_start"


def build_manifest(
    act_id: str,
    source_scene: str,
    redesign_scene: str,
    viewport_width: float,
    viewport_height: float,
    task_mode: str = "redesign",
) -> Dict[str, Any]:
    cell_id = _stable_cell_id(act_id, 1)
    return {
        "schema_version": SCHEMA_VERSION,
        "phase": "plan",
        "task_mode": task_mode,
        "act_id": act_id,
        "source_scene": source_scene,
        "redesign_scene": redesign_scene,
        "known_mechanics": ["move", "jump", "attack"],
        "design_recipe": {
            "teaching_clarity": 0.60,
            "spatial_layering": 0.25,
            "forward_pressure": 0.15,
        },
        "originality": {
            "copies_specific_layout": False,
            "notes": (
                "Use only abstract teaching, spatial, pacing, and camera principles; "
                "author original topology and expression."
            ),
        },
        "design_context": {
            "background": {
                "source_paths": [],
                "summary": "",
                "act_purpose": "",
                "location_progression": [],
                "landmarks": [],
            },
            "player_verbs": [],
            "grunt_roster": [],
            "no_grunt_rationale": "",
            "boss": {
                "required": True,
                "id": "",
                "source_paths": [],
                "phases": [],
                "mechanics": [],
                "arena_requirements": [],
                "foreshadowing_requirements": [],
                "not_required_rationale": "",
            },
            "classic_inspirations": [],
        },
        "plan_evidence": {
            "authored": False,
            "score_status": "provisional",
            "audit_path": "",
            "context_path": "",
            "beat_sheet_path": "",
            "candidate_scorecard_path": "",
            "selected_candidate_id": "",
            "selection_rationale": "",
        },
        "design_preview": {
            "required": True,
            "authored": False,
            "status": "not_ready",
            "html_path": "scene_preview.html",
            "data_path": "scene_preview_data.json",
            "data_sha256": "",
            "selected_candidate_id": "",
            "covered_cell_ids": [],
            "simulated_systems": [],
            "uses_measured_metrics": False,
            "user_approval": {
                "approved": False,
                "approved_by": "",
                "approved_candidate_id": "",
                "approved_data_sha256": "",
                "evidence": "",
            },
        },
        "player_metrics": {
            "measured": False,
            "measurement_sources": [],
            "collider_width": 0.0,
            "collider_height": 0.0,
            "run_speed": 0.0,
            "max_run_jump_distance": 0.0,
            "max_jump_height": 0.0,
            "attack_reach": 0.0,
            "viewport_width": float(viewport_width),
            "viewport_height": float(viewport_height),
        },
        "thresholds": {
            "normal_jump_ratio": 0.65,
            "hard_jump_ratio": 0.80,
            "min_landing_width_ratio": 1.50,
            "max_concurrent_threats": 2,
            "max_consecutive_high_pressure_cells": 2,
        },
        "cells": [
            {
                "id": cell_id,
                "order": 1,
                "purpose": (
                    "Establish direction and safely show the primary movement rule."
                ),
                "decision": (
                    "Choose the safe main line or the optional upper reward line."
                ),
                "primary_mechanic": "orientation",
                "teaching_stage": "show",
                "supporting_mechanics": [],
                "environment_story_beat": "",
                "landmark": "",
                "enemy_roles": [],
                "boss_foreshadowing": [],
                "boss_encounter": False,
                "start_x": 0.0,
                "end_x": float(viewport_width),
                "pressure": "low",
                "threats": [],
                "jumps": [],
                "camera_previews_action": True,
                "failure_readable": True,
                "recovery_after": True,
                "checkpoint": True,
                "exit_cue": "A distinct landmark frames the next cell.",
                "exception_rationale": "",
            }
        ],
        "checkpoints": [
            {
                "id": _checkpoint_id(act_id),
                "after_cell_id": cell_id,
                "kind": "start",
            }
        ],
        "validation_evidence": {
            "runtime_load_passed": False,
            "main_route_passed": False,
            "test_commands": [],
            "screenshots": [],
            "movement_trace": "",
            "playtest_log": "",
            "independent_review": {
                "completed": False,
                "p0_open": 0,
                "p1_open": 0,
            },
            "greybox_geometry_unchanged": False,
            "visual_readability_review": False,
        },
    }


def _scaffold_texts(
    act_id: str, source_scene: str, redesign_scene: str, task_mode: str
) -> Dict[str, str]:
    audit_status = (
        "source-level audit pending"
        if task_mode == "redesign"
        else "not required for a greenfield generation; record comparable project evidence if useful"
    )
    return {
        "current_act_audit.md": """# Current ACT audit

Status: {audit_status}.

## Authority

- ACT ID: `{act_id}`
- Source scene: `{source_scene}`
- Active runtime trace: [fill from project evidence]

## Cell findings

Record each cell, coordinate, purpose, decision, camera behavior, failure cause, evidence, and P0–P3 severity.
""".format(
            act_id=act_id, source_scene=source_scene or "[none: greenfield generation]",
            audit_status=audit_status
        ),
        "game_context.md": """# Game context synthesis

Status: source-backed synthesis pending.

## Required inputs

- World/background sources and ACT narrative purpose
- Active player verbs and measured ability sources
- Selected grunt roster: role, movement, attack, warning, counterplay, terrain relationship
- Boss phases, mechanics, arena requirements, and level foreshadowing
- Classic references reduced to abstract principles and explicit no-copy boundaries

Do not design cells until contradictions and unknowns are recorded.
""",
        "player_movement_metrics.md": """# Player movement metrics

Status: active-runtime measurement pending.

Record engine/build, controller path, fixed tick, input timeline, run count, variance, collider, movement, jump, air-control, coyote/buffer, wall/dash, knockback, viewport, and camera values.

Do not replace observed values with theoretical calculations.
""",
        "combat_spacing_metrics.md": """# Combat spacing metrics

Status: active-runtime measurement pending.

Record attack startup/active/recovery, reach, vertical coverage, combo displacement, cancel windows, player/enemy boxes, warning ranges, activation ranges, damage stun, knockback, and safe approach widths.
""",
        "act_redesign_plan.md": """# ACT generation/redesign plan

Status: candidate design pending.

## Protected paths

- Task mode: `{task_mode}`
- Source scene: `{source_scene}`
- Generated/redesign scene: `{redesign_scene}`

## Candidates

Score clarity-led, spatial-led, and balanced candidates against world fit, player verbs, grunt-terrain relationships, Boss foreshadowing, originality, evidence, and risk. Record the selected design, cell sequence, checkpoints, optional routes, climax, and remaining assumptions.
""".format(
            task_mode=task_mode,
            source_scene=source_scene or "[none: greenfield generation]",
            redesign_scene=redesign_scene,
        ),
        "candidate_scorecard.md": """# ACT candidate scorecard

Status: three structurally distinct candidates and evidence-backed scoring pending.

Score clarity-led, spatial-led, and balanced candidates. Keep raw evidence, risks, viability-gate results, and the selected-candidate rationale. Candidate selection does not authorize Godot implementation: render the selected design as an interactive HTML scene preview and obtain explicit user approval first.
""",
        "act_validation_rules.md": """# ACT validation rules

Status: project-specific thresholds pending measurement.

Default provisional guardrails:

- ordinary main-route jump <= 65% of measured reliable running-jump maximum;
- difficult main-route jump <= 80%;
- ordinary landing width >= 1.5x collider width;
- no mandatory blind jump;
- at most two independent ordinary-cell threats;
- recovery after at most two consecutive high-pressure cells.

Replace or extend defaults only with current project authority and evidence.

Before any Godot greybox or formal-scene edit:

- render a standalone interactive HTML scene preview from measured player metrics;
- cover every cell, route, encounter, checkpoint, landmark, camera rule, and Boss arena;
- show the preview to the user and stop;
- record explicit user approval against the preview-data SHA-256;
- regenerate and request approval again after any design revision.
""",
    }


def _build_preview_scaffold_data(
    act_id: str,
    viewport_width: float,
    viewport_height: float,
) -> Dict[str, Any]:
    ground_height = max(48.0, viewport_height * 0.18)
    ground_y = viewport_height - ground_height
    cell_id = _stable_cell_id(act_id, 1)
    return {
        "schema_version": PREVIEW_SCHEMA_VERSION,
        "act_id": act_id,
        "title": "%s HTML design preview" % act_id,
        "revision": "draft-01",
        "selected_candidate_id": "",
        "review": {
            "mode": "act",
            "auto_tour": True,
            "tour_speeds": [1, 2, 4, 6],
            "default_tour_speed": 4,
            "checks": [dict(item) for item in DEFAULT_REVIEW_CHECKS],
        },
        "player": {
            "width": 0.0,
            "height": 0.0,
            "run_speed": 0.0,
            "jump_height": 0.0,
            "jump_distance": 0.0,
            "attack_reach": 0.0,
            "spawn_x": 48.0,
            "spawn_y": max(0.0, ground_y - 48.0),
        },
        "camera": {
            "width": float(viewport_width),
            "height": float(viewport_height),
            "look_ahead": 0.0,
        },
        "candidates": [
            {
                "id": "replace-with-selected-candidate",
                "label": "Replace with selected candidate",
                "summary": "Author measured topology before showing this preview.",
                "world": {
                    "width": float(viewport_width),
                    "height": float(viewport_height),
                },
                "cells": [
                    {
                        "id": cell_id,
                        "label": "Draft cell",
                        "start_x": 0.0,
                        "end_x": float(viewport_width),
                        "purpose": "Replace with the authored cell purpose.",
                        "decision": "Replace with the authored player decision.",
                        "stage": "show",
                        "pressure": "low",
                        "story_beat": "Replace with the target-world beat.",
                        "landmark": "",
                    }
                ],
                "platforms": [
                    {
                        "id": "draft-ground",
                        "x": 0.0,
                        "y": ground_y,
                        "width": float(viewport_width),
                        "height": ground_height,
                        "kind": "solid",
                        "label": "Draft ground",
                    }
                ],
                "one_way_platforms": [],
                "walls": [],
                "hazards": [],
                "enemies": [],
                "bosses": [],
                "checkpoints": [
                    {
                        "id": _checkpoint_id(act_id),
                        "x": 48.0,
                        "y": ground_y,
                        "label": "Start",
                    }
                ],
                "rewards": [],
                "routes": [
                    {
                        "id": "main",
                        "label": "Main route",
                        "color": "#71e6d4",
                        "points": [
                            [48.0, ground_y - 24.0],
                            [max(64.0, viewport_width - 48.0), ground_y - 24.0],
                        ],
                    }
                ],
            }
        ],
    }


def _validate_preview_review_config(data: Dict[str, Any]) -> None:
    review = data.get("review")
    if review is None:
        return
    if not isinstance(review, dict):
        raise ToolError("preview data review must be an object")
    if review.get("mode") not in ("act", "campaign"):
        raise ToolError("preview review mode must be act or campaign")
    if review.get("mode") == "campaign" and not isinstance(data.get("campaign"), dict):
        raise ToolError("preview campaign review mode requires campaign data")
    if not isinstance(review.get("auto_tour"), bool):
        raise ToolError("preview review auto_tour must be a boolean")
    checks = review.get("checks")
    if checks is not None:
        if not isinstance(checks, list) or not checks or len(checks) > 12:
            raise ToolError("preview review checks must contain 1 to 12 items")
        seen_check_ids: Set[str] = set()
        for index, check in enumerate(checks):
            if not isinstance(check, dict):
                raise ToolError("preview review check %d must be an object" % index)
            check_id = check.get("id")
            label = check.get("label")
            if (
                not isinstance(check_id, str)
                or not STABLE_ID_RE.fullmatch(check_id)
            ):
                raise ToolError("preview review check %d id must be stable" % index)
            if check_id in seen_check_ids:
                raise ToolError("duplicate preview review check id: %s" % check_id)
            if not isinstance(label, str) or not label.strip():
                raise ToolError("preview review check %d label must be nonempty" % index)
            seen_check_ids.add(check_id)
    speeds = review.get("tour_speeds")
    if (
        not isinstance(speeds, list)
        or not speeds
        or any(
            not _is_number(value) or float(value) <= 0.0 or float(value) > 12.0
            for value in speeds
        )
    ):
        raise ToolError(
            "preview review tour_speeds must contain values greater than 0 and at most 12"
        )
    if len({float(value) for value in speeds}) != len(speeds):
        raise ToolError("preview review tour_speeds must be unique")
    default_speed = review.get("default_tour_speed")
    if not _is_number(default_speed) or float(default_speed) not in {
        float(value) for value in speeds
    }:
        raise ToolError(
            "preview review default_tour_speed must be one of tour_speeds"
        )


def _validate_campaign_preview_data(
    data: Dict[str, Any],
    selected_candidate: Dict[str, Any],
) -> None:
    campaign = data.get("campaign")
    if campaign is None:
        return
    if not isinstance(campaign, dict):
        raise ToolError("preview data campaign must be an object")
    title = campaign.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ToolError("preview campaign title must be nonempty")
    if campaign.get("review_only") is not True:
        raise ToolError("preview campaign review_only must be true")
    review = data.get("review")
    if isinstance(review, dict) and review.get("mode") != "campaign":
        raise ToolError("preview review mode must be campaign when campaign data exists")

    chapters = campaign.get("chapters")
    if not isinstance(chapters, list) or len(chapters) < 2:
        raise ToolError("preview campaign must contain at least two chapters")
    seen_indices: Set[int] = set()
    seen_cell_ids: Set[str] = set()
    forms: Set[str] = set()
    previous_end: Optional[float] = None
    previous_index: Optional[int] = None
    max_end = 0.0
    chapter_by_cell: Dict[str, int] = {}
    color_re = re.compile(r"^#[0-9A-Fa-f]{6}$")

    for source_index, chapter in enumerate(chapters):
        prefix = "preview campaign chapter %d" % source_index
        if not isinstance(chapter, dict):
            raise ToolError("%s must be an object" % prefix)
        index = chapter.get("index")
        if not _is_int(index) or int(index) <= 0:
            raise ToolError("%s index must be a positive integer" % prefix)
        chapter_index = int(index)
        if chapter_index in seen_indices:
            raise ToolError("duplicate preview campaign chapter index: %d" % chapter_index)
        if previous_index is not None and chapter_index <= previous_index:
            raise ToolError("preview campaign chapter indices must be strictly increasing")
        seen_indices.add(chapter_index)
        previous_index = chapter_index

        for key in ("title", "short", "form", "landmark", "focus", "ability"):
            value = chapter.get(key)
            if not isinstance(value, str) or not value.strip():
                raise ToolError("%s %s must be nonempty" % (prefix, key))
        scene_note = chapter.get("scene_note", chapter.get("sceneNote"))
        if not isinstance(scene_note, str) or not scene_note.strip():
            raise ToolError("%s scene_note or sceneNote must be nonempty" % prefix)
        forms.add(str(chapter["form"]).strip().casefold())

        motif = chapter.get("motif")
        backdrop_shapes = chapter.get("backdrop_shapes")
        if (
            (not isinstance(motif, str) or not motif.strip())
            and (not isinstance(backdrop_shapes, list) or not backdrop_shapes)
        ):
            raise ToolError(
                "%s needs a motif or backdrop_shapes for a readable scene silhouette"
                % prefix
            )
        if backdrop_shapes is not None and not isinstance(backdrop_shapes, list):
            raise ToolError("%s backdrop_shapes must be a list" % prefix)

        palette = chapter.get("palette")
        if (
            not isinstance(palette, list)
            or len(palette) < 3
            or len(palette) > 8
            or any(not isinstance(color, str) or not color_re.fullmatch(color) for color in palette)
        ):
            raise ToolError("%s palette must contain 3 to 8 #RRGGBB colors" % prefix)

        start_x = chapter.get("start_x")
        end_x = chapter.get("end_x")
        if not _is_number(start_x) or not _is_number(end_x):
            raise ToolError("%s start_x and end_x must be numeric" % prefix)
        start = float(start_x)
        end = float(end_x)
        if start < 0.0 or end <= start:
            raise ToolError("%s must have 0 <= start_x < end_x" % prefix)
        if previous_end is not None and start < previous_end:
            raise ToolError("preview campaign chapter ranges must not overlap")
        previous_end = end
        max_end = max(max_end, end)

        cell_ids = chapter.get("cells")
        if (
            not isinstance(cell_ids, list)
            or not cell_ids
            or any(
                not isinstance(cell_id, str)
                or not STABLE_ID_RE.fullmatch(cell_id)
                for cell_id in cell_ids
            )
        ):
            raise ToolError("%s cells must contain stable cell IDs" % prefix)
        for cell_id in cell_ids:
            if cell_id in seen_cell_ids:
                raise ToolError("preview campaign cell belongs to multiple chapters: %s" % cell_id)
            seen_cell_ids.add(cell_id)
            chapter_by_cell[cell_id] = chapter_index

    minimum_unique_forms = max(2, (len(chapters) * 3 + 3) // 4)
    if len(forms) < minimum_unique_forms:
        raise ToolError(
            "preview campaign chapters need distinct traversal silhouettes; "
            "at least %d unique form values are required" % minimum_unique_forms
        )

    selected_cells = selected_candidate.get("cells", [])
    selected_cell_ids = {
        cell.get("id")
        for cell in selected_cells
        if isinstance(cell, dict) and isinstance(cell.get("id"), str)
    }
    if selected_cell_ids != seen_cell_ids:
        missing = sorted(selected_cell_ids - seen_cell_ids)
        extra = sorted(seen_cell_ids - selected_cell_ids)
        details = []
        if missing:
            details.append("unassigned: %s" % ", ".join(missing))
        if extra:
            details.append("unknown: %s" % ", ".join(extra))
        raise ToolError(
            "preview campaign chapter cells must exactly cover the selected candidate (%s)"
            % "; ".join(details)
        )
    for cell in selected_cells:
        cell_id = cell.get("id")
        declared_chapter = cell.get("chapter_index")
        if declared_chapter is not None and (
            not _is_int(declared_chapter)
            or int(declared_chapter) != chapter_by_cell.get(cell_id)
        ):
            raise ToolError(
                "preview cell %s chapter_index does not match campaign chapter membership"
                % cell_id
            )
    world_width = float(selected_candidate["world"]["width"])
    if world_width < max_end:
        raise ToolError("selected candidate world width does not cover all campaign chapters")


def _validate_preview_source_data(data: Any) -> Dict[str, Any]:
    if not isinstance(data, dict):
        raise ToolError("preview data root must be a JSON object")
    if data.get("schema_version") != PREVIEW_SCHEMA_VERSION:
        raise ToolError(
            "preview data schema_version must be %d" % PREVIEW_SCHEMA_VERSION
        )
    act_id = data.get("act_id")
    if not isinstance(act_id, str) or not ACT_ID_RE.fullmatch(act_id):
        raise ToolError("preview data act_id must be a stable lowercase identifier")
    for key in ("title", "revision", "selected_candidate_id"):
        value = data.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ToolError("preview data %s must be a nonempty string" % key)

    player = data.get("player")
    if not isinstance(player, dict):
        raise ToolError("preview data player must be an object")
    for key in (
        "width",
        "height",
        "run_speed",
        "jump_height",
        "jump_distance",
        "attack_reach",
    ):
        value = player.get(key)
        if not _is_number(value) or float(value) <= 0.0:
            raise ToolError("preview player %s must be greater than zero" % key)
    for key in ("spawn_x", "spawn_y"):
        if not _is_number(player.get(key)):
            raise ToolError("preview player %s must be numeric" % key)
    visual_keys = ("visual_frame_width", "visual_frame_height", "visual_scale")
    if any(key in player for key in visual_keys):
        for key in visual_keys:
            value = player.get(key)
            if not _is_number(value) or float(value) <= 0.0:
                raise ToolError("preview player %s must be greater than zero" % key)
    sprite_data_uri = player.get("sprite_data_uri")
    if sprite_data_uri is not None and (
        not isinstance(sprite_data_uri, str)
        or not re.match(r"^data:image/(?:png|jpeg|webp);base64,", sprite_data_uri)
    ):
        raise ToolError(
            "preview player sprite_data_uri must be an embedded PNG, JPEG, or WebP data URI"
        )

    _validate_preview_review_config(data)

    camera = data.get("camera")
    if not isinstance(camera, dict):
        raise ToolError("preview data camera must be an object")
    for key in ("width", "height"):
        value = camera.get(key)
        if not _is_number(value) or float(value) <= 0.0:
            raise ToolError("preview camera %s must be greater than zero" % key)

    candidates = data.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise ToolError("preview data candidates must be a nonempty list")
    seen: Set[str] = set()
    selected = data["selected_candidate_id"]
    for index, candidate in enumerate(candidates):
        prefix = "preview candidate %d" % index
        if not isinstance(candidate, dict):
            raise ToolError("%s must be an object" % prefix)
        candidate_id = candidate.get("id")
        if (
            not isinstance(candidate_id, str)
            or not STABLE_ID_RE.fullmatch(candidate_id)
        ):
            raise ToolError("%s id must be a stable identifier" % prefix)
        if candidate_id in seen:
            raise ToolError("duplicate preview candidate id: %s" % candidate_id)
        seen.add(candidate_id)
        label = candidate.get("label")
        if not isinstance(label, str) or not label.strip():
            raise ToolError("%s label must be nonempty" % prefix)
        world = candidate.get("world")
        if not isinstance(world, dict):
            raise ToolError("%s world must be an object" % prefix)
        for key in ("width", "height"):
            value = world.get(key)
            if not _is_number(value) or float(value) <= 0.0:
                raise ToolError(
                    "%s world %s must be greater than zero" % (prefix, key)
                )
        cells = candidate.get("cells")
        if not isinstance(cells, list) or not cells:
            raise ToolError("%s cells must be a nonempty list" % prefix)
        platforms = candidate.get("platforms")
        if not isinstance(platforms, list) or not platforms:
            raise ToolError("%s platforms must be a nonempty list" % prefix)
        for collection in (
            "one_way_platforms",
            "walls",
            "hazards",
            "enemies",
            "bosses",
            "checkpoints",
            "rewards",
            "routes",
        ):
            if not isinstance(candidate.get(collection), list):
                raise ToolError("%s %s must be a list" % (prefix, collection))
    if selected not in seen:
        raise ToolError(
            "selected_candidate_id %r does not match a preview candidate" % selected
        )
    selected_candidate = next(
        candidate for candidate in candidates if candidate.get("id") == selected
    )
    _validate_campaign_preview_data(data, selected_candidate)
    return data


def _load_preview_sprite(path_value: Optional[str]) -> Tuple[str, Optional[str]]:
    if not path_value:
        return "", None
    path = Path(path_value).expanduser()
    try:
        payload = path.read_bytes()
    except FileNotFoundError as exc:
        raise ToolError("player preview sprite not found: %s" % path) from exc
    if not payload:
        raise ToolError("player preview sprite is empty: %s" % path)
    if len(payload) > MAX_PREVIEW_SPRITE_BYTES:
        raise ToolError(
            "player preview sprite exceeds the %d byte limit"
            % MAX_PREVIEW_SPRITE_BYTES
        )
    if payload.startswith(b"\x89PNG\r\n\x1a\n"):
        media_type = "image/png"
    elif payload.startswith(b"\xff\xd8\xff"):
        media_type = "image/jpeg"
    elif len(payload) >= 12 and payload[:4] == b"RIFF" and payload[8:12] == b"WEBP":
        media_type = "image/webp"
    else:
        raise ToolError("player preview sprite must be PNG, JPEG, or WebP")
    digest = hashlib.sha256(payload).hexdigest()
    encoded = base64.b64encode(payload).decode("ascii")
    return "data:%s;base64,%s" % (media_type, encoded), digest


def _render_preview_document(
    data: Dict[str, Any],
    data_sha256: str,
    sprite_data_uri: str = "",
) -> str:
    try:
        template = PREVIEW_TEMPLATE_PATH.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ToolError(
            "HTML preview template not found: %s" % PREVIEW_TEMPLATE_PATH
        ) from exc
    if (
        PREVIEW_DATA_MARKER not in template
        or PREVIEW_HASH_MARKER not in template
        or PREVIEW_SPRITE_MARKER not in template
    ):
        raise ToolError("HTML preview template is missing its data markers")
    serialized = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    serialized = serialized.replace("</", "<\\/")
    return (
        template.replace(PREVIEW_DATA_MARKER, serialized)
        .replace(PREVIEW_HASH_MARKER, data_sha256)
        .replace(PREVIEW_SPRITE_MARKER, sprite_data_uri)
    )


def render_preview(args: argparse.Namespace) -> int:
    data_path = Path(args.data).expanduser()
    try:
        data_bytes = data_path.read_bytes()
    except FileNotFoundError as exc:
        raise ToolError("preview data not found: %s" % data_path) from exc
    try:
        data = json.loads(data_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ToolError("invalid UTF-8 JSON preview data: %s" % exc) from exc
    _validate_preview_source_data(data)
    digest = hashlib.sha256(data_bytes).hexdigest()
    sprite_data_uri, sprite_digest = _load_preview_sprite(args.player_sprite)
    output = Path(args.output).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        _render_preview_document(data, digest, sprite_data_uri),
        encoding="utf-8",
    )
    print("Rendered interactive HTML scene preview: %s" % output)
    print("Preview data SHA-256: %s" % digest)
    if sprite_digest is not None:
        print("Static player sprite SHA-256: %s" % sprite_digest)
    print(
        "Show this exact revision to the user. Do not begin Godot implementation "
        "until the user explicitly approves this hash."
    )
    return 0


def initialize_package(args: argparse.Namespace) -> int:
    if not ACT_ID_RE.fullmatch(args.act_id):
        raise ToolError(
            "act-id must use lowercase letters, digits, dots, underscores, or hyphens"
        )
    if args.viewport_width <= 0.0 or args.viewport_height <= 0.0:
        raise ToolError("viewport dimensions must be greater than zero")
    source_scene = args.source_scene or ""
    if args.task_mode == "redesign" and not source_scene:
        raise ToolError("source-scene is required in redesign mode")
    if source_scene and source_scene == args.redesign_scene:
        raise ToolError("source-scene and output-scene must differ")

    output = Path(args.output).expanduser()
    if output.exists() and not output.is_dir():
        raise ToolError("output exists and is not a directory: %s" % output)
    output.mkdir(parents=True, exist_ok=True)
    conflicts = [name for name in SCAFFOLD_FILES if (output / name).exists()]
    if conflicts and not args.force:
        raise ToolError(
            "refusing to overwrite scaffold files without --force: %s"
            % ", ".join(conflicts)
        )

    manifest = build_manifest(
        args.act_id,
        source_scene,
        args.redesign_scene,
        args.viewport_width,
        args.viewport_height,
        args.task_mode,
    )
    (output / "act_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    for name, content in _scaffold_texts(
        args.act_id, source_scene, args.redesign_scene, args.task_mode
    ).items():
        (output / name).write_text(content, encoding="utf-8")

    preview_data = _build_preview_scaffold_data(
        args.act_id,
        args.viewport_width,
        args.viewport_height,
    )
    preview_data_bytes = (
        json.dumps(preview_data, ensure_ascii=False, indent=2) + "\n"
    ).encode("utf-8")
    (output / "scene_preview_data.json").write_bytes(preview_data_bytes)
    preview_digest = hashlib.sha256(preview_data_bytes).hexdigest()
    (output / "scene_preview.html").write_text(
        _render_preview_document(preview_data, preview_digest),
        encoding="utf-8",
    )

    cell = manifest["cells"][0]
    with (output / "beat_sheet.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(
            (
                "cell_id",
                "order",
                "purpose",
                "decision",
                "primary_mechanic",
                "teaching_stage",
                "environment_story_beat",
                "landmark",
                "enemy_roles",
                "boss_foreshadowing",
                "boss_encounter",
                "start_x",
                "end_x",
                "pressure",
                "threat_count",
                "checkpoint",
                "recovery",
                "exit_cue",
            )
        )
        writer.writerow(
            (
                cell["id"],
                cell["order"],
                cell["purpose"],
                cell["decision"],
                cell["primary_mechanic"],
                cell["teaching_stage"],
                cell["environment_story_beat"],
                cell["landmark"],
                "|".join(cell["enemy_roles"]),
                "|".join(cell["boss_foreshadowing"]),
                str(cell["boss_encounter"]).lower(),
                cell["start_x"],
                cell["end_x"],
                cell["pressure"],
                len(cell["threats"]),
                str(cell["checkpoint"]).lower(),
                str(cell["recovery_after"]).lower(),
                cell["exit_cue"],
            )
        )

    with (output / "jump_envelope.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        csv.writer(handle).writerow(
            (
                "trial_id",
                "input_profile",
                "seed",
                "tick_rate",
                "start_x",
                "start_y",
                "apex_x",
                "apex_y",
                "landing_x",
                "landing_y",
                "airtime_s",
                "apex_height",
                "horizontal_distance",
                "landing_success",
                "collision_surface",
                "trace_path",
                "notes",
            )
        )

    with (output / "playtest_log.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        csv.writer(handle).writerow(
            (
                "session_id",
                "build_id",
                "seed",
                "cell_id",
                "event_type",
                "world_x",
                "world_y",
                "elapsed_s",
                "source_id",
                "checkpoint_id",
                "route_id",
                "retry_count",
                "details_json",
            )
        )

    with (output / "roster_boss_matrix.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        csv.writer(handle).writerow(
            (
                "content_id",
                "content_type",
                "role_or_phase",
                "source_path",
                "player_decision",
                "terrain_or_arena_synergy",
                "telegraph",
                "counterplay",
                "introduction_cell",
                "combination_cell",
                "exam_cell",
                "notes",
            )
        )

    print("Initialized ACT design package: %s" % output)
    for name in SCAFFOLD_FILES:
        print("  %s" % name)
    print(
        "The scaffold intentionally fails the plan gate until game context, "
        "source audit when applicable, candidate selection, and beat-sheet "
        "evidence are authored."
    )
    print(
        "Before Godot implementation, author scene_preview_data.json, render the "
        "interactive HTML preview, show it to the user, and record explicit approval."
    )
    return 0


def validate_manifest_data(
    manifest: Any, phase_override: Optional[str] = None
) -> Tuple[List[Finding], ManifestValidator]:
    validator = ManifestValidator(phase_override=phase_override)
    return validator.validate(manifest), validator


def _resolve_manifest_artifact_path(
    raw_path: Any,
    manifest_path: Path,
) -> Optional[Path]:
    if not isinstance(raw_path, str) or not raw_path.strip():
        return None
    candidate = Path(raw_path).expanduser()
    if candidate.is_absolute():
        return candidate
    relative_candidates = (
        manifest_path.parent / candidate,
        Path.cwd() / candidate,
    )
    for resolved in relative_candidates:
        if resolved.exists():
            return resolved
    return relative_candidates[0]


def _load_manifest(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ToolError("manifest not found: %s" % path) from exc
    except json.JSONDecodeError as exc:
        raise ToolError(
            "invalid JSON in %s at line %d column %d: %s"
            % (path, exc.lineno, exc.colno, exc.msg)
        ) from exc


def _severity_counts(findings: Iterable[Finding]) -> Dict[str, int]:
    counts = {"error": 0, "warning": 0, "info": 0}
    for finding in findings:
        counts[finding.severity] = counts.get(finding.severity, 0) + 1
    return counts


def _markdown_escape(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def render_report(
    manifest_path: Path,
    findings: Sequence[Finding],
    validator: ManifestValidator,
) -> str:
    counts = _severity_counts(findings)
    result = _result_label(counts)
    lines = [
        "# ACT validation report",
        "",
        "- Manifest: `%s`" % manifest_path,
        "- Task mode: `%s`" % validator.task_mode,
        "- Phase: `%s`" % validator.phase,
        "- HTML preview status: `%s`" % validator.preview_status,
        "- Explicit user approval: `%s`"
        % ("yes" if validator.preview_approved else "no"),
        "- Result: **%s**" % result,
        "- Errors: %d" % counts["error"],
        "- Warnings: %d" % counts["warning"],
        "",
        "## Derived geometry limits",
        "",
        "- Normal main-route jump: %s"
        % _format_optional(validator.normal_jump_limit),
        "- Hard main-route jump: %s"
        % _format_optional(validator.hard_jump_limit),
        "- Minimum ordinary landing width: %s"
        % _format_optional(validator.min_landing_width),
        "",
        "## Findings",
        "",
    ]
    if findings:
        lines.extend(
            [
                "| Severity | Code | Location | Message |",
                "| --- | --- | --- | --- |",
            ]
        )
        for finding in findings:
            lines.append(
                "| %s | `%s` | `%s` | %s |"
                % (
                    _markdown_escape(finding.severity.upper()),
                    _markdown_escape(finding.code),
                    _markdown_escape(finding.location),
                    _markdown_escape(finding.message),
                )
            )
    else:
        lines.append("No findings.")
    lines.append("")
    return "\n".join(lines)


def _format_optional(value: Optional[float]) -> str:
    return "pending measurement" if value is None else "%.3f" % value


def _result_label(counts: Dict[str, int]) -> str:
    if counts["error"]:
        return "FAIL"
    if counts["warning"]:
        return "PASS WITH WARNINGS"
    return "PASS"


def validate_package(args: argparse.Namespace) -> int:
    manifest_path = Path(args.manifest).expanduser()
    manifest = _load_manifest(manifest_path)
    findings, validator = validate_manifest_data(manifest, args.phase)
    if isinstance(manifest, dict):
        validator.validate_preview_artifacts(manifest, manifest_path)
    counts = _severity_counts(findings)

    report = render_report(manifest_path, findings, validator)
    if args.report:
        report_path = Path(args.report).expanduser()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report, encoding="utf-8")
        print("Wrote validation report: %s" % report_path)

    print(
        "Validation %s: %d error(s), %d warning(s), mode=%s, phase=%s"
        % (
            _result_label(counts),
            counts["error"],
            counts["warning"],
            validator.task_mode,
            validator.phase,
        )
    )
    for finding in findings:
        print(
            "%s %s %s: %s"
            % (
                finding.severity.upper(),
                finding.code,
                finding.location,
                finding.message,
            )
        )
    if counts["error"] or (args.strict and counts["warning"]):
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Create and validate evidence-backed design packages for Godot 2D ACT maps."
        )
    )
    parser.add_argument(
        "--version",
        action="version",
        version="act-map-tool schema-%d" % SCHEMA_VERSION,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser(
        "init", help="Create a protected ACT design-package scaffold."
    )
    init_parser.add_argument("--output", required=True, help="Output directory.")
    init_parser.add_argument("--act-id", required=True, help="Stable lowercase ACT ID.")
    init_parser.add_argument(
        "--mode",
        dest="task_mode",
        choices=VALID_TASK_MODES,
        default="redesign",
        help="Generate a new ACT or redesign an existing one (default: redesign).",
    )
    init_parser.add_argument(
        "--source-scene",
        help="Current formal Godot scene path; required only in redesign mode.",
    )
    init_parser.add_argument(
        "--output-scene",
        "--redesign-scene",
        dest="redesign_scene",
        required=True,
        help="Protected generated/redesign greybox Godot scene path.",
    )
    init_parser.add_argument(
        "--viewport-width", required=True, type=float, help="Logical viewport width."
    )
    init_parser.add_argument(
        "--viewport-height", required=True, type=float, help="Logical viewport height."
    )
    init_parser.add_argument(
        "--force",
        action="store_true",
        help="Replace only known scaffold files in the exact output directory.",
    )
    init_parser.set_defaults(handler=initialize_package)

    preview_parser = subparsers.add_parser(
        "preview",
        help="Render a standalone interactive HTML scene preview from authored JSON.",
    )
    preview_parser.add_argument(
        "--data",
        required=True,
        help="Path to the authored scene_preview_data.json.",
    )
    preview_parser.add_argument(
        "--output",
        required=True,
        help="Output path for the standalone scene_preview.html.",
    )
    preview_parser.add_argument(
        "--player-sprite",
        help=(
            "Optional small PNG, JPEG, or WebP static player image embedded only "
            "as a review proxy."
        ),
    )
    preview_parser.set_defaults(handler=render_preview)

    validate_parser = subparsers.add_parser(
        "validate", help="Validate an ACT manifest and optional evidence gate."
    )
    validate_parser.add_argument(
        "--manifest", required=True, help="Path to act_manifest.json."
    )
    validate_parser.add_argument(
        "--phase",
        choices=VALID_PHASES,
        help="Override the manifest phase for this validation run.",
    )
    validate_parser.add_argument(
        "--report", help="Optional Markdown report output path."
    )
    validate_parser.add_argument(
        "--strict", action="store_true", help="Treat warnings as failures."
    )
    validate_parser.set_defaults(handler=validate_package)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
        return int(args.handler(args))
    except ToolError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2
    except OSError as exc:
        print("ERROR: filesystem operation failed: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
