from datetime import datetime
from core.file_singleton import FileManager
from models.comment import Comment

FILE = "comments.csv"


class CommentRepository:
    def __init__(self):
        self.fm = FileManager()

    def _all_rows(self):
        return self.fm.read_csv(FILE)

    def get_by_task(self, task_id):
        return [Comment(int(r["id"]), int(r["task_id"]), int(r["user_id"]), r["text"], r["created_at"])
                for r in self._all_rows() if int(r["task_id"]) == task_id]

    def add(self, task_id, user_id, text):
        rows = self._all_rows()
        new_id = max([int(r["id"]) for r in rows], default=0) + 1
        c = Comment(new_id, task_id, user_id, text, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        rows.append(c.to_row())
        self.fm.write_csv(FILE, Comment.FIELDS, rows)
        return c
