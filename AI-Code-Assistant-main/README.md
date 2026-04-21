# CodeSage AI

CodeSage AI is an intelligent code assistant built with Python, Flask, LLM APIs, JavaScript, HTML, and CSS. The project is designed around context-aware reasoning across multi-file codebases, pairing prompt orchestration with structural analysis and a responsive web UI.

## What This Project Demonstrates

- LLM-powered developer assistance for code generation, debugging, refactoring, and explanation
- Dedicated workflows for code fixing, suggestion generation, documentation, code review, unit-test generation, language translation, and complexity analysis
- Sliding-window multi-file context extraction with dependency hints for codebase-level reasoning
- AST-based structural analysis for Python syntax and logic-adjacent issue detection
- A multi-step debugging workflow that packages detection, reasoning, fixes, and explanation into one pipeline
- Modular backend boundaries across preprocessing, inference, and response handling
- Low-latency request handling with TTL caching and token-conscious context assembly
- Real-time interactive frontend with asynchronous request/response updates
- Docker-ready deployment flow suitable for AWS EC2 or any container host

## Architecture

### Backend

- `app.py`: local development entrypoint
- `codesage_ai/routes.py`: REST endpoints and page routing
- `codesage_ai/services/context_engine.py`: multi-file sliding-window context aggregation
- `codesage_ai/services/ast_analysis.py`: AST-based Python structure analysis
- `codesage_ai/services/prompt_engine.py`: task-specific prompt orchestration layer
- `codesage_ai/services/llm_service.py`: provider-aware model integration for OpenAI and Gemini-style keys
- `codesage_ai/services/cache.py`: in-memory TTL caching for repeat prompts
- `codesage_ai/services/assistant.py`: end-to-end workflow coordinator

### Frontend

- `codesage_ai/templates/index.html`: product landing page and assistant workspace
- `codesage_ai/static/css/styles.css`: responsive product styling
- `codesage_ai/static/js/app.js`: asynchronous UI interactions and telemetry rendering

## Debugging Workflow

`CodeSage AI` supports a structured reasoning path:

1. Detect structural and syntactic issues with AST analysis.
2. Extract relevant project context using sliding windows and dependency hints.
3. Build a task-specific prompt for generation, debugging, refactoring, review, documentation, testing, translation, or analysis.
4. Query the configured model provider.
5. Return the final answer together with AST/context telemetry for transparent review.

## Local Setup

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and set your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-5.2
```

### 4. Run the app

```powershell
python app.py
```

Visit [http://localhost:5000](http://localhost:5000).

## One-Click Launch

On Windows, you can start the project with either of these files from the project root:

- [Start CodeSage AI.bat](C:/Users/Administrator/Downloads/AI-Code-Assistant-main%20(1)/AI-Code-Assistant-main/Start%20CodeSage%20AI.bat)
- [start_codesage.ps1](C:/Users/Administrator/Downloads/AI-Code-Assistant-main%20(1)/AI-Code-Assistant-main/start_codesage.ps1)

The launcher will:

- use `.venv` automatically if it exists
- install missing dependencies if needed
- open the app in your browser
- start the local server on `http://127.0.0.1:5000/`

## API Endpoints

- `GET /`: interactive web interface
- `GET /api/health`: health status and configured model
- `POST /api/analyze`: task-aware reasoning endpoint

Supported tasks:

- `generate`
- `debug`
- `refactor`
- `explain`
- `fix`
- `suggest`
- `document`
- `review`
- `tests`
- `translate`
- `complexity`

Example request:

```json
{
  "task": "debug",
  "language": "python",
  "path": "app.py",
  "prompt": "Find the bug and propose a fix.",
  "code": "def divide(a, b):\n    return a / b\n"
}
```

## Docker Deployment

Build and run locally:

```powershell
docker compose up --build
```

For EC2 deployment, use [deploy/ec2/DEPLOY.md](C:/Users/Administrator/Downloads/AI-Code-Assistant-main%20(1)/AI-Code-Assistant-main/deploy/ec2/DEPLOY.md).

## AWS EC2 Deployment Notes

1. Provision an EC2 instance with Docker installed.
2. Copy the project to the instance.
3. Create a production `.env` file with `OPENAI_API_KEY`.
4. Run `docker compose up -d --build`.
5. Expose port `5000` behind Nginx or an AWS load balancer for production traffic.

## Testing

```powershell
pytest
```

## Resume-Style Summary

CodeSage AI is an LLM-powered developer assistant designed to understand, debug, and generate code using context-aware reasoning across multi-file codebases. It includes sliding-window context extraction, AST-backed structural analysis, task-specific prompt pipelines, a modular Flask backend, asynchronous frontend workflows, caching for repeat requests, and containerized deployment support for scalable environments such as AWS EC2.
