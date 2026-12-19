"""Study library validation and PostgreSQL operations."""

from contextlib import nullcontext

from database import current_user_id, database_cursor

MATERIAL_FIELDS = ("title", "url", "category", "subcategory", "notes", "confidence")
MATERIAL_COLUMNS = ", ".join(("id", *MATERIAL_FIELDS, "user_id", "created_at", "updated_at"))
CONFIDENCE_LEVELS = ("Low", "Medium", "High")


def validate_material(value: dict, *, partial: bool = False) -> dict:
    """Normalize the supplied fields, requiring a complete payload for creation."""
    material = {
        field: str(value.get(field, "")).strip()
        for field in MATERIAL_FIELDS
        if not partial or field in value
    }
    if any(field in material and not material[field] for field in ("title", "url", "category")):
        raise ValueError("Title, URL, and category are required")
    if "confidence" in material and material["confidence"] not in CONFIDENCE_LEVELS:
        raise ValueError("Confidence must be High, Medium, or Low")
    if "url" in material and not material["url"].startswith(("https://", "http://")):
        raise ValueError("URL must start with http:// or https://")
    return material


def create_material(value: dict) -> dict:
    material = validate_material(value)
    with database_cursor() as cursor:
        cursor.execute(
            """INSERT INTO study_materials
               (title, url, category, subcategory, notes, confidence, user_id)
               VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING *""",
            tuple(material[field] for field in MATERIAL_FIELDS) + (current_user_id(),),
        )
        return dict(cursor.fetchone())


def update_material(material_id: int, value: dict):
    """Merge only supplied fields into the locked row and skip unchanged writes."""
    changes = validate_material(value, partial=True)
    with database_cursor() as cursor:
        cursor.execute("SELECT * FROM study_materials WHERE id = %s FOR UPDATE", (material_id,))
        row = cursor.fetchone()
        if row is None:
            return None
        material = {field: changes.get(field, row[field]) for field in MATERIAL_FIELDS}
        if all(row[field] == material[field] for field in MATERIAL_FIELDS):
            return dict(row)
        cursor.execute(
            """UPDATE study_materials SET title = %s, url = %s, category = %s,
               subcategory = %s, notes = %s, confidence = %s, updated_at = statement_timestamp()
               WHERE id = %s RETURNING *""",
            tuple(material[field] for field in MATERIAL_FIELDS) + (material_id,),
        )
        row = cursor.fetchone()
        return dict(row) if row is not None else None


def list_materials(query: dict[str, list[str]], *, cursor=None, limit=None) -> list[dict]:
    filters = []
    parameters = []
    for field in ("category", "subcategory", "confidence"):
        value = query.get(field, [""])[0]
        if value and (field != "confidence" or value in CONFIDENCE_LEVELS):
            filters.append(f"{field} = %s")
            parameters.append(value)
    search = query.get("q", [""])[0].strip()
    if search:
        filters.append("(title LIKE %s OR url LIKE %s OR category LIKE %s OR subcategory LIKE %s OR notes LIKE %s)")
        parameters.extend([f"%{search}%"] * 5)
    ordering = query.get("sort", ["updated"])[0]
    order_sql = {
        "confidence": "CASE confidence WHEN 'Low' THEN 0 WHEN 'Medium' THEN 1 ELSE 2 END, updated_at DESC",
        "title": "lower(title) ASC",
    }.get(ordering, "updated_at DESC")
    where_sql = "WHERE " + " AND ".join(filters) if filters else ""
    limit_sql = " LIMIT %s" if limit is not None else ""
    if limit is not None:
        parameters.append(limit)
    with database_cursor() if cursor is None else nullcontext(cursor) as cursor:
        cursor.execute(
            f"SELECT {MATERIAL_COLUMNS} FROM study_materials {where_sql} ORDER BY {order_sql}{limit_sql}",
            parameters,
        )
        return [dict(row) for row in cursor.fetchall()]


def list_categories(*, cursor=None) -> list[dict]:
    categories = {}
    with database_cursor() if cursor is None else nullcontext(cursor) as cursor:
        cursor.execute(
            """SELECT category, subcategory, COUNT(*) AS count
               FROM study_materials GROUP BY category, subcategory
               ORDER BY lower(category), lower(subcategory)"""
        )
        for row in cursor:
            category = categories.setdefault(
                row["category"], {"name": row["category"], "count": 0, "subcategories": []}
            )
            category["count"] += row["count"]
            if row["subcategory"]:
                category["subcategories"].append({"name": row["subcategory"], "count": row["count"]})
    return list(categories.values())


def count_materials(*, cursor=None) -> int:
    with database_cursor() if cursor is None else nullcontext(cursor) as cursor:
        cursor.execute("SELECT COUNT(*) AS total FROM study_materials")
        return cursor.fetchone()["total"]


def verify_read_queries(cursor) -> None:
    """Exercise the app's read paths on an existing release transaction."""
    list_materials(
        {"q": ["release readiness"], "sort": ["confidence"]}, cursor=cursor, limit=1,
    )
    list_categories(cursor=cursor)
    count_materials(cursor=cursor)
