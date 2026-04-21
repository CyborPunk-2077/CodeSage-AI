from flask import Flask, jsonify, render_template, request

from .services.assistant import CodeSageAssistant


def register_routes(app: Flask) -> None:
    assistant = CodeSageAssistant(app.config)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "service": "CodeSage AI",
                "model": app.config["OPENAI_MODEL"],
            }
        )

    @app.post("/api/analyze")
    def analyze():
        payload = request.get_json(silent=True) or {}
        result = assistant.handle_request(payload)
        return jsonify(result), result.get("status_code", 200)
