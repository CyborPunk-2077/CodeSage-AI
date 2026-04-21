from flask import Flask
from dotenv import load_dotenv

from .routes import register_routes


def create_app() -> Flask:
    load_dotenv()
    from .config import Config

    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(Config)
    register_routes(app)
    return app
