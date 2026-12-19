from datetime import datetime
from flask import Blueprint, jsonify, render_template, request
from task import Task
from task_repository import TaskRepository

task_bp = Blueprint("tasks", __name__)
repo = TaskRepository()


def _parse_date(date_str):
    if not date_str:
        return None
    return datetime.strptime(date_str, "%Y-%m-%d").date()


@task_bp.route("/projects/<int:project_id>/board", methods=["GET"])
def view_board(project_id):
    tasks = repo.get_all_by_project(project_id)
    columns = {
        "todo": [],
        "in_progress": [],
        "review": [],
        "done": [],
    }
    for task in tasks:
        if task.status in columns:
            columns[task.status].append(task)
    return render_template("project/board.html", project_id=project_id, columns=columns)


@task_bp.route("/api/projects/<int:project_id>/tasks", methods=["GET"])
def list_tasks(project_id):
    tasks = repo.get_all_by_project(project_id)
    return jsonify([t.to_dict() for t in tasks]), 200


@task_bp.route("/api/projects/<int:project_id>/tasks", methods=["POST"])
def create_task(project_id):
    payload = request.get_json(silent=True) or {}
    title = (payload.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Title is required"}), 400

    status = payload.get("status", "todo")
    if status not in Task.VALID_STATUSES:
        return jsonify({"error": "Invalid status"}), 400

    priority = payload.get("priority", "medium")
    if priority not in Task.VALID_PRIORITIES:
        return jsonify({"error": "Invalid priority"}), 400

    try:
        due_date = _parse_date(payload.get("due_date"))
    except ValueError:
        return jsonify({"error": "Invalid due_date format, use YYYY-MM-DD"}), 400

    task = repo.create(
        {
            "project_id": project_id,
            "title": title,
            "description": payload.get("description"),
            "status": status,
            "priority": priority,
            "assignee_id": payload.get("assignee_id"),
            "due_date": due_date,
        }
    )
    return jsonify(task.to_dict()), 201


@task_bp.route("/api/tasks/<int:task_id>", methods=["PUT", "PATCH"])
def update_task(task_id):
    task = repo.get_by_id(task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404

    payload = request.get_json(silent=True) or {}
    if "status" in payload and payload["status"] not in Task.VALID_STATUSES:
        return jsonify({"error": "Invalid status"}), 400
    if "priority" in payload and payload["priority"] not in Task.VALID_PRIORITIES:
        return jsonify({"error": "Invalid priority"}), 400

    if "due_date" in payload:
        try:
            payload["due_date"] = _parse_date(payload["due_date"])
        except ValueError:
            return jsonify({"error": "Invalid due_date format, use YYYY-MM-DD"}), 400

    updated = repo.update(task, payload)
    return jsonify(updated.to_dict()), 200


@task_bp.route("/api/tasks/<int:task_id>/assign", methods=["PATCH", "POST"])
def assign_task(task_id):
    task = repo.get_by_id(task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404

    payload = request.get_json(silent=True) or {}
    if "assignee_id" not in payload:
        return jsonify({"error": "assignee_id is required"}), 400

    assignee_id = payload["assignee_id"]
    if assignee_id is None:
        updated = repo.unassign(task)
    else:
        if not isinstance(assignee_id, int) or assignee_id <= 0:
            return jsonify({"error": "assignee_id must be a positive integer or null"}), 400
        updated = repo.assign(task, assignee_id)

    return jsonify(updated.to_dict()), 200


@task_bp.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    task = repo.get_by_id(task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404

    repo.delete(task)
    return jsonify({"message": "Task deleted", "id": task_id}), 200
