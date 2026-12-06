"""One analysis run: load -> validate -> baseline gate -> detection (no Streamlit).

This module only connects the existing modules in order and stops at the first stage that
fails. It performs no calculations of its own. The uploaded bytes stay in memory.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

import pandas as pd

from qc_oot_monitor import detection, spc
from qc_oot_monitor.data_loader import DataLoadError, load_workbook
from qc_oot_monitor.detection import Category
from qc_oot_monitor.spc import GateResult
from qc_oot_monitor.validation import ValidationIssue, validate


class Stage(StrEnum):
    """Where the analysis stopped."""

    LOAD_FAILED = "LOAD_FAILED"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    GATE_FAILED = "GATE_FAILED"
    COMPLETE = "COMPLETE"


@dataclass(frozen=True)
class AnalysisResult:
    """Everything the app needs to display one analysis run."""

    stage: Stage
    load_error: str | None = None
    issues: tuple[ValidationIssue, ...] = ()
    data: pd.DataFrame | None = field(default=None, repr=False)
    gate: GateResult | None = None
    flags: pd.DataFrame | None = field(default=None, repr=False)

    @property
    def counts(self) -> dict[str, int]:
        """Monitoring rows per category (mutually exclusive) plus TOTAL."""
        result = {c.value: 0 for c in Category}
        if self.flags is not None:
            for category, n in self.flags["category"].value_counts().items():
                result[str(category)] = int(n)
        result["TOTAL"] = sum(result[c.value] for c in Category)
        return result

    @property
    def deviations(self) -> pd.DataFrame | None:
        """Monitoring rows that are not NORMAL, with their explanation."""
        if self.flags is None:
            return None
        return self.flags.loc[self.flags["category"] != Category.NORMAL.value]


def run_analysis(raw: bytes) -> AnalysisResult:
    """Run the full pipeline on the uploaded bytes. Never writes anything to disk."""
    try:
        data = load_workbook(raw)
    except DataLoadError as exc:
        return AnalysisResult(Stage.LOAD_FAILED, load_error=str(exc))

    issues = tuple(validate(data))
    if issues:
        return AnalysisResult(Stage.VALIDATION_FAILED, issues=issues, data=data)

    gate = spc.evaluate_baseline(data)
    if not gate.passed:
        return AnalysisResult(Stage.GATE_FAILED, data=data, gate=gate)

    flags = detection.detect_monitoring(data, gate)
    return AnalysisResult(Stage.COMPLETE, data=data, gate=gate, flags=flags)
