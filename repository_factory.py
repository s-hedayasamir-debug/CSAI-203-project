from repositories.comment_repository import CommentRepository
from repositories.notification_repository import NotificationRepository
from repositories.activity_log_repository import ActivityLogRepository
from repositories.task_search_repository import TaskSearchRepository


class RepositoryFactory:
    @staticmethod
    def get_repository(entity_type):
        if entity_type == "comment":
            return CommentRepository()
        if entity_type == "notification":
            return NotificationRepository()
        if entity_type == "activity":
            return ActivityLogRepository()
        if entity_type == "task_search":
            return TaskSearchRepository()
        raise ValueError("Unknown repository type")
