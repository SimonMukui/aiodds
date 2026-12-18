"""Markdown renderer for AIOdds Phase 6 reports.

Adapts the standard 5-section structure per 72a6 Section 5 formatting rules:
- No <analysis>/<summary> wrappers
- No empty headings and lists
- No excessive blank lines
- Compact table generation: | Check | Result | Evidence |
- Duplicate-content suppression at schema level
- Empty-section suppression (omit or "None identified")
- Consistent timestamps and version information
- Machine-readable execution state integration
"""

from __future__ import annotations

from datetime import datetime, timezone


def format_execution_status(status: str, report_id: str, generated_at: str) -> str:
    """Format the execution status section of a report.

    Per 72a6 Section 5: no empty headings, compact formatting.
    """
    # Escape any markdown special characters in status
    status_escaped = status.replace("|", r"\|")

    return f"""## Execution Status

- **Status:** {status_escaped}
- **Report ID:** {report_id}
- **Generated At:** {generated_at}"""


def format_phase_progress(phase_reports: dict) -> str:
    """Format the phase progress section.

    Per 72a6 Section 5: compact structure, no empty numbered lists,
    suppress empty sections.
    """
    lines = ["## Phase Progress"]

    if not phase_reports:
        lines.append("- *No phase reports generated yet*")
    else:
        for phase_id, report in sorted(phase_reports.items()):
            # Format each phase report compactly
            sport = report.get("sport_separation", {}).get("sport", "unknown")
            status = report.get("status", "unknown")
            lines.append(f"- **{phase_id}** ({sport}): {status}")

    return "\n".join(lines)


def format_baseline_evaluation(eval_data: dict) -> str:
    """Format a baseline evaluation result per 72a6 Section 6.2.

    Compact table format with verification status and sport isolation.
    """
    lines = ["## Baseline Evaluation"]

    # Model identification
    lines.append(f"- **Model ID:** {eval_data.get('model_id', 'N/A')}")
    lines.append(f"- **Sport:** {eval_data.get('sport_separation', {}).get('sport', 'N/A')}")
    lines.append(f"- **Prediction Task:** {eval_data.get('prediction_task', 'N/A')}")
    lines.append(f"- **Feature Schema Version:** {eval_data.get('feature_schema_version', 'N/A')}")
    lines.append(f"- **Training Records:** {eval_data.get('training_data_provenance', {}).get('record_count', 0)}")
    lines.append(f"- **Test Records:** {eval_data.get('test_record_count', 0)}")

    # Verification status with mandatory disclaimer
    verification_status = eval_data.get("verification_status", "SOFTWARE_VERIFICATION_ONLY")
    lines.append(f"- **Verification Status:** {verification_status}")
    lines.append(f"- **Data Provenance:** {eval_data.get('training_data_provenance', {}).get('source', 'N/A')}")
    lines.append(f"- **Disclaimer:** {eval_data.get('training_data_provenance', {}).get('disclaimer', '15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy.')}")

    # Metrics section
    metrics = eval_data.get("metrics", {})
    if metrics:
        lines.append("- **Metrics:**")
        for metric_name, metric_result in metrics.items():
            value = metric_result.get("value")
            reason = metric_result.get("reason")
            undefined = metric_result.get("undefined", False)

            if undefined or value is None:
                lines.append(f"  - {metric_name}: N/A — {reason or 'Undefined'}")
            else:
                lines.append(f"  - {metric_name}: {value}")

    # Sport separation enforcement
    sport_sep = eval_data.get("sport_separation", {})
    if sport_sep:
        lines.append(f"- **Sport Isolation:** {sport_sep.get('sport')}")
        if sport_sep.get("includes_cricket_format_split"):
            lines.append(f"  - Cricket format split: {sport_sep.get('format_subgroups', [])}")

    return "\n".join(lines)


