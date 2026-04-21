from codesage_ai import create_app


def test_health_endpoint(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app = create_app()
    client = app.test_client()

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json()["service"] == "CodeSage AI"


def test_analyze_requires_input(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app = create_app()
    client = app.test_client()

    response = client.post("/api/analyze", json={})

    assert response.status_code == 400
    assert "Provide either a prompt or code" in response.get_json()["error"]


def test_analyze_returns_structured_payload(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/analyze",
        json={
            "task": "explain",
            "language": "python",
            "code": "def add(a, b):\n    return a + b\n",
            "prompt": "Explain this function",
            "path": "app.py",
        },
    )

    payload = response.get_json()

    assert response.status_code == 200
    assert payload["analysis"]["ast"]["parseable"] is True
    assert (
        payload["analysis"]["context"]["window_strategy"]
        == "sliding-window multi-file extraction"
    )


def test_translate_requires_target_language(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/analyze",
        json={
            "task": "translate",
            "language": "python",
            "code": "def add(a, b):\n    return a + b\n",
            "prompt": "Translate this code.",
        },
    )

    assert response.status_code == 400
    assert "target_language" in response.get_json()["error"]


def test_review_task_returns_structured_payload(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/analyze",
        json={
            "task": "review",
            "language": "python",
            "code": "def add(a, b):\n    return a + b\n",
            "prompt": "Review this code.",
            "path": "app.py",
        },
    )

    payload = response.get_json()

    assert response.status_code == 200
    assert payload["task"] == "review"
