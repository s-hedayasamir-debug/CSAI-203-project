import os
import sys
import shutil
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app as flask_app
from core.file_singleton import FileManager


@pytest.fixture
def client(tmp_path):
    data = tmp_path / "data"
    shutil.copytree(os.path.join(os.path.dirname(__file__), "..", "data"), data)
    FileManager().data_dir = str(data)
    flask_app.config["TESTING"] = True
    return flask_app.test_client()
