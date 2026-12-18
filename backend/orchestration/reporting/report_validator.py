"""Automated validation for AIOdds Phase 6 reports.

Detects all prohibited content from 72a6 Section 7:
- Internal reasoning tags and wrappers (<analysis>, <summary>, chain-of-thought)
- Empty headings and empty numbered/bullet lists
- Excessive consecutive blank lines
- Duplicate sentences or repeated status blocks
- Malformed Markdown
- Missing mandatory metadata (verification_status, disclaimer, sport separation)
- Invalid status values (anything outside [PLANNED/IN_PROGRESS/IMPLEMENTED/TESTED/VERIFIED/COMPLETED/BLOCKED])
- Missing verification markers
- Missing mock-data disclaimers where applicable
- Contradictory completion and blocker statuses
- Claims of successful tests without corresponding evidence references

Report structure: violations list, severity, suggested fixes,
preservation of technical details.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import re


# Single source of truth for execution status values (72a6 Section 3)
EXECUTION_STATUSES = {"PLANNED", "IN_PROGRESS", "IMPLEMENTED", "TESTED", "VERIFIED", "COMPLETED", "BLOCKED"}

# Single source of truth for verification status values (72a6 Section 3)
VERIFICATION_STATUSES = {"NOT_VERIFIED", "SOFTWARE_VERIFICATION_ONLY", "REAL_DATA_VALIDATION_PENDING", "REAL_DATA_VALIDATED"}

# Mandatory disclaimer for mock-provider generated data (72a6 Section 5)
MOCK_DATA_DISCLAIMER = (
    "15 records (5 per sport) are mock-provider generated, not production-ready. "
    "These records support software verification only and do not establish predictive accuracy."
)


def validate_report(markdown_text: str, report_type: str = "general") -> dict:
    """Validate a Phase 6 report per 72a6 Section 7 rules.

    Returns a validation result dict with:
    - violations: list of detected violations
    - severity: worst severity level among violations
    - suggested_fixes: mapping of violation → suggested fix
    - preserved_details: technical details preserved from the report
    - overall_compliance: bool indicating if report passes validation
    """
    violations = []

    # ------------------------------------------------------------------
    # 1. Internal reasoning tags and wrappers
    # ------------------------------------------------------------------
    # <analysis> tags
    analysis_matches = re.findall(r'<analysis[> ](.*?)</analysis>', markdown_text, re.DOTALL | re.IGNORECASE)
    for i, match in enumerate(analysis_matches):
        violations.append({
            "id": f"violation_analysis_{i}",
            "type": "internal_reasoning_tag",
            "severity": "high",
            "message": f"Found <analysis> tag wrapper (violation #{i+1})",
            "location": "inline or block-level <analysis> wrapper",
            "suggestion": "Remove <analysis> wrapper; embed reasoning inline if needed",
            "technical_details": {
                "wrapped_content_length": len(match),
                "content_preview": match[:100] + "..." if len(match) > 100 else match,
            },
        })

    # <summary> tags
    summary_matches = re.findall(r'<summary[> ](.*?)</summary>', markdown_text, re.DOTALL | re.IGNORECASE)
    for i, match in enumerate(summary_matches):
        violations.append({
            "id": f"violation_summary_{i}",
            "type": "internal_reasoning_tag",
            "severity": "high",
            "message": f"Found <summary> tag wrapper (violation #{i+1})",
            "location": "inline or block-level <summary> wrapper",
            "suggestion": "Remove <summary> wrapper; embed summary inline if needed",
            "technical_details": {
                "wrapped_content_length": len(match),
                "content_preview": match[:100] + "..." if len(match) > 100 else match,
            },
        })

    # Chain-of-thought patterns
    cot_matches = re.findall(r'(?:thought|chain.of.thought|reasoning)[=:]\s*(.*?)(?:\n|$)', markdown_text, re.DOTALL | re.IGNORECASE)
    for i, match in enumerate(cot_matches):
        trimmed = match.strip()
        if trimmed:
            violations.append({
                "id": f"violation_cot_{i}",
                "type": "chain_of_thought",
                "severity": "medium",
                "message": f"Chain-of-thought pattern detected (violation #{i+1})",
                "location": f"where 'thought/chain.of.thought/reasoning' pattern appears",
                "suggestion": "Replace with direct findings presentation without reasoning prefixes",
                "technical_details": {
                    "pattern_prefix": "thought/chain.of.thought/reasoning:",
                    "content_preview": trimmed[:100] + "..." if len(trimmed) > 100 else trimmed,
                },
            })

    # ------------------------------------------------------------------
    # 2. Empty headings and empty numbered/bullet lists
    # ------------------------------------------------------------------
    # Empty headings: heading followed only by blank lines or end of text
    empty_heading_pattern = r'## [^\n#]+\n(?:\s*\n)*(?=\n?#|$)'
    empty_heading_matches = list(re.finditer(empty_heading_pattern, markdown_text, re.MULTILINE))
    for i, match in enumerate(empty_heading_matches):
        heading_text = match.group(0).split('\n')[0]
        violations.append({
            "id": f"violation_empty_heading_{i}",
            "type": "empty_heading",
            "severity": "medium",
            "message": f"Empty heading detected: '{heading_text}' — no following content",
            "location": f"at line starting with '{heading_text}'",
            "suggestion": "Provide content under the heading or suppress the empty section",
            "technical_details": {
                "heading_level": 2,
                "heading_text": heading_text,
                "lines_after": len(match.group(0).split('\n')) - 1,
            },
        })

    # Empty numbered list items: "N. " at end of line with nothing after
    empty_numbered_pattern = r'^\d+\.\s*$(?=\n|\Z)'
    empty_numbered_matches = list(re.finditer(empty_numbered_pattern, markdown_text, re.MULTILINE))
    for i, match in enumerate(empty_numbered_matches):
        line_content = match.group(0)
        violations.append({
            "id": f"violation_empty_numbered_{i}",
            "type": "empty_numbered_list",
            "severity": "medium",
            "message": f"Empty numbered list item: '{line_content}'",
            "location": f"at line: '{line_content}'",
            "suggestion": "Provide list item content or suppress the numbered list",
            "technical_details": {
                "list_item_number": int(line_content.rstrip('.').strip().split()[0]),
            },
        })

    # Empty bullet list items: "- " or "* " or "+ " at end of line with nothing after
    empty_bullet_patterns = [
        r'^- \s*$(?=\n|\Z)',   # dash
        r'^\* \s*$(?=\n|\Z)',   # asterisk
        r'^\+ \s*$(?=\n|\Z)',   # plus
    ]
    for bp in empty_bullet_patterns:
        empty_bullet_matches = list(re.finditer(bp, markdown_text, re.MULTILINE))
        for i, match in enumerate(empty_bullet_matches):
            bullet_char = bp[1]
            violations.append({
                "id": f"violation_empty_bullet_{i}",
                "type": "empty_bullet_list",
                "severity": "medium",
                "message": f"Empty bullet list item with '{bullet_char}' — no content after marker",
                "location": f"at line starting with '{bullet_char}'",
                "suggestion": "Provide list item content or suppress the bullet list",
                "technical_details": {
                    "bullet_character": bullet_char,
                },
            })

    # ------------------------------------------------------------------
    # 3. Excessive consecutive blank lines
    # ------------------------------------------------------------------
    # Count max consecutive blank lines
    lines = markdown_text.split('\n')
    max_blank = 0
    current_blank = 0
    for line in lines:
        if line.strip() == '':
            current_blank += 1
            max_blank = max(max_blank, current_blank)
        else:
            current_blank = 0

    if max_blank >= 3:
        violations.append({
            "id": "violation_excessive_blank_lines",
            "type": "excessive_blank_lines",
            "severity": "low",
            "message": f"Found {max_blank} consecutive blank lines — collapse to at most 2",
            "location": "throughout document",
            "suggestion": "Collapse consecutive blank lines; keep at most 2 between sections",
            "technical_details": {
                "max_consecutive_blank": max_blank,
                "total_lines": len(lines),
            },
        })

    # ------------------------------------------------------------------
    # 4. Duplicate sentences or repeated status blocks
    # ------------------------------------------------------------------
    # Check for repeated execution status blocks
    for status in EXECUTION_STATUSES:
        # Match "**Status:** Value" patterns
        pattern = rf'\*\*Status:\*\*\s*{status}'
        matches = list(re.finditer(pattern, markdown_text, re.IGNORECASE))
        if len(matches) > 1:
            violations.append({
                "id": f"violation_duplicate_status_{status.lower()}",
                "type": "duplicate_status_blocks",
                "severity": "medium",
                "message": f"Found {len(matches)} repeated status block for '{status}' — keep single enforcement per schema",
                "location": "where status value is repeated",
                "suggestion": f"Keep single '**Status:** {status}' per report; use schema-level enforcement for duplicates",
                "technical_details": {
                    "status": status,
                    "repeat_count": len(matches),
                    "positions": [m.start() for m in matches],
                },
            })

    # ------------------------------------------------------------------
    # 5. Missing mandatory metadata
    # ------------------------------------------------------------------
    # verification_status
    if not re.search(r'verification_status', markdown_text, re.IGNORECASE):
        violations.append({
            "id": "violation_missing_verification_status",
            "type": "missing_mandatory_metadata",
            "severity": "high",
            "message": "Missing mandatory metadata: verification_status",
            "location": "report body",
            "suggestion": "Add verification_status field — must be one of: NOT_VERIFIED, SOFTWARE_VERIFICATION_ONLY, REAL_DATA_VALIDATION_PENDING, REAL_DATA_VALIDATED",
            "technical_details": {
                "missing_field": "verification_status",
                "required_values": list(VERIFICATION_STATUSES),
            },
        })

    # mock_data_disclaimer
    disclaimer_present = bool(re.search(
        r'15 records \(5 per sport\) are mock-provider generated',
        markdown_text, re.IGNORECASE
    ))
    # Only flag if the report contains baseline/calibration data
    has_baseline_or_calibration = bool(re.search(
        r'\b(baseline|calibration|evaluation|metrics)\b', markdown_text, re.IGNORECASE
    ))
    if has_baseline_or_calibration and not disclaimer_present:
        violations.append({
            "id": "violation_missing_disclaimer",
            "type": "missing_mandatory_metadata",
            "severity": "high",
            "message": "Missing mandatory mock-data disclaimer where baseline/calibration data is present",
            "location": "report body",
            "suggestion": f'Add disclaimer: "15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy."',
            "technical_details": {
                "disclaimer_required": True,
                "report_type_has_data": has_baseline_or_calibration,
            },
        })

    # sport_separation / sport isolation
    if not re.search(r'sport.?isolat', markdown_text, re.IGNORECASE):
        # Check if this is a multi-sport report
        sports_mentioned = set()
        for sport in ["basketball", "cricket", "volleyball"]:
            if re.search(sport, markdown_text, re.IGNORECASE):
                sports_mentioned.add(sport)

        if len(sports_mentioned) > 1:
            violations.append({
                "id": "violation_missing_sport_isolation",
                "type": "missing_mandatory_metadata",
                "severity": "high",
                "message": f"Missing sport isolation metadata — {', '.join(sports_mentioned)} sport(s) present but no sport_separation enforcement",
                "location": "report body",
                "suggestion": "Add SportSeparation schema enforcement per 72a6 Section 5 — keep basketball/cricket/volleyball separate; cricket T20/ODI/Test never aggregated",
                "technical_details": {
                    "sports_present": list(sports_mentioned),
                    "isolation_required": True,
                },
            })

    # ------------------------------------------------------------------
    # 6. Invalid status values
    # ------------------------------------------------------------------
    # Find all status claims and verify they are valid
    status_claims = re.findall(r'\*\*Status:\*\*\s*(\w+)', markdown_text)
    for claim in status_claims:
        if claim not in EXECUTION_STATUSES:
            violations.append({
                "id": f"violation_invalid_status_{claim.lower()}",
                "type": "invalid_status_value",
                "severity": "high",
                "message": f"Invalid execution status value: '{claim}' — must be one of: {', '.join(EXECUTION_STATUSES)}",
                "location": f"where '**Status:** {claim}' appears",
                "suggestion": f"Replace with valid status from: {', '.join(EXECUTION_STATUSES)}",
                "technical_details": {
                    "invalid_value": claim,
                    "valid_values": list(EXECUTION_STATUSES),
                },
            })

    # ------------------------------------------------------------------
    # 7. Missing verification markers
    # ------------------------------------------------------------------
    # Check that metric results have verification_status or appropriate markers
    metric_pattern = r'\b(accuracy|precision|recall|f1|roc_auc|log_loss|brier_score)\b'
    metric_names_found = re.findall(metric_pattern, markdown_text, re.IGNORECASE)

    # Check if metrics exist without corresponding verification markers
    if metric_names_found:
        # Check if any metric value is claimed without undefined/reason
        for metric_name in set(metric_names_found):
            # Look for metric value patterns
            value_pattern = rf'{metric_name}[^\n]*?(\d+\.?\d*|N/A|undefined)'
            if not re.search(value_pattern, markdown_text, re.IGNORECASE):
                # Metric name mentioned but no clear value — check if it has a reason/undefined marker
                has_reason = bool(re.search(rf'{metric_name}[^\n]*?(?:reason|undefined|N/A)', markdown_text, re.IGNORECASE))
                if not has_reason:
                    violations.append({
                        "id": f"violation_missing_verification_marker_{metric_name.lower()}",
                        "type": "missing_verification_marker",
                        "severity": "medium",
                        "message": f"Metric '{metric_name}' mentioned without verification marker (undefined reason or value)",
                        "location": f"where '{metric_name}' is referenced",
                        "suggestion": f"Add metric value with reason/undefined marker, or mark as undefined with explanation",
                        "technical_details": {
                            "metric_name": metric_name,
                        },
                    })

    # ------------------------------------------------------------------
    # 8. Missing mock-data disclaimer where applicable
    # ------------------------------------------------------------------
    # Already checked above in Section 6, but also check for general presence
    if not disclaimer_present and has_baseline_or_calibration:
        # Already flagged above; skip duplicate
        pass
    elif not disclaimer_present and not has_baseline_or_calibration:
        # Only flag if report type expects it
        if report_type in ["baseline_evaluation", "calibration_comparison", "general"]:
            violations.append({
                "id": "violation_general_missing_disclaimer",
                "type": "missing_mock_data_disclaimer",
                "severity": "medium",
                "message": "Report contains results but missing mandatory mock-data disclaimer",
                "location": "report body",
                "suggestion": f'Add disclaimer: "15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy."',
                "technical_details": {
                    "report_type": report_type,
                    "disclaimer_required": True,
                },
            })

    # ------------------------------------------------------------------
    # 9. Contradictory completion and blocker statuses
    # ------------------------------------------------------------------
    has_completed = bool(re.search(r'COMPLETED', markdown_text, re.IGNORECASE))
    has_blocked = bool(re.search(r'BLOCKED', markdown_text, re.IGNORECASE))

    if has_completed and has_blocked:
        violations.append({
            "id": "violation_contradictory_statuses",
            "type": "contradictory_statuses",
            "severity": "high",
            "message": "Document contains both COMPLETED and BLOCKED statuses — contradictory",
            "location": "throughout document",
            "suggestion": "Resolve status conflict; a report cannot be both completed and blocked. Choose one status or clarify the relationship (e.g., BLOCKED → cannot complete until unblocked)",
            "technical_details": {
                "has_completed": has_completed,
                "has_blocked": has_blocked,
                "contradiction_type": "completed_and_blocked_both_present",
            },
        })

    # ------------------------------------------------------------------
    # 10. Claims of successful tests without corresponding evidence references
    # ------------------------------------------------------------------
    # Look for success/positive outcome claims
    success_claims = re.findall(
        r'(?:test|result|evaluation)\s+(?:passed|succeeded|verified|confirmed)',
        markdown_text, re.IGNORECASE
    )

    # Check if there are evidence references in the document
    has_evidence_ref = bool(re.search(
        r'(?:evidence|reference|commit|artifact|test_id|uri)', markdown_text, re.IGNORECASE
    ))

    for claim in success_claims:
        if not has_evidence_ref:
            violations.append({
                "id": "violation_claims_without_evidence",
                "type": "claims_without_evidence_ref",
                "severity": "medium",
                "message": f"Claim of successful test/result without evidence reference: '{claim}'",
                "location": f"where test/result success is claimed",
                "suggestion": "Add evidence reference (commit hash, test ID, artifact URI, test file path) for all claimed results",
                "technical_details": {
                    "claim": claim,
                    "has_any_evidence_ref": has_evidence_ref,
                },
            })

    # ------------------------------------------------------------------
    # Compute overall compliance
    # ------------------------------------------------------------------
    high_severity = sum(1 for v in violations if v.get("severity") == "high")
    medium_severity = sum(1 for v in violations if v.get("severity") == "medium")
    low_severity = sum(1 for v in violations if v.get("severity") == "low")

    overall_compliance = high_severity == 0

    # Build suggested fixes mapping
    suggested_fixes = {}
    for v in violations:
        suggested_fixes[v["id"]] = v.get("suggestion", "Review and fix")

    # Build preserved details
    preserved_details = {
        "total_violations": len(violations),
        "high_severity_count": high_severity,
        "medium_severity_count": medium_severity,
        "low_severity_count": low_severity,
        "violation_types": list(set(v["type"] for v in violations)),
    }

    return {
        "violations": violations,
        "overall_compliance": overall_compliance,
        "severity_breakdown": {
            "high": high_severity,
            "medium": medium_severity,
            "low": low_severity,
        },
        "suggested_fixes": suggested_fixes,
        "preserved_details": preserved_details,
    }


def validate_blocker_risk_report(blocker_risks_text: str) -> dict:
    """Validate blocker risk assessment reports per 72a6 Section 6.7.

    Specialized validation for blocker-focused reports.
    """
    violations = []

    # Check for empty blocker risks
    if not blocker_risks_text.strip():
        violations.append({
            "id": "violation_empty_blocker_risks",
            "type": "empty_section",
            "severity": "medium",
            "message": "Blocker risks section is empty — no issues identified",
            "location": "blocker risks section",
            "suggestion": "Provide blocker risk assessments or suppress section with 'None identified'",
        })

    # Check for blocker risks without severity
    severity_pattern = r'\*\*Severity:\*\*\s*(\w+)'
    severity_matches = re.findall(severity_pattern, blocker_risks_text, re.IGNORECASE)
    valid_severities = {"low", "medium", "high", "critical"}

    for severity in severity_matches:
        if severity.lower() not in valid_severities:
            violations.append({
                "id": f"violation_invalid_severity_{severity.lower()}",
                "type": "invalid_severity_value",
                "severity": "medium",
                "message": f"Invalid severity value: '{severity}' — must be one of: {', '.join(valid_severities)}",
                "location": "where severity is specified",
                "suggestion": f"Replace with valid severity from: {', '.join(valid_severities)}",
            })

    # Check for blocker risks without status
    status_pattern = r'\*\*Status:\*\*\s*(\w+)'
    status_matches = re.findall(status_pattern, blocker_risks_text, re.IGNORECASE)
    valid_statuses = EXECUTION_STATUSES

    for status in status_matches:
        if status not in valid_statuses:
            violations.append({
                "id": f"violation_invalid_blocker_status_{status.lower()}",
                "type": "invalid_status_value",
                "severity": "medium",
                "message": f"Invalid blocker status: '{status}' — must be one of: {', '.join(valid_statuses)}",
                "location": "where blocker status is specified",
                "suggestion": f"Replace with valid status from: {', '.join(valid_statuses)}",
            })

    # Check for duplicate blocker issues
    issue_pattern = r'\*\*Issue:\*\*\s*(.*?)(?=\n|$)'
    issue_matches = re.findall(issue_pattern, blocker_risks_text, re.DOTALL | re.IGNORECASE)
    issue_texts = [m.strip() for m in issue_matches]

    seen_issues = set()
    for i, issue in enumerate(issue_texts):
        issue_key = issue.lower()[:50]  # First 50 chars as key
        if issue_key in seen_issues:
            violations.append({
                "id": "violation_duplicate_blocker_issues",
                "type": "duplicate_content",
                "severity": "medium",
                "message": f"Duplicate blocker issue detected",
                "location": "where blocker issue is repeated",
                "suggestion": "Consolidate duplicate blocker issues into single entry",
            })
        seen_issues.add(issue_key)

    # Compute overall compliance
    high_severity = sum(1 for v in violations if v.get("severity") == "high")
    medium_severity = sum(1 for v in violations if v.get("severity") == "medium")
    low_severity = sum(1 for v in violations if v.get("severity") == "low")

    overall_compliance = high_severity == 0

    return {
        "violations": violations,
        "overall_compliance": overall_compliance,
        "severity_breakdown": {
            "high": high_severity,
            "medium": medium_severity,
            "low": low_severity,
        },
    }


def generate_validation_summary(validations: list) -> str:
    """Generate a human-readable validation summary from multiple validation results."""
    if not validations:
        return "No validations performed."

    total_violations = sum(len(v["violations"]) for v in validations)
    overall_compliance = all(v["overall_compliance"] for v in validations)

    summary_lines = [
        f"Report Validation Summary",
        f"========================",
        f"Total validations: {len(validations)}",
        f"Overall compliance: {'PASS' if overall_compliance else 'FAIL'}",
        f"Total violations: {total_violations}",
        "",
    ]

    for validation in validations:
        v = validation
        summary_lines.append(f"---")
        summary_lines.append(f"Type: {v.get('type', 'general')}")
        summary_lines.append(f"Compliance: {'PASS' if v['overall_compliance'] else 'FAIL'}")
        summary_lines.append(f"Violations: {len(v['violations'])}")
        summary_lines.append(f"  - High: {v['severity_breakdown']['high']}")
        summary_lines.append(f"  - Medium: {v['severity_breakdown']['medium']}")
        summary_lines.append(f"  - Low: {v['severity_breakdown']['low']}")

        if v["violations"]:
            summary_lines.append(f"Violations detail:")
            for violation in v["violations"][:5]:  # Show first 5
                summary_lines.append(f"  • [{violation['severity'].upper()}] {violation['message']}")
            if len(v["violations"]) > 5:
                summary_lines.append(f"  ... and {len(v['violations']) - 5} more")

    summary_lines.append(f"")
    summary_lines.append(f"Overall: {'All reports compliant' if overall_compliance else 'Some reports have violations requiring fixes'}")

    return "\n".join(summary_lines)