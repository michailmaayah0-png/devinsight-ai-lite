from .models import Issue, ValidationError

PRIORITY_RANK = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
}


def validate_records(raw_records: list) -> tuple[list[Issue], list[dict[str, str]]]:
    valid_issues: list[Issue] = []
    errors: list[dict[str, str]] = []
    seen_ids: set[str] = set()

    if not raw_records:
        return valid_issues, errors

    for idx, raw in enumerate(raw_records):
        approx_id = str(raw.get("id", "N/A")) if isinstance(raw, dict) else "N/A"
        try:
            issue = Issue.from_dict(raw)
            if issue.issue_id in seen_ids:
                raise ValidationError(f"Duplicate issue ID '{issue.issue_id}'.")
            seen_ids.add(issue.issue_id)
            valid_issues.append(issue)
        except ValidationError as exc:
            errors.append({
                "index": str(idx),
                "issue_id": approx_id,
                "reason": str(exc),
            })

    return valid_issues, errors


def build_issue_index(issues: list[Issue]) -> dict[str, Issue]:
    return {issue.issue_id: issue for issue in issues}


def search_issues(
    issues: list[Issue],
    query: str = "",
    priority: str | None = None,
    status: str | None = None,
) -> list[Issue]:
    q = query.strip().lower()
    p = priority.strip().lower() if priority else None
    s = status.strip().lower() if status else None

    results: list[Issue] = []
    for issue in issues:
        if p and issue.priority != p:
            continue
        if s and issue.status != s:
            continue
        if q and (q not in issue.title.lower() and q not in issue.issue_id.lower()):
            continue
        results.append(issue)

    return results


def sort_issues(issues: list[Issue], by: str = "priority") -> list[Issue]:
    if by == "priority":
        return sorted(
            issues,
            key=lambda item: (PRIORITY_RANK.get(item.priority, 99), item.issue_id),
        )
    if by == "id":
        return sorted(issues, key=lambda item: item.issue_id)
    if by == "title":
        return sorted(issues, key=lambda item: item.title.lower())
    raise ValueError(f"Unsupported sort key '{by}'. Use 'priority', 'id', or 'title'.")


def summarize_issues(issues: list[Issue], errors: list[dict[str, str]]) -> dict:
    by_priority: dict[str, int] = {}
    by_status: dict[str, int] = {}
    duplicate_ids: list[str] = []

    for issue in issues:
        by_priority[issue.priority] = by_priority.get(issue.priority, 0) + 1
        by_status[issue.status] = by_status.get(issue.status, 0) + 1

    for err in errors:
        if "Duplicate issue ID" in err["reason"] and err["issue_id"] not in duplicate_ids:
            duplicate_ids.append(err["issue_id"])

    return {
        "total_valid": len(issues),
        "total_rejected": len(errors),
        "duplicate_ids": duplicate_ids,
        "by_priority": by_priority,
        "by_status": by_status,
    }