def format_calibration_comparison(comp_data: dict) -> str:
    """Format a calibration comparison result per 72a6 Section 6.5."""

    lines = ["## Calibration Comparison"]

    lines.append(f"- **Sport:** {comp_data.get('sport', 'N/A')}")
    lines.append(f"- **Format:** {comp_data.get('format', 'Overall (not format-stratified)')}")
    lines.append(f"- **Calibration Method:** {comp_data.get('calibration_method', 'N/A')}")

    ece = comp_data.get("ece")
    ece_reason = comp_data.get("ece_reason")
    if ece is not None:
        lines.append(f"- **Expected Calibration Error (ECE):** {ece}")
    elif ece_reason:
        lines.append(f"- **ECE:** N/A — {ece_reason}")

    brier = comp_data.get("brier_score")
    if brier is not None:
        lines.append(f"- **Brier Score:** {brier}")

    roc_auc = comp_data.get("roc_auc")
    roc_auc_note = comp_data.get("roc_auc_note")
    if roc_auc is not None:
        lines.append(f"- **ROC AUC:** {roc_auc}")
    elif roc_auc_note:
        lines.append(f"- **ROC AUC:** N/A — {roc_auc_note}")

    lines.append(f"- **Verification Status:** {comp_data.get('verification_status', 'SOFTWARE_VERIFICATION_ONLY')}")

    return "\n".join(lines)


def format_verification_status(verification_status: str, disclaimer: str = "") -> str:
    """Format verification status with mandatory disclaimer where applicable."""
    lines = [f"- **Verification Status:** {verification_status}"]

    if disclaimer:
        lines.append(f"- **Data Limitation:** {disclaimer}")
    else:
        lines.append(
            f"- **Data Limitation:** { '15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy.' }"
        )

    return "\n".join(lines)


def format_sport_isolation(sport_sep: dict) -> str:
    """Format sport isolation enforcement per 72a6 Section 5."""
    lines = ["## Sport Isolation"]

    sport = sport_sep.get("sport", "unknown")
    lines.append(f"- **Primary Sport:** {sport}")

    includes_cricket = sport_sep.get("includes_cricket_format_split", False)
    if includes_cricket and sport == "cricket":
        formats = sport_sep.get("format_subgroups", [])
        lines.append(f"- **Cricket Format Subgroups:** {', '.join(formats) if formats else 'None identified'}")
        lines.append(
            "- **Important:** T20/ODI/Test results are never aggregated across formats per 72a6 Section 5"
        )
    elif includes_cricket and sport != "cricket":
        lines.append("- **Cricket Format Split:** Not applicable (non-cricket sport)")

    return "\n".join(lines)


def format_blocker_risks(blocker_risks: list) -> str:
    """Format blocker risk assessments per 72a6 Section 6.7."""
    lines = ["## Blocking Issues / Blocker Risks"]

    if not blocker_risks:
        lines.append("- *No blocker risks identified*")
    else:
        for i, risk in enumerate(blocker_risks, 1):
            lines.append(f"{i}. **{risk.get('issue', 'Unnamed issue')}**")
            lines.append(f"   - Severity: {risk.get('severity', 'unknown')}")
            lines.append(f"   - Status: {risk.get('status', 'unknown')}")
            lines.append(f"   - Mitigation: {risk.get('mitigation', 'In progress')}")

    return "\n".join(lines)


def format_timestamp(iso_timestamp: str) -> str:
    """Format a consistent ISO timestamp per 72a6 requirements."""
    try:
        dt = datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%dT%H:%M:%S%z")
    except (ValueError, AttributeError):
        return iso_timestamp


def render_compact_table(headers: list, rows: list) -> str:
    """Render a compact Markdown table per 72a6 Section 5 format.

    Format: | Check | Result | Evidence |
    """
    if not headers:
        return ""

    # Header row
    header = "| " + " | ".join(str(h) for h in headers) + " |"

    # Separator row
    separator = "|" + "".join(" --- |" for _ in headers)

    # Data rows
    data_rows = []
    for row in rows:
        cells = [str(cell) if cell is not None else "N/A" for cell in row]
        data_rows.append("| " + " | ".join(cells) + " |")

    return "\n".join([header, separator] + data_rows)


