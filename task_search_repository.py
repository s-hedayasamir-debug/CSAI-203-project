from core.file_singleton import FileManager
from models.task_view import TaskView


class TaskSearchRepository:

    def __init__(self):
        self.fm = FileManager()

    def get_all(self):
        return [TaskView(int(r["id"]), int(r["project_id"]), r["title"], r.get("description", ""),
                         r["status"], r["priority"], int(r["assignee_id"]) if r["assignee_id"] else None,
                         r.get("due_date", ""))
                for r in self.fm.read_csv("tasks.csv")]

    def get_by_id(self, task_id):
        return next((t for t in self.get_all() if t.id == task_id), None)

    def search(self, q="", status="", priority="", assignee_id=None, project_id=None):
        q = (q or "").strip().lower()
        result = []
        for t in self.get_all():
            if q and q not in t.title.lower() and q not in t.description.lower():
                continue
            if status and t.status.lower() != status.lower():
                continue
            if priority and t.priority.lower() != priority.lower():
                continue
            if assignee_id is not None and t.assignee_id != assignee_id:
                continue
            if project_id is not None and t.project_id != project_id:
                continue
            result.append(t)
        return result
