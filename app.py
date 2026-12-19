import os
from flask import Flask
from controllers.collab_controller import collab_bp

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.register_blueprint(collab_bp)


@app.route("/")
def home():
    return ("<h1>Kanban Board</h1><a href='/tasks/search'>Search tasks</a> | "
            "<a href='/notifications/?user_id=1'>Notifications</a> | "
            "<a href='/projects/1/activity'>Activity</a>")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
