from flask import Blueprint, render_template, request, session, redirect, url_for
from repositories.repository_factory import RepositoryFactory
from core.tracking import log_activity, notify

collab_bp = Blueprint("collab", __name__)


def current_user_id():
    uid = session.get("user_id") or request.values.get("user_id")
    try:
        return int(uid)
    except (TypeError, ValueError):
        return None


@collab_bp.route("/tasks/<int:task_id>/comments", methods=["GET"])
def view_comments(task_id):
    try:
        task = RepositoryFactory.get_repository("task_search").get_by_id(task_id)
        if task is None:
            return "Task not found", 404
        comments = RepositoryFactory.get_repository("comment").get_by_task(task_id)
        return render_template("collab/comments.html", task=task, comments=comments)
    except Exception:
        return "Internal Server Error", 500


@collab_bp.route("/tasks/<int:task_id>/comments", methods=["POST"])
def add_comment(task_id):
    uid = current_user_id()
    if uid is None:
        return "Login required", 401
    text = request.form.get("text", "").strip()
    if not text:
        return "Invalid comment", 400
    if len(text) > 500:
        return "Comment too long", 400
    task = RepositoryFactory.get_repository("task_search").get_by_id(task_id)
    if task is None:
        return "Task not found", 404
    RepositoryFactory.get_repository("comment").add(task_id, uid, text)
    log_activity(task.project_id, uid, "COMMENT_ADDED", f"Comment on task #{task_id}")
    if task.assignee_id and task.assignee_id != uid:
        notify(task.assignee_id, f"New comment on your task '{task.title}'")
    return redirect(url_for("collab.view_comments", task_id=task_id, user_id=uid))


@collab_bp.route("/notifications/")
def view_notifications():
    uid = current_user_id()
    if uid is None:
        return "Login required", 401
    unread_only = request.args.get("unread") == "1"
    items = RepositoryFactory.get_repository("notification").get_by_user(uid, unread_only)
    return render_template("collab/notifications.html", notifications=items, user_id=uid)


@collab_bp.route("/notifications/<int:nid>/read", methods=["POST"])
def mark_notification_read(nid):
    uid = current_user_id()
    if uid is None:
        return "Login required", 401
    if not RepositoryFactory.get_repository("notification").mark_read(nid, uid):
        return "Notification not found", 404
    return redirect(url_for("collab.view_notifications", user_id=uid))


@collab_bp.route("/notifications/read-all", methods=["POST"])
def mark_all_read():
    uid = current_user_id()
    if uid is None:
        return "Login required", 401
    RepositoryFactory.get_repository("notification").mark_all_read(uid)
    return redirect(url_for("collab.view_notifications", user_id=uid))


@collab_bp.route("/projects/<int:project_id>/activity")
def view_activity(project_id):
    try:
        logs = RepositoryFactory.get_repository("activity").get_by_project(project_id)
        return render_template("collab/activity.html", logs=logs, project_id=project_id)
    except Exception:
        return "Internal Server Error", 500


@collab_bp.route("/tasks/search")
def search_tasks():
    assignee = request.args.get("assignee", "")
    if assignee and not assignee.isdigit():
        return "Invalid assignee", 400
    project = request.args.get("project", "")
    tasks = RepositoryFactory.get_repository("task_search").search(
        q=request.args.get("q", ""),
        status=request.args.get("status", ""),
        priority=request.args.get("priority", ""),
        assignee_id=int(assignee) if assignee else None,
        project_id=int(project) if project.isdigit() else None,
    )
    return render_template("collab/search.html", tasks=tasks, args=request.args)
