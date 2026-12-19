from unittest.mock import patch, MagicMock
from models.notification import Notification
from models.comment import Comment
from core.file_singleton import FileManager
from repositories.repository_factory import RepositoryFactory
from repositories.comment_repository import CommentRepository
from repositories.notification_repository import NotificationRepository
from repositories.activity_log_repository import ActivityLogRepository
from repositories.task_search_repository import TaskSearchRepository
from core.tracking import log_activity, notify


def test_notification_mark_read_model():
    n = Notification(1, 2, "hi", False, "now")
    n.mark_read()
    assert n.is_read is True


def test_comment_model_to_row():
    assert Comment(1, 2, 3, "x", "t").to_row()["text"] == "x"


def test_singleton_file_manager():
    assert FileManager() is FileManager()


def test_factory_returns_correct_repos():
    assert isinstance(RepositoryFactory.get_repository("comment"), CommentRepository)
    assert isinstance(RepositoryFactory.get_repository("notification"), NotificationRepository)
    assert isinstance(RepositoryFactory.get_repository("activity"), ActivityLogRepository)
    assert isinstance(RepositoryFactory.get_repository("task_search"), TaskSearchRepository)


def test_factory_invalid_type():
    try:
        RepositoryFactory.get_repository("nope")
        assert False
    except ValueError:
        assert True


def test_comment_repo_add_and_get(client):
    repo = CommentRepository()
    repo.add(1, 2, "first")
    repo.add(1, 3, "second")
    assert [c.text for c in repo.get_by_task(1)] == ["first", "second"]
    assert repo.get_by_task(2) == []


def test_notification_repo_mark_read_only_owner(client):
    repo = NotificationRepository()
    n = repo.add(2, "hello")
    assert repo.mark_read(n.id, 3) is False
    assert repo.mark_read(n.id, 2) is True
    assert repo.get_by_user(2, unread_only=True) == []


def test_notification_repo_mark_all_read(client):
    repo = NotificationRepository()
    repo.add(2, "a"); repo.add(2, "b")
    assert repo.mark_all_read(2) == 2


def test_activity_repo_newest_first(client):
    log_activity(1, 2, "A"); log_activity(1, 2, "B"); log_activity(9, 2, "other")
    logs = ActivityLogRepository().get_by_project(1)
    assert [l.action for l in logs] == ["B", "A"]


def test_search_repo_filters(client):
    repo = TaskSearchRepository()
    assert [t.id for t in repo.search(q="login")] == [1]
    assert [t.id for t in repo.search(status="done")] == [3]
    assert [t.id for t in repo.search(assignee_id=2)] == [1, 3]
    assert repo.search(q="zzz") == []


@patch("controllers.collab_controller.RepositoryFactory")
def test_view_comments_task_not_found_404(mock_factory, client):
    repo = MagicMock(); repo.get_by_id.return_value = None
    mock_factory.get_repository.return_value = repo
    assert client.get("/tasks/999/comments").status_code == 404


@patch("controllers.collab_controller.RepositoryFactory")
def test_repository_exception_returns_500(mock_factory, client):
    mock_factory.get_repository.side_effect = Exception("boom")
    assert client.get("/projects/1/activity").status_code == 500


def test_add_comment_requires_login(client):
    assert client.post("/tasks/1/comments", data={"text": "hi"}).status_code == 401


def test_add_comment_empty_is_400(client):
    assert client.post("/tasks/1/comments?user_id=3", data={"text": "  "}).status_code == 400


def test_add_comment_logs_activity_and_notifies_assignee(client):
    r = client.post("/tasks/1/comments?user_id=3", data={"text": "Looks good"}, follow_redirects=True)
    assert r.status_code == 200 and b"Looks good" in r.data
    assert any(l.action == "COMMENT_ADDED" for l in ActivityLogRepository().get_by_project(1))
    assert len(NotificationRepository().get_by_user(2)) == 1


def test_no_self_notification(client):
    client.post("/tasks/1/comments?user_id=2", data={"text": "note to self"})
    assert NotificationRepository().get_by_user(2) == []


def test_notifications_page_and_mark_read(client):
    n = notify(2, "Task assigned")
    assert b"Task assigned" in client.get("/notifications/?user_id=2").data
    assert client.post(f"/notifications/{n.id}/read?user_id=2").status_code == 302
    assert NotificationRepository().get_by_user(2)[0].is_read is True
    assert client.post("/notifications/99/read?user_id=2").status_code == 404


def test_search_route_filters_and_validates(client):
    r = client.get("/tasks/search?status=Done")
    assert b"Write SRS" in r.data and b"Design login page" not in r.data
    assert client.get("/tasks/search?assignee=abc").status_code == 400
