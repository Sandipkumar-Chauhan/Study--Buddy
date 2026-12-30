import csv
import io
import os
from datetime import date, datetime

from flask import Flask, Response, abort, flash, redirect, render_template, request, url_for

from database import get_db_connection, init_db, seed_sample_tasks

app = Flask(__name__)
app.secret_key = (
    os.environ.get("STUDYBUDDY_SECRET_KEY")
    or "studybuddy-local-dev-key-change-before-deploy"
)

# Initialize on import so both `python app.py` and Flask's CLI are ready to serve.
init_db()
seed_sample_tasks()

TASK_SUBJECTS = (
    "Maths",
    "Science",
    "English",
    "Computer",
    "Social Science",
    "Gujarati",
    "Other",
)
TASK_PRIORITIES = ("Low", "Medium", "High")
LEVEL_NAMES = ("Beginner", "Explorer", "Achiever", "Champion", "Legend")
DAILY_QUOTES = (
    "Small steps every day add up to big progress.",
    "Focus on one task, then take the next step.",
    "Your effort today is an investment in tomorrow.",
    "Progress matters more than perfection.",
    "A little study now can make tomorrow easier.",
    "Keep showing up; your future self will thank you.",
    "You are capable of learning difficult things.",
    "Start where you are and do what you can.",
    "Every page you read is progress made.",
    "Steady effort turns goals into achievements.",
    "Take a breath, make a plan, and begin.",
    "Learning grows each time you practice.",
    "One focused moment can change your whole day.",
    "Believe in the work you are putting in.",
    "Keep going; each small win counts.",
)
TASK_SORTS = {
    "due_date": "due_date ASC, id ASC",
    "priority": (
        "CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 "
        "WHEN 'Low' THEN 3 ELSE 4 END, due_date ASC, id ASC"
    ),
    "newest": "created_at DESC, id DESC",
}
TASK_FILTERS = (
    ("all", "All"),
    ("pending", "Pending"),
    ("completed", "Completed"),
    ("overdue", "Overdue"),
)


def get_task_form_data(form):
    return {
        "title": form.get("title", ""),
        "subject": form.get("subject", ""),
        "description": form.get("description", ""),
        "due_date": form.get("due_date", ""),
        "priority": form.get("priority", ""),
    }


def validate_task_form(form_data, allowed_subjects=TASK_SUBJECTS):
    title = form_data["title"].strip()
    due_date = form_data["due_date"].strip()
    errors = []

    if not title:
        errors.append("Task title is required.")
    elif len(title) > 100:
        errors.append("Task title must be 100 characters or fewer.")

    if not due_date:
        errors.append("Due date is required.")
    else:
        try:
            parsed_due_date = date.fromisoformat(due_date)
            if parsed_due_date.isoformat() != due_date:
                errors.append("Enter a valid due date in YYYY-MM-DD format.")
        except ValueError:
            errors.append("Enter a valid due date in YYYY-MM-DD format.")

    if form_data["subject"] not in allowed_subjects:
        errors.append("Choose a subject from the list.")
    if form_data["priority"] not in TASK_PRIORITIES:
        errors.append("Choose a valid priority.")

    return title, due_date, errors


@app.context_processor
def inject_current_year():
    connection = get_db_connection()
    try:
        completed_count = connection.execute(
            "SELECT COUNT(*) AS count FROM tasks WHERE status = 'Completed'"
        ).fetchone()["count"]
    finally:
        connection.close()

    xp = completed_count * 10
    level = xp // 50 + 1
    level_name = LEVEL_NAMES[min(level - 1, len(LEVEL_NAMES) - 1)]
    return {
        "current_year": datetime.now().year,
        "level": level,
        "level_name": level_name,
    }


@app.template_filter("due_label")
def due_label(value, status="Pending"):
    if not value:
        return "No due date"

    try:
        due_date = date.fromisoformat(value)
    except ValueError:
        return value

    days_until_due = (due_date - date.today()).days
    if days_until_due == 0:
        return "Due today"
    if days_until_due == 1:
        return "Due tomorrow"
    if days_until_due > 1:
        return f"Due in {days_until_due} days"

    days_overdue = abs(days_until_due)
    if status == "Completed":
        return f"Due {days_overdue} day{'s' if days_overdue != 1 else ''} ago"
    return f"{days_overdue} day{'s' if days_overdue != 1 else ''} overdue"


