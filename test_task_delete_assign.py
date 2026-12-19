import pytest
from flask import Flask
from task import db, Task
from task_controller import task_bp


@pytest.fixture
def app():
    app = Flask(__name__)
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.register_blueprint(task_bp)

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def _create_sample_task(app, project_id=1, title="Sample Task", assignee_id=None):
    with app.app_context():
        task = Task(
            project_id=project_id,
            title=title,
            status="todo",
            priority="medium",
            assignee_id=assignee_id,
        )
        db.session.add(task)
        db.session.commit()
        return task.id


def test_assign_task_success(client, app):
    task_id = _create_sample_task(app)
    response = client.patch(f"/api/tasks/{task_id}/assign", json={"assignee_id": 42})
    assert response.status_code == 200
    data = response.get_json()
    assert data["id"] == task_id
    assert data["assignee_id"] == 42


def test_unassign_task_success(client, app):
    task_id = _create_sample_task(app, assignee_id=7)
    response = client.patch(f"/api/tasks/{task_id}/assign", json={"assignee_id": None})
    assert response.status_code == 200
    data = response.get_json()
    assert data["assignee_id"] is None


def test_assign_task_invalid_id(client, app):
    task_id = _create_sample_task(app)
    response = client.patch(f"/api/tasks/{task_id}/assign", json={"assignee_id": -5})
    assert response.status_code == 400


def test_assign_task_not_found(client):
    response = client.patch("/api/tasks/9999/assign", json={"assignee_id": 3})
    assert response.status_code == 404


def test_delete_task_success(client, app):
    task_id = _create_sample_task(app)
    response = client.delete(f"/api/tasks/{task_id}")
    assert response.status_code == 200
    with app.app_context():
        assert db.session.get(Task, task_id) is None


def test_delete_task_not_found(client):
    response = client.delete("/api/tasks/9999")
    assert response.status_code == 404
