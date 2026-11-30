"""Metrics Dashboard — single source of truth for enum-to-meaning mappings.

All metric literals are defined here. No other file should embed raw enum strings
for metric computations; import from this module instead.
"""
from app.enums import ContentStatus, JobStatus, ReviewDecision

# ---------- Content status --------------------------------------------------
STATUS_APPROVED = ContentStatus.approved
STATUS_DRAFT = ContentStatus.draft
STATUS_PENDING_REVIEW = ContentStatus.pending_review
STATUS_REJECTED = ContentStatus.rejected

# ---------- Review decisions ------------------------------------------------
DECISION_APPROVED = ReviewDecision.approved
DECISION_CHANGES_REQUESTED = ReviewDecision.changes_requested
DECISION_REJECTED = ReviewDecision.rejected

# ---------- Job statuses ----------------------------------------------------
JOB_STATUS_DONE = JobStatus.done
JOB_STATUS_FAILED = JobStatus.failed
# Terminal statuses (job has stopped running)
JOB_STATUS_TERMINAL = {JobStatus.done, JobStatus.failed}

# ---------- Tier-2: check_outcome string values (not an Enum, just a text col) --
CHECK_OUTCOME_PASSED = "passed"
CHECK_OUTCOME_AUTO_REJECTED = "auto_rejected"
CHECK_OUTCOME_NEEDS_HUMAN = "needs_human"

# ---------- Defaults --------------------------------------------------------
# Default look-back window in days when no date range is supplied
DEFAULT_DATE_RANGE_DAYS: int = 30

# Cache TTL for the /metrics/summary endpoint (seconds).  Set to 0 to disable.
METRICS_CACHE_TTL: int = 60
