from datetime import datetime
from core.db_singleton import DatabaseConnection


class ActivityLog:
    """Model: one row per action in a project. Written by the controllers
    and shown on the Activity log page (FR-18)."""

    def __init__(self, id, project_id, user_id, action, created_at, user_name=None):
        self.id = id
        self.project_id = project_id
        self.user_id = user_id
        self.action = action
        self.created_at = created_at
        self.user_name = user_name

    @staticmethod
    def record(project_id, user_id, action):
        db = DatabaseConnection()
        db.execute(
            "INSERT INTO activity_logs (project_id, user_id, action, created_at) "
            "VALUES (%s, %s, %s, %s)",
            (project_id, user_id, action[:255], datetime.now()))

    @staticmethod
    def get_for_project(project_id, limit=200):
        """Newest first, with the name of the user who did the action."""
        db = DatabaseConnection()
        rows = db.fetch_all(
            "SELECT a.id, a.project_id, a.user_id, a.action, a.created_at, u.name AS user_name "
            "FROM activity_logs a JOIN users u ON u.id = a.user_id "
            "WHERE a.project_id=%s ORDER BY a.id DESC LIMIT %s", (project_id, limit))
        return [ActivityLog(r["id"], r["project_id"], r["user_id"], r["action"],
                            r["created_at"], r["user_name"]) for r in rows]
