from pathlib import Path

from .io_utils import (
    format_errors,
    format_issues,
    format_summary,
    load_json_records,
)
from .processor import (
    build_issue_index,
    search_issues,
    sort_issues,
    summarize_issues,
    validate_records,
)

BASE_DIR = Path(__file__).resolve().parent.parent
SAMPLE_DIR = BASE_DIR / "sample-data"

IN_MEMORY_RECORDS = [
    {"id": "ISS-101", "title": "Login timeout on slow 4G", "priority": "high", "status": "open"},
    {"id": "ISS-102", "title": "Typo in settings footer", "priority": "low", "status": "closed"},
    {"id": "ISS-103", "title": "Crash when exporting CSV", "priority": "critical", "status": "in_progress"},
    {"id": "ISS-104", "title": "Search filter case mismatch", "priority": "medium", "status": "open"},
    {"id": "ISS-105", "title": "Dark mode contrast tweak", "priority": "low", "status": "open"},
]


def run_pipeline(raw_records: list, label: str) -> None:
    print(f"\n==================== {label} ====================")
    valid_issues, errors = validate_records(raw_records)
    index = build_issue_index(valid_issues)

    sorted_by_priority = sort_issues(valid_issues, by="priority")
    search_hits = search_issues(sorted_by_priority, query="login", status="open")
    summary = summarize_issues(valid_issues, errors)

    print(format_issues(sorted_by_priority, "Sorted by Priority"))
    print()
    print(format_issues(search_hits, "Search Results (query='login', status='open')"))
    print()
    if "ISS-103" in index:
        print(f"Direct Dict Lookup [ISS-103]: {index['ISS-103'].title}")
    print()
    print(format_errors(errors))
    print()
    print(format_summary(summary))


def main() -> None:
    run_pipeline(IN_MEMORY_RECORDS, "In-Memory Sample (5 Records)")

    try:
        valid_from_file = load_json_records(SAMPLE_DIR / "valid_issues.json")
        run_pipeline(valid_from_file, "Valid JSON Sample")
    except (FileNotFoundError, ValueError) as exc:
        print(f"[Error loading valid sample]: {exc}")

    try:
        invalid_from_file = load_json_records(SAMPLE_DIR / "invalid_issues.json")
        run_pipeline(invalid_from_file, "Invalid & Boundary JSON Sample")
    except (FileNotFoundError, ValueError) as exc:
        print(f"[Error loading invalid sample]: {exc}")

    run_pipeline([], "Empty List Boundary Case")


if __name__ == "__main__":
    main()
