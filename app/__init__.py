from flask import Flask
from flask_socketio import SocketIO
from config import Config

socketio = SocketIO()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    from .routes import main_bp
    app.register_blueprint(main_bp)

    # เชื่อมต่อ events กับ socketio
    from . import events
    
    socketio.init_app(app, cors_allowed_origins="*")
    return app