@app.route("/")
def index():
    current_hour = datetime.now().hour
    if current_hour < 12:
        greeting = "Good morning!"
    elif current_hour < 18:
        greeting = "Good afternoon!"
    else:
        greeting = "Good evening!"

    today = date.today().isoformat()
    daily_quote = DAILY_QUOTES[date.today().timetuple().tm_yday % len(DAILY_QUOTES)]
    active_filter = request.args.get("filter", "all").lower()
    if active_filter not in dict(TASK_FILTERS):
        active_filter = "all"

    sort_by = request.args.get("sort", "due_date")
    if sort_by not in TASK_SORTS:
        sort_by = "due_date"

    search_query = request.args.get("q", "").strip()
    where_parts = []
    query_parameters = []

    if active_filter == "pending":
        where_parts.append("status = ?")
        query_parameters.append("Pending")
    elif active_filter == "completed":
        where_parts.append("status = ?")
        query_parameters.append("Completed")
    elif active_filter == "overdue":
        where_parts.append("status = ? AND due_date < ?")
        query_parameters.extend(("Pending", today))

    if search_query:
        where_parts.append(
            "(title LIKE ? OR subject LIKE ? OR description LIKE ?)"
        )
        search_pattern = f"%{search_query}%"
        query_parameters.extend((search_pattern, search_pattern, search_pattern))

    where_clause = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""
    connection = get_db_connection()
    try:
        count_row = connection.execute(
            """
            SELECT
                COUNT(*) AS all_count,
                COALESCE(SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END), 0)
                    AS pending_count,
                COALESCE(SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END), 0)
                    AS completed_count,
                COALESCE(SUM(
                    CASE WHEN status = 'Pending' AND due_date < ? THEN 1 ELSE 0 END
                ), 0) AS overdue_count
            FROM tasks
            """,
            (today,),
        ).fetchone()
        rows = connection.execute(
            f"SELECT * FROM tasks{where_clause} ORDER BY {TASK_SORTS[sort_by]}",
            query_parameters,
        ).fetchall()
    finally:
        connection.close()

    filter_counts = {
        "all": count_row["all_count"],
        "pending": count_row["pending_count"],
        "completed": count_row["completed_count"],
        "overdue": count_row["overdue_count"],
    }
    subjects = dict.fromkeys(row["subject"] or "Other" for row in rows)
    subject_colors = {
        subject: f"subject-tone-{index % 8}"
        for index, subject in enumerate(subjects)
    }
    tasks = []
    for row in rows:
        task = dict(row)
        task["subject"] = task["subject"] or "Other"
        task["is_overdue"] = (
            task["status"] == "Pending"
            and bool(task["due_date"])
            and task["due_date"] < today
        )
        task["subject_color"] = subject_colors[task["subject"]]
        tasks.append(task)

    return render_template(
        "index.html",
        tasks=tasks,
        greeting=greeting,
        daily_quote=daily_quote,
        today=today,
        filters=TASK_FILTERS,
        filter_counts=filter_counts,
        active_filter=active_filter,
        search_query=search_query,
        sort_by=sort_by,
    )


