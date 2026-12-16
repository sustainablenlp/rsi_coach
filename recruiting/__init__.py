"""Recruiting pipeline validation and PostgreSQL operations."""

from database import current_user_id, database_cursor

RECRUITING_AREAS = [
    "Location",
    "Remote / hybrid policy",
    "In-office policy",
    "H-1B sponsorship",
    "Green Card / EB-2 sponsorship",
    "Compensation",
    "Work-life balance",
    "Culture",
    "Benefits",
    "Company type",
    "Layoffs / stability",
    "Red flags",
    "Interview process",
    "Role scope",
    "Team",
    "Other",
]
RECRUITING_STATUSES = ("Researching", "Interviewing", "Offer", "Closed")


def validate_opportunity(value: dict) -> dict:
    opportunity = {
        field: str(value.get(field, "")).strip()
        for field in ("company", "role", "job_url", "status", "notes")
    }
    opportunity["status"] = opportunity["status"] or "Researching"
    if not opportunity["company"] or not opportunity["role"]:
        raise ValueError("Company and role are required")
    if opportunity["status"] not in RECRUITING_STATUSES:
        raise ValueError("Status must be Researching, Interviewing, Offer, or Closed")
    if opportunity["job_url"] and not opportunity["job_url"].startswith(("https://", "http://")):
        raise ValueError("Job link must start with http:// or https://")
    if "details" not in value:
        return opportunity
    raw_details = value["details"]
    if not isinstance(raw_details, dict):
        raise ValueError("Area details must be an object")
    details = {}
    for area, detail in raw_details.items():
        if area not in RECRUITING_AREAS:
            raise ValueError("Unknown recruiting area: " + str(area))
        if not isinstance(detail, str):
            raise ValueError("Area notes must be text")
        details[area] = detail.strip()
    opportunity["details"] = details
    return opportunity

def validate_conversation(value: dict) -> dict:
    conversation = {
        field: str(value.get(field, "")).strip()
        for field in ("conversation_date", "contact", "contact_role", "notes")
    }
    if not conversation["notes"]:
        raise ValueError("Conversation notes are required")
    if not conversation["conversation_date"]:
        raise ValueError("Conversation date is required")
    return conversation

OPPORTUNITY_FIELDS = ("company", "role", "job_url", "status", "notes")
CONVERSATION_FIELDS = ("conversation_date", "contact", "contact_role", "notes")


def _save_details(cursor, opportunity_id: int, details: dict) -> None:
    for area, value in details.items():
        cursor.execute(
            """INSERT INTO recruiting_details (opportunity_id, area, value, user_id)
               VALUES (%s, %s, %s, %s)""",
            (opportunity_id, area, value, current_user_id()),
        )


def create_opportunity(value: dict) -> dict:
    opportunity = validate_opportunity(value)
    with database_cursor() as cursor:
        cursor.execute(
            """INSERT INTO recruiting_opportunities (company, role, job_url, status, notes, user_id)
               VALUES (%s, %s, %s, %s, %s, %s) RETURNING *""",
            tuple(opportunity[field] for field in OPPORTUNITY_FIELDS) + (current_user_id(),),
        )
        row = cursor.fetchone()
        details = {area: text for area, text in opportunity.get("details", {}).items() if text}
        _save_details(cursor, row["id"], details)
        return _with_details(cursor, row)


def update_opportunity(opportunity_id: int, value: dict):
    """Replace core fields and apply only the provided area edits."""
    opportunity = validate_opportunity(value)
    with database_cursor() as cursor:
        # Serialize edits to the parent and its area notes in one transaction.
        cursor.execute("SELECT * FROM recruiting_opportunities WHERE id = %s FOR UPDATE", (opportunity_id,))
        row = cursor.fetchone()
        if row is None:
            return None

        detail_edits = opportunity.get("details", {})
        existing_details = _read_details(cursor, opportunity_id)
        changes = {area: text for area, text in detail_edits.items() if text != existing_details.get(area, "")}
        if not changes and all(row[field] == opportunity[field] for field in OPPORTUNITY_FIELDS):
            return _with_details(cursor, row, existing_details)

        for area, text in changes.items():
            if not text:
                cursor.execute(
                    "DELETE FROM recruiting_details WHERE opportunity_id = %s AND area = %s",
                    (opportunity_id, area),
                )
            elif area in existing_details:
                cursor.execute(
                    "UPDATE recruiting_details SET value = %s WHERE opportunity_id = %s AND area = %s",
                    (text, opportunity_id, area),
                )
            else:
                _save_details(cursor, opportunity_id, {area: text})
        cursor.execute(
            """UPDATE recruiting_opportunities SET company = %s, role = %s, job_url = %s,
               status = %s, notes = %s, updated_at = statement_timestamp() WHERE id = %s
               RETURNING *""",
            tuple(opportunity[field] for field in OPPORTUNITY_FIELDS) + (opportunity_id,),
        )
        return _with_details(cursor, cursor.fetchone())


