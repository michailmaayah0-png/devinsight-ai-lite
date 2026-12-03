from dataclasses import dataclass

VALID_PRIORITIES = {"low", "medium", "high", "critical"}
VALID_STATUSES = {"open", "in_progress", "closed"}


class ValidationError(ValueError):
    """Raised when an issue record fails validation rules."""


@dataclass(frozen=True)
class Issue:
    issue_id: str
    title: str
    priority: str
    status: str

    @classmethod
    def from_dict(cls, raw: dict) -> "Issue":
        if not isinstance(raw, dict):
            raise ValidationError("Record must be a dictionary/object.")

        raw_id = raw.get("id")
        raw_title = raw.get("title")
        raw_priority = raw.get("priority")
        raw_status = raw.get("status")

        if raw_id is None or str(raw_id).strip() == "":
            raise ValidationError("Missing or empty 'id'.")

        if not isinstance(raw_title, str) or raw_title.strip() == "":
            raise ValidationError("Missing or empty 'title'.")

        if not isinstance(raw_priority, str):
            raise ValidationError("Priority must be a string.")
        priority = raw_priority.strip().lower()
        if priority not in VALID_PRIORITIES:
            raise ValidationError(
                f"Invalid priority '{raw_priority}'. Allowed: {sorted(VALID_PRIORITIES)}"
            )

        if not isinstance(raw_status, str):
            raise ValidationError("Status must be a string.")
        status = raw_status.strip().lower()
        if status not in VALID_STATUSES:
            raise ValidationError(
                f"Invalid status '{raw_status}'. Allowed: {sorted(VALID_STATUSES)}"
            )

        return cls(
            issue_id=str(raw_id).strip(),
            title=" ".join(raw_title.strip().split()),
            priority=priority,
            status=status,
        )
