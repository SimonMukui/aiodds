import sys

sys.path.insert(0, r"C:\Users\Pace\Documents\AIOdds\backend")
from orchestration.reporting.report_validator import validate_report

# Validate basketball evaluation
with open(r"C:\Users\Pace\Documents\AIOdds\backend\orchestration\reporting\basketball_evaluation.md") as f:
    result = validate_report(f.read(), "baseline_evaluation")
    for _v in result["violations"]:
        pass


# Validate cricket evaluation
with open(r"C:\Users\Pace\Documents\AIOdds\backend\orchestration\reporting\cricket_evaluation.md") as f:
    result = validate_report(f.read(), "baseline_evaluation")
    for _v in result["violations"]:
        pass


# Validate volleyball evaluation
with open(r"C:\Users\Pace\Documents\AIOdds\backend\orchestration\reporting\volleyball_evaluation.md") as f:
    result = validate_report(f.read(), "baseline_evaluation")
    for _v in result["violations"]:
        pass
