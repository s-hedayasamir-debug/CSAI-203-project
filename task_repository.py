from datetime import datetime
from task import db, Task


class TaskRepository:
    def get_all_by_project(self, project_id):
        return (
            Task.query.filter_by(project_id=project_id)
            .order_by(Task.created_at.desc())
            .all()
        )

    def get_by_id(self, task_id):
        return db.session.get(Task, task_id)

    def create(self, data):
        task = Task(
            project_id=data["project_id"],
            title=data["title"],
            description=data.get("description"),
            status=data.get("status", "todo"),
            priority=data.get("priority", "medium"),
            assignee_id=data.get("assignee_id"),
            due_date=data.get("due_date"),
        )
        db.session.add(task)
        db.session.commit()
        return task

    def update(self, task, data):
        for field in ("title", "description", "status", "priority", "due_date"):
            if field in data:
                setattr(task, field, data[field])
        task.updated_at = datetime.utcnow()
        db.session.commit()
        return task

    def assign(self, task, assignee_id):
        task.assignee_id = assignee_id
        task.updated_at = datetime.utcnow()
        db.session.commit()
        return task

    def unassign(self, task):
        task.assignee_id = None
        task.updated_at = datetime.utcnow()
        db.session.commit()
        return task

    def delete(self, task):
        db.session.delete(task)
        db.session.commit()
        return True
