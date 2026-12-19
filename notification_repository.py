from datetime import datetime
from core.file_singleton import FileManager
from models.notification import Notification

FILE = "notifications.csv"


class NotificationRepository:
    def __init__(self):
        self.fm = FileManager()

    def _rows(self):
        return self.fm.read_csv(FILE)

    @staticmethod
    def _to_model(r):
        return Notification(int(r["id"]), int(r["user_id"]), r["message"], r["is_read"] == "1", r["created_at"])

    def get_by_user(self, user_id, unread_only=False):
        items = [self._to_model(r) for r in self._rows() if int(r["user_id"]) == user_id]
        if unread_only:
            items = [n for n in items if not n.is_read]
        return sorted(items, key=lambda n: n.id, reverse=True)

    def add(self, user_id, message):
        rows = self._rows()
        new_id = max([int(r["id"]) for r in rows], default=0) + 1
        n = Notification(new_id, user_id, message, False, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        rows.append(n.to_row())
        self.fm.write_csv(FILE, Notification.FIELDS, rows)
        return n

    def mark_read(self, notification_id, user_id):
        rows, found = self._rows(), False
        for r in rows:
            if int(r["id"]) == notification_id and int(r["user_id"]) == user_id:
                r["is_read"], found = "1", True
        if found:
            self.fm.write_csv(FILE, Notification.FIELDS, rows)
        return found

    def mark_all_read(self, user_id):
        rows, count = self._rows(), 0
        for r in rows:
            if int(r["user_id"]) == user_id and r["is_read"] != "1":
                r["is_read"], count = "1", count + 1
        if count:
            self.fm.write_csv(FILE, Notification.FIELDS, rows)
        return count
