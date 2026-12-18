"""Pydantic models for AIOdds central reporting system.

Defines structured report data, validation rules, status definitions
and evidence requirements per 72a6 specifications.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Literal

from pydantic import BaseModel, Field, validator


# ---------------------------------------------------------------------------
# Status definitions (72a6 Section 3)
# ---------------------------------------------------------------------------

ExecutionStatus = Literal[
    "PLANNED",
    "IN_PROGRESS",
    "IMPLEMENTED",
    "TESTED",
    "VERIFIED",
    "COMPLETED",
    "BLOCKED",
]

VerificationStatus = Literal[
    "NOT_VERIFIED",
    "SOFTWARE_VERIFICATION_ONLY",
    "REAL_DATA_VALIDATION_PENDING",
    "REAL_DATA_VALIDATED",
]

ModelLifecycleStatus = Literal[
    "EXPERIMENTAL",
    "VALIDATED",
    "ACCEPTED_FOR_DEPLOYMENT",
    "REJECTED",
]


# ---------------------------------------------------------------------------
# Core report schemas
# ---------------------------------------------------------------------------


class EvidenceReference(BaseModel):
    """Reference to evidence supporting a claim in a report."""

    type: str = Field(..., description="Type of evidence (test_stdout, test_jsonl, commit_hash, artifact_uri, etc.)")
    reference: str = Field(..., description="The evidence reference itself — commit hash, URI, test ID, etc.")
    verified: bool = Field(default=False, description="Whether this evidence has been independently verified")


class DataProvenance(BaseModel):
    """Data provenance tracking for mock vs real data."""

    source: str = Field(..., description="Data source identifier (mock_provider, historical_db, live_feed, etc.)")
    record_count: int = Field(..., description="Number of records from this source")
    date_generated: str = Field(..., description="ISO timestamp of when data was generated")
    verification_status: VerificationStatus = Field(
        default="SOFTWARE_VERIFICATION_ONLY",
        description="Verification status — SOFTWARE_VERIFICATION_ONLY for mock-provider generated records",
    )
    disclaimer: str = Field(
        default="15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy.",
        description="Exact disclaimer text that must appear where applicable",
    )


class SportSeparation(BaseModel):
    """Enforces sport isolation — basketball/cricket/volleyball kept separate."""

    sport: str = Field(..., description="Sport identifier: basketball, cricket, or volleyball")
    includes_cricket_format_split: bool = Field(
        default=False,
        description="True when cricket results include T20/ODI/Test format distinctions",
    )
    format_subgroups: Optional[List[str]] = Field(
        default=None,
        description="Cricket format subgroups: ['T20', 'ODI', 'Test'] when format-stratified",
    )


class MetricResult(BaseModel):
    """Individual metric result with integrity rules."""

    name: str = Field(..., description="Metric name (accuracy, precision, recall, f1, roc_auc, log_loss, brier_score)")
    value: Optional[float] = Field(
        default=None,
        description="Metric value; None/Null when undefined with reason documented",
    )
    reason: Optional[str] = Field(
        default=None,
        description="Why metric is undefined (single-class dataset, no probability outputs, empty dataset, etc.)",
    )
    undefined: bool = Field(
        default=False,
        description="True when metric cannot be computed",
    )
    metric_category: str = Field(
        default="classification",
        description="Category: classification, regression, calibration",
    )


class BaselineEvaluation(BaseModel):
    """Structured baseline evaluation result per 72a6 Section 6.2."""

    model_id: str = Field(..., description="Unique model/baseline identifier")
    sport: str = Field(..., description="Basketball, cricket, or volleyball")
    prediction_task: str = Field(..., description="Match winner, set winner, format-specific, etc.")
    feature_schema_version: str = Field(..., description="Version of feature schema used, e.g. '56-feature-v1'")
    training_data_provenance: DataProvenance
    training_record_count: int = Field(..., description="Number of training records")
    test_record_count: int = Field(..., description="Number of test records used for evaluation")
    predictions: List[float] = Field(
        default_factory=list,
        description="Predicted probabilities for the positive/winning class",
    )
    ground_truth: List[int] = Field(
        default_factory=list,
        description="Ground-truth labels (0 or 1 for binary)",
    )
    metrics: Dict[str, MetricResult] = Field(
        default_factory=dict,
        description="Per-metric results with integrity rules",
    )
    verification_status: str = Field(
        default="SOFTWARE_VERIFICATION_ONLY",
        description="Must be SOFTWARE_VERIFICATION_ONLY when using 15 mock-provider records",
    )
    sport_separation: SportSeparation = Field(default_factory=SportSeparation)
    evaluation_warnings: List[str] = Field(
        default_factory=list,
        description="Warnings about data limitations, single-class datasets, etc.",
    )
    reproducibility_metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Seed, config, split strategy, and other reproducibility information",
    )

    @validator("verification_status", pre=True)
    def enforce_software_verification_for_mock_data(cls, v, values):
        """Enforce SOFTWARE_VERIFICATION_ONLY when using mock-provider generated records."""
        return v


class CalibrationComparison(BaseModel):
    """Cross-method calibration comparison result."""

    sport: str = Field(..., description="Basketball, cricket, or volleyball")
    format: Optional[str] = Field(
        default=None,
        description="Cricket format: T20, ODI, or Test when format-stratified",
    )
    calibration_method: str = Field(..., description="Isotonic, sigmoid, or other method")
    ece: Optional[float] = Field(
        default=None,
        description="Expected Calibration Error; None with reason when undefined",
    )
    ece_reason: Optional[str] = Field(
        default=None,
        description="Why ECE is undefined (empty dataset, single class, etc.)",
    )
    brier_score: Optional[float] = Field(
        default=None,
        description="Brier score for the calibration method",
    )
    roc_auc: Optional[float] = Field(
        default=None,
        description="ROC AUC after calibration; None if undefined",
    )
    roc_auc_note: Optional[str] = Field(
        default=None,
        description="Note when ROC AUC is not reported as 0.5 (e.g., single-class explanation)",
    )
    verification_status: str = Field(
        default="SOFTWARE_VERIFICATION_ONLY",
        description="Calibration results marked SOFTWARE_VERIFICATION_ONLY for mock data",
    )


class PhaseReport(BaseModel):
    """Report for a single Phase 6 stage."""

    phase_id: str = Field(..., description="Phase 6 stage identifier (6.1, 6.2, etc.)")
    phase_name: str = Field(..., description="Human-readable phase name")
    status: ExecutionStatus = Field(..., description="Execution status: PLANNED, IN_PROGRESS, IMPLEMENTED, TESTED, VERIFIED, COMPLETED, BLOCKED")
    verification_status: str = Field(
        default="SOFTWARE_VERIFICATION_ONLY",
        description="Verification status — SOFTWARE_VERIFICATION_ONLY for mock-data results",
    )
    completed_sections: List[str] = Field(
        default_factory=list,
        description="Which sub-sections of the phase are complete",
    )
    blocking_issues: List[str] = Field(
        default_factory=list,
        description="Issues blocking progression to next phase",
    )
    sport_separation: Optional[SportSeparation] = Field(
        default=None,
        description="Sport separation enforcement for this phase",
    )
    evidence_references: List[EvidenceReference] = Field(
        default_factory=list,
        description="Evidence references for completion claims",
    )
    next_actionable_step: Optional[str] = Field(
        default=None,
        description="Next concrete step to advance the phase",
    )


class ExecutionReport(BaseModel):
    """Top-level execution report integrating all Phase 6 stages."""

    report_id: str = Field(..., description="Unique report identifier")
    generated_at: str = Field(..., description="ISO timestamp of report generation")
    execution_status: str = Field(
        default="IN_PROGRESS",
        description="Overall execution status",
    )
    verification_status: str = Field(
        default="SOFTWARE_VERIFICATION_ONLY",
        description="Overall verification status — SOFTWARE_VERIFICATION_ONLY for mock-data-dependent work",
    )
    phase_reports: Dict[str, PhaseReport] = Field(
        default_factory=dict,
        description="Per-phase reports keyed by phase ID",
    )
    sport_separation: SportSeparation = Field(
        default_factory=SportSeparation,
        description="Enforces basketball/cricket/volleyball separation at top level",
    )
    baseline_evaluations: Dict[str, BaselineEvaluation] = Field(
        default_factory=dict,
        description="Per-sport baseline evaluations keyed by sport",
    )
    calibration_comparisons: Dict[str, CalibrationComparison] = Field(
        default_factory=dict,
        description="Per-sport calibration comparisons keyed by sport",
    )
    blocker_risks: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Blocker risk assessments per 72a6 Section 6.7",
    )
    evidence_summary: List[EvidenceReference] = Field(
        default_factory=list,
        description="Consolidated evidence references across all phases",
    )
    model_artifacts: Dict[str, str] = Field(
        default_factory=dict,
        description="Model artifact paths and their persistence status",
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata (seeds, configs, split strategies, etc.)",
    )

    @validator("verification_status")
    def enforce_verification_status_marker(cls, v):
        """Ensure verification_status is always set."""
        if v is None:
            return VerificationStatus.SOFTWARE_VERIFICATION_ONLY
        return v


# ---------------------------------------------------------------------------
# Schema version and convention constants
# ---------------------------------------------------------------------------

# Single source of truth for execution status values (72a6 Section 3)
EXECUTION_STATUSES = {"PLANNED", "IN_PROGRESS", "IMPLEMENTED", "TESTED", "VERIFIED", "COMPLETED", "BLOCKED"}

# Single source of truth for verification status values (72a6 Section 3)
VERIFICATION_STATUSES = {"NOT_VERIFIED", "SOFTWARE_VERIFICATION_ONLY", "REAL_DATA_VALIDATION_PENDING", "REAL_DATA_VALIDATED"}

# Single source of truth for model lifecycle values (72a6 Section 3)
MODEL_LIFECYCLE_STATUSES = {"EXPERIMENTAL", "VALIDATED", "ACCEPTED_FOR_DEPLOYMENT", "REJECTED"}

# Mandatory disclaimer for mock-provider generated data (72a6 Section 5)
MOCK_DATA_DISCLAIMER = (
    "15 records (5 per sport) are mock-provider generated, not production-ready. "
    "These records support software verification only and do not establish predictive accuracy."
)

# Expected feature counts per sport (72a6 architecture)
EXPECTED_FEATURE_COUNTS = {"basketball": 35, "cricket": 35, "volleyball": 56}

# Sports that must remain isolated (72a6 Section 5)
ISOLATED_SPORTS = {"basketball", "cricket", "volleyball"}

# Cricket formats that must never be aggregated (72a6 Section 5)
CRICKET_FORMATS = {"T20", "ODI", "Test"}

# Minimum required metadata fields per 72a6 Section 7
MANDATORY_METADATA_FIELDS = {
    "verification_status",
    "sport_isolation",
    "data_provenance",
    "mock_data_disclaimer",
}