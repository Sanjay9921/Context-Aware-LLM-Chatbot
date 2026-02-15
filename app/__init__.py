# ./app/__init__.py

from flask import Flask
from flask_cors import CORS

from .config.settings import config_map
from .routes.rag_routes import rag_bp

def create_app(env_name: str = "development") -> Flask:
    app = Flask(__name__)
    config = config_map.get(env_name.lower(), config_map["development"])
    app.config.from_object(config)
    
    # Extensions
    CORS(app)
    
    # Blueprints
    app.register_blueprint(rag_bp, url_prefix="/api/rag")
    
    # Paths debug
    print(f"Uploads: {app.config['PDF_UPLOAD_DIR'].resolve()}")
    print(f"DB: {app.config['VECTOR_DB_DIR'].resolve()}")
    
    return app