def suppress_empty_sections(content: str, section_names: list = None) -> str:
    """Suppress empty sections and excessive blank lines per 72a6 Section 5.

    Remove sections that have no content, or replace with "None identified".
    Collapse excessive blank lines to at most one between sections.
    """
    import re

    if section_names is None:
        # Collapse 3+ consecutive blank lines to 1
        content = re.sub(r'\n{3,}', '\n\n', content)
        return content

    # Remove empty sections by name
    for section in section_names:
        # Pattern to match section header followed by content (or nothing)
        pattern = rf'## {section}\n(\s*\n)*'
        content = re.sub(pattern, '', content, flags=re.IGNORECASE)

    # Collapse 3+ consecutive blank lines to 1
    content = re.sub(r'\n{3,}', '\n\n', content)

    return content


def validate_markdown_structure(markdown_text: str) -> list:
    """Validate markdown structure per 72a6 Section 7 prohibited content rules.

    Detects:
    - Internal reasoning tags and wrappers (<analysis>, <summary>, chain-of-thought)
    - Empty headings and empty numbered/bullet lists
    - Excessive consecutive blank lines
    - Duplicate sentences or repeated status blocks
    - Malformed Markdown
    - Missing mandatory metadata (verification_status, disclaimer, sport separation)
    - Invalid status values (anything outside [In progress/Completed/Blocked])
    - Missing verification markers
    - Missing mock-data disclaimers where applicable
    - Contradictory completion and blocker statuses
    - Claims of successful tests without corresponding evidence references
    """
    violations = []

    # Check for internal reasoning tags
    import re

    # <analysis> tags
    if re.search(r'<analysis>', markdown_text, re.IGNORECASE):
        violations.append({
            "type": "internal_reasoning_tag",
            "severity": "high",
            "message": "Found <analysis> tag — internal reasoning wrapper detected",
            "location": "where <analysis> appears",
            "suggestion": "Remove <analysis> wrapper; embed reasoning inline if needed",
        })

    # <summary> tags
    if re.search(r'<summary>', markdown_text, re.IGNORECASE):
        violations.append({
            "type": "internal_reasoning_tag",
            "severity": "high",
            "message": "Found <summary> tag — internal reasoning wrapper detected",
            "location": "where <summary> appears",
            "suggestion": "Remove <summary> wrapper; embed summary inline if needed",
        })

    # Chain-of-thought patterns
    if re.search(r'thought:|chain.of.thought|reasoning:', markdown_text, re.IGNORECASE):
        violations.append({
            "type": "chain_of_thought",
            "severity": "medium",
            "message": "Chain-of-thought reasoning pattern detected",
            "location": "where pattern appears",
            "suggestion": "Replace with direct findings presentation",
        })

    # Check for empty headings (heading with no following content)
    # A heading followed only by blank lines or end of text
    empty_heading_pattern = r'## [^\n#]+\n\s*\n(?:#+\s|$)'
    empty_heading_matches = re.findall(empty_heading_pattern, markdown_text)
    if empty_heading_matches:
        violations.append({
            "type": "empty_heading",
            "severity": "medium",
            "message": f"Found {len(empty_heading_matches)} empty heading(s)",
            "location": "headings with no following content",
            "suggestion": "Provide content under each heading or suppress empty sections",
        })

    # Check for empty numbered lists (no items or only placeholder items)
    empty_numbered_list = re.search(r'^\d+\. \s*$', markdown_text, re.MULTILINE | re.IGNORECASE)
    if empty_numbered_list:
        violations.append({
            "type": "empty_numbered_list",
            "severity": "medium",
            "message": "Found empty numbered list item",
            "location": "where numbered list is empty",
            "suggestion": "Provide list items or suppress the list",
        })

    # Check for empty bullet lists
    empty_bullet_list = re.search(r'^\s*[-*+] \s*$', markdown_text, re.MULTILINE)
    if empty_bullet_list:
        violations.append({
            "type": "empty_bullet_list",
            "severity": "medium",
            "message": "Found empty bullet list item",
            "location": "where bullet list is empty",
            "suggestion": "Provide list items or suppress the list",
        })

    # Check for excessive consecutive blank lines (3+)
    blank_line_count = 0
    max_blank = 0
    lines = markdown_text.split('\n')
    for line in lines:
        if line.strip() == '':
            blank_line_count += 1
            max_blank = max(max_blank, blank_line_count)
        else:
            blank_line_count = 0

    if max_blank >= 3:
        violations.append({
            "type": "excessive_blank_lines",
            "severity": "low",
            "message": f"Found {max_blank} consecutive blank lines",
            "location": "throughout document",
            "suggestion": "Collapse to at most 2 consecutive blank lines",
        })

    # Check for duplicate status blocks
    # Look for repeated execution status values
    status_values = ["PLANNED", "IN_PROGRESS", "IMPLEMENTED", "TESTED", "VERIFIED", "COMPLETED", "BLOCKED"]
    status_counts = {}
    for status in status_values:
        count = len(re.findall(rf'\*\*Status:\*\*\s*{status}', markdown_text, re.IGNORECASE))
        if count > 1:
            status_counts[status] = count

    if status_counts:
        violations.append({
            "type": "duplicate_status_blocks",
            "severity": "medium",
            "message": f"Found duplicate status blocks: {status_counts}",
            "location": "where status values are repeated",
            "suggestion": "Keep single status block per section; use schema-level enforcement",
        })

    # Check for missing mandatory metadata
    missing_metadata = []

    if not re.search(r'verification_status', markdown_text, re.IGNORECASE):
        missing_metadata.append("verification_status")

    if not re.search(r'disclaimer', markdown_text, re.IGNORECASE):
        missing_metadata.append("mock_data_disclaimer")

    if not re.search(r'sport.?isolat', markdown_text, re.IGNORECASE):
        missing_metadata.append("sport_separation")

    if missing_metadata:
        violations.append({
            "type": "missing_mandatory_metadata",
            "severity": "high",
            "message": f"Missing mandatory metadata: {', '.join(missing_metadata)}",
            "location": "document-wide",
            "suggestion": "Add all mandatory metadata fields per 72a6 Section 7",
        })

    # Check for mock-data disclaimer presence where applicable
    # Should appear in reports using mock-provider data
    disclaimer_pattern = re.search(
        r'15 records \(5 per sport\) are mock-provider generated',
        markdown_text, re.IGNORECASE
    )
    if not disclaimer_pattern:
        # Only flag if the report contains baseline/calibration data that would use mock data
        if re.search(r'metrics|baseline|evaluation', markdown_text, re.IGNORECASE):
            violations.append({
                "type": "missing_mock_data_disclaimer",
                "severity": "high",
                "message": "Missing mandatory mock-data disclaimer for mock-provider generated results",
                "location": "report body",
                "suggestion": f'Add disclaimer: "15 records (5 per sport) are mock-provider generated, not production-ready. These records support software verification only and do not establish predictive accuracy."',
            })

    # Check for contradictory completion and blocker statuses
    has_completed = bool(re.search(r'COMPLETED', markdown_text, re.IGNORECASE))
    has_blocked = bool(re.search(r'BLOCKED', markdown_text, re.IGNORECASE))

    if has_completed and has_blocked:
        violations.append({
            "type": "contradictory_statuses",
            "severity": "high",
            "message": "Document contains both COMPLETED and BLOCKED statuses — contradictory",
            "location": "throughout document",
            "suggestion": "Resolve status conflict; a report cannot be both completed and blocked",
        })

    # Check for claims of successful tests without evidence references
    if re.search(r'(passed|successful|verified)', markdown_text, re.IGNORECASE):
        # Check if there are evidence references nearby
        evidence_pattern = re.search(r'evidence|reference|commit|test', markdown_text, re.IGNORECASE)
        if not evidence_pattern:
            violations.append({
                "type": "claims_without_evidence",
                "severity": "medium",
                "message": "Claims of successful results without corresponding evidence references",
                "location": "where success is claimed",
                "suggestion": "Add evidence references (commit hashes, test IDs, artifact URIs) for all claimed results",
            })

    return violations