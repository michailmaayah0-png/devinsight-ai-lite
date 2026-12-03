import json
from pathlib import Path
from typing import Any


def load_json_records(file_path: str | Path) -> list[Any]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Sample file not found: {path}")

    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON list of records in {path}, got {type(data).__name__}.")

    return data


def format_issues(issues: list, header: str) -> str:
    lines = [f"=== {header} ({len(issues)}) ==="]
    if not issues:
        lines.append("  (No issues found)")
        return "\n".join(lines)

    for item in issues:
        lines.append(
            f"  [{item.issue_id}] {item.title} | priority={item.priority} | status={item.status}"
        )
    return "\n".join(lines)


def format_errors(errors: list[dict[str, str]]) -> str:
    lines = [f"=== Rejected / Invalid Records ({len(errors)}) ==="]
    if not errors:
        lines.append("  (None)")
        return "\n".join(lines)

    for err in errors:
        lines.append(f"  Index {err['index']} ({err['issue_id']}): {err['reason']}")
    return "\n".join(lines)


def format_summary(summary: dict[str, Any]) -> str:
    lines = [
        "=== Summary ===",
        f"  Total valid issues : {summary['total_valid']}",
        f"  Total rejected     : {summary['total_rejected']}",
        f"  Duplicate IDs      : {summary['duplicate_ids'] if summary['duplicate_ids'] else 'None'}",
        f"  By priority        : {summary['by_priority']}",
        f"  By status          : {summary['by_status']}",
    ]
    return "\n".join(lines)
