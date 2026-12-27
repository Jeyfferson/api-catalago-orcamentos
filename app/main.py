from flask import Flask, jsonify
from app.config import DEBUG
from app.database import init_db
from app.routes import api_bp


def create_app() -> Flask:
    app = Flask(__name__)
    init_db()
    app.register_blueprint(api_bp)

    @app.get("/")
    def root():
        return jsonify({
            "projeto": "API Catálogo e Orçamentos",
            "endpoints": [
                "/health",
                "/api/servicos",
                "/api/orcamentos",
            ],
        }), 200

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=DEBUG)