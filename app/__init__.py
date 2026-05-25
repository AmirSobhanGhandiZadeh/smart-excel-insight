from flask import Flask

from .config import (
    SECRET_KEY,
    UPLOAD_FOLDER,
    REPORT_FOLDER,
    GENERATED_FOLDER,
)

from .routes import main


def create_app():

    app = Flask(__name__)

    app.config["SECRET_KEY"] = SECRET_KEY

    UPLOAD_FOLDER.mkdir(exist_ok=True)
    REPORT_FOLDER.mkdir(exist_ok=True)
    GENERATED_FOLDER.mkdir(parents=True, exist_ok=True)

    app.register_blueprint(main)

    return app