def create_conversation(opportunity_id: int, value: dict):
    conversation = validate_conversation(value)
    with database_cursor() as cursor:
        cursor.execute(
            """UPDATE recruiting_opportunities SET updated_at = CURRENT_TIMESTAMP
               WHERE id = %s RETURNING *""",
            (opportunity_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        cursor.execute(
            """INSERT INTO recruiting_conversations
               (opportunity_id, conversation_date, contact, contact_role, notes, user_id)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (opportunity_id, *(conversation[field] for field in CONVERSATION_FIELDS), current_user_id()),
        )
        return _with_details(cursor, row)


def list_opportunities(query: dict[str, list[str]]) -> list[dict]:
    filters = []
    parameters = []
    search = query.get("q", [""])[0].strip()
    status = query.get("status", [""])[0]
    area = query.get("area", [""])[0]
    if status in RECRUITING_STATUSES:
        filters.append("o.status = %s")
        parameters.append(status)
    if area in RECRUITING_AREAS:
        filters.append("EXISTS (SELECT 1 FROM recruiting_details d WHERE d.opportunity_id = o.id AND d.area = %s)")
        parameters.append(area)
    if search:
        filters.append("""(o.company LIKE %s OR o.role LIKE %s OR o.notes LIKE %s OR o.status LIKE %s
            OR EXISTS (SELECT 1 FROM recruiting_details d WHERE d.opportunity_id = o.id AND (d.area LIKE %s OR d.value LIKE %s))
            OR EXISTS (SELECT 1 FROM recruiting_conversations c WHERE c.opportunity_id = o.id
                AND (c.contact LIKE %s OR c.contact_role LIKE %s OR c.notes LIKE %s)))""")
        parameters.extend([f"%{search}%"] * 9)
    ordering = query.get("sort", ["updated"])[0]
    order_sql = {
        "company": "lower(o.company) ASC, lower(o.role) ASC",
        "area": """lower(COALESCE((SELECT d.value FROM recruiting_details d
                   WHERE d.opportunity_id = o.id AND d.area = %s), '')) ASC, lower(o.company) ASC""",
    }.get(ordering, "o.updated_at DESC")
    if ordering == "area":
        parameters.append(area if area in RECRUITING_AREAS else "Location")
    where_sql = "WHERE " + " AND ".join(filters) if filters else ""
    with database_cursor() as cursor:
        cursor.execute(f"SELECT o.* FROM recruiting_opportunities o {where_sql} ORDER BY {order_sql}", parameters)
        return [_with_details(cursor, row) for row in cursor.fetchall()]


def get_opportunity(opportunity_id: int):
    with database_cursor() as cursor:
        cursor.execute("SELECT * FROM recruiting_opportunities WHERE id = %s", (opportunity_id,))
        row = cursor.fetchone()
        return _with_details(cursor, row) if row is not None else None


def _read_details(cursor, opportunity_id: int) -> dict:
    cursor.execute(
        "SELECT area, value FROM recruiting_details WHERE opportunity_id = %s ORDER BY lower(area)",
        (opportunity_id,),
    )
    return {detail["area"]: detail["value"] for detail in cursor.fetchall()}


def _with_details(cursor, row, details=None) -> dict:
    opportunity = dict(row)
    opportunity["details"] = _read_details(cursor, row["id"]) if details is None else details
    cursor.execute(
        """SELECT id, conversation_date, contact, contact_role, notes, created_at
           FROM recruiting_conversations WHERE opportunity_id = %s
           ORDER BY conversation_date DESC, id DESC""",
        (row["id"],),
    )
    opportunity["conversations"] = [dict(conversation) for conversation in cursor.fetchall()]
    return opportunity


def count_opportunities() -> int:
    with database_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS total FROM recruiting_opportunities")
        return cursor.fetchone()["total"]