@app.route("/add", methods=["GET", "POST"])
def add_task():
    form_data = {
        "title": "",
        "subject": "Maths",
        "description": "",
        "due_date": "",
        "priority": "Medium",
    }

    if request.method == "POST":
        form_data = get_task_form_data(request.form)
        title, due_date, errors = validate_task_form(form_data)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("add_task.html", form_data=form_data), 400

        connection = get_db_connection()
        try:
            connection.execute(
                """
                INSERT INTO tasks (title, subject, description, due_date, priority)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    title,
                    form_data["subject"],
                    form_data["description"].strip(),
                    due_date,
                    form_data["priority"],
                ),
            )
            connection.commit()
        finally:
            connection.close()

        flash("Task added successfully!", "success")
        return redirect(url_for("index"))

    return render_template("add_task.html", form_data=form_data)


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    connection = get_db_connection()
    try:
        saved_task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
    finally:
        connection.close()

    if saved_task is None:
        abort(404)

    saved_task = dict(saved_task)
    form_data = {
        "title": saved_task["title"],
        "subject": saved_task["subject"] or "Other",
        "description": saved_task["description"] or "",
        "due_date": saved_task["due_date"] or "",
        "priority": saved_task["priority"] or "Medium",
    }

    if request.method == "POST":
        form_data = get_task_form_data(request.form)
        allowed_subjects = TASK_SUBJECTS
        if saved_task["subject"] and saved_task["subject"] not in allowed_subjects:
            allowed_subjects += (saved_task["subject"],)
        title, due_date, errors = validate_task_form(form_data, allowed_subjects)

        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "edit_task.html",
                form_data=form_data,
                task_id=task_id,
            ), 400

        connection = get_db_connection()
        try:
            connection.execute(
                """
                UPDATE tasks
                SET title = ?, subject = ?, description = ?, due_date = ?, priority = ?
                WHERE id = ?
                """,
                (
                    title,
                    form_data["subject"],
                    form_data["description"].strip(),
                    due_date,
                    form_data["priority"],
                    task_id,
                ),
            )
            connection.commit()
        finally:
            connection.close()

        flash("Task updated.", "success")
        return redirect(url_for("index"))

    return render_template(
        "edit_task.html",
        form_data=form_data,
        task_id=task_id,
    )


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?", (task_id,)
        )
        if cursor.rowcount == 0:
            abort(404)
        connection.commit()
    finally:
        connection.close()

    flash("Task deleted.", "info")
    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    connection = get_db_connection()
    try:
        task = connection.execute(
            "SELECT status FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
        if task is None:
            abort(404)

        new_status = "Pending" if task["status"] == "Completed" else "Completed"
        connection.execute(
            "UPDATE tasks SET status = ? WHERE id = ?",
            (new_status, task_id),
        )
        connection.commit()
    finally:
        connection.close()

    if new_status == "Completed":
        flash("Task completed! +10 XP", "celebrate")
    else:
        flash("Task marked as Pending.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    today = date.today().isoformat()
    connection = get_db_connection()
    try:
        counts = connection.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END), 0)
                    AS completed,
                COALESCE(SUM(
                    CASE
                        WHEN status = 'Pending'
                        AND (due_date IS NULL OR due_date = '' OR due_date >= ?)
                        THEN 1 ELSE 0
                    END
                ), 0) AS pending,
                COALESCE(SUM(
                    CASE
                        WHEN status = 'Pending'
                        AND due_date IS NOT NULL AND due_date != '' AND due_date < ?
                        THEN 1 ELSE 0
                    END
                ), 0) AS overdue
            FROM tasks
            """,
            (today, today),
        ).fetchone()
        subject_rows = connection.execute(
            """
            SELECT COALESCE(NULLIF(subject, ''), 'Other') AS subject, COUNT(*) AS count
            FROM tasks
            GROUP BY COALESCE(NULLIF(subject, ''), 'Other')
            ORDER BY subject
            """
        ).fetchall()
        upcoming_tasks = connection.execute(
            """
            SELECT id, title, subject, due_date, priority
            FROM tasks
            WHERE status = 'Pending' AND due_date IS NOT NULL
                AND due_date != '' AND due_date >= ?
            ORDER BY due_date ASC, id ASC
            LIMIT 5
            """,
            (today,),
        ).fetchall()
    finally:
        connection.close()

    total = counts["total"]
    completed = counts["completed"]
    pending = counts["pending"]
    overdue = counts["overdue"]
    completion_percent = round(completed * 100 / total, 1) if total else 0
    xp = completed * 10
    level = xp // 50 + 1
    level_name = LEVEL_NAMES[min(level - 1, len(LEVEL_NAMES) - 1)]
    xp_progress = (xp % 50) * 2
    xp_needed = 50 - (xp % 50)
    completion_ring_offset = round(
        326.73 * (1 - completion_percent / 100),
        2,
    )

    return render_template(
        "dashboard.html",
        total=total,
        completed=completed,
        pending=pending,
        overdue=overdue,
        completion_percent=completion_percent,
        completion_ring_offset=completion_ring_offset,
        subject_labels=[row["subject"] for row in subject_rows],
        subject_counts=[row["count"] for row in subject_rows],
        upcoming_tasks=upcoming_tasks,
        xp=xp,
        level=level,
        level_name=level_name,
        xp_progress=xp_progress,
        xp_needed=xp_needed,
    )


@app.route("/export")
def export_csv():
    connection = get_db_connection()
    try:
        tasks = connection.execute(
            """
            SELECT id, title, subject, description, due_date, priority, status, created_at
            FROM tasks
            ORDER BY id
            """
        ).fetchall()
    finally:
        connection.close()

    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(
        [
            "ID",
            "Title",
            "Subject",
            "Description",
            "Due Date",
            "Priority",
            "Status",
            "Created At",
        ]
    )
    for task in tasks:
        writer.writerow(
            [
                task["id"],
                task["title"],
                task["subject"] or "",
                task["description"] or "",
                task["due_date"] or "",
                task["priority"] or "",
                task["status"],
                task["created_at"],
            ]
        )

    filename = f"studybuddy_tasks_{date.today().isoformat()}.csv"
    response = Response(
        output.getvalue().encode("utf-8-sig"),
        content_type="text/csv; charset=utf-8",
    )
    response.headers["Content-Disposition"] = (
        f'attachment; filename="{filename}"'
    )
    return response


@app.route("/about")
def about():
    return render_template("about.html")


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_server_error(error):
    return render_template("500.html"), 500


if __name__ == "__main__":
    app.run(debug=True)
