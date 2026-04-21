const form = document.getElementById("analysis-form");
const submitButton = document.getElementById("submit-btn");
const statusPill = document.getElementById("status-pill");
const answer = document.getElementById("answer");
const astOutput = document.getElementById("ast-output");
const contextOutput = document.getElementById("context-output");
const metaOutput = document.getElementById("meta-output");
const taskSelect = document.getElementById("task");
const promptInput = document.getElementById("prompt");
const codeInput = document.getElementById("code");
const languageInput = document.getElementById("language");
const pathInput = document.getElementById("path");
const targetLanguageInput = document.getElementById("target-language");
const targetLanguageField = document.getElementById("target-language-field");
const taskHint = document.getElementById("task-hint");
const featureStrip = document.getElementById("feature-strip");
const randomDemoButton = document.getElementById("random-demo-btn");
const demoCards = document.querySelectorAll(".demo-card");

const taskPresets = {
  generate: {
    hint: "Generate new code from a natural-language request.",
    prompt: "Create a new feature or implementation for this task.",
  },
  refactor: {
    hint: "Improve structure and readability without changing intended behavior.",
    prompt: "Refactor this code for readability, maintainability, and performance.",
  },
  explain: {
    hint: "Explain code behavior, flow, and cross-file relationships.",
    prompt: "Explain this code step by step and mention any issues.",
  },
  fix: {
    hint: "Repair syntax errors, logic bugs, and correctness issues.",
    prompt: "Fix this code and explain the changes.",
  },
  debug: {
    hint: "Trace failure modes, root causes, and corrected code.",
    prompt: "Debug this code, explain the failure mode, and provide a fixed version.",
  },
  suggest: {
    hint: "Suggest valuable next improvements or feature extensions.",
    prompt: "Suggest the best next improvements for this code.",
  },
  document: {
    hint: "Generate developer-facing documentation and usage guidance.",
    prompt: "Generate documentation for this code with examples and caveats.",
  },
  review: {
    hint: "Review code for bugs, regressions, maintainability, and risk.",
    prompt: "Review this code and list the most important findings first.",
  },
  tests: {
    hint: "Create unit tests covering normal, edge, and failure cases.",
    prompt: "Generate unit tests for this code and mention any coverage gaps.",
  },
  translate: {
    hint: "Translate code into another programming language.",
    prompt: "Translate this code to the requested target language while preserving behavior.",
  },
  complexity: {
    hint: "Analyze complexity, maintainability, and optimization opportunities.",
    prompt: "Analyze the time complexity, space complexity, and maintainability of this code.",
  },
};

const demoScenarios = {
  bugfix: {
    task: "debug",
    language: "python",
    path: "src/utils.py",
    prompt: "Debug this function, explain the failure mode, and provide a safe fixed version.",
    code: "def average(values):\n    return sum(values) / len(values)\n",
    target_language: "",
  },
  review: {
    task: "review",
    language: "python",
    path: "services/auth.py",
    prompt: "Review this code and list the most important findings first.",
    code: "def login(user, password):\n    if user == 'admin' and password == 'admin123':\n        return True\n    return False\n",
    target_language: "",
  },
  translate: {
    task: "translate",
    language: "python",
    path: "src/math.py",
    prompt: "Translate this code to the target language while keeping behavior the same.",
    code: "def square(x):\n    return x * x\n",
    target_language: "javascript",
  },
  tests: {
    task: "tests",
    language: "python",
    path: "tests/sample.py",
    prompt: "Generate unit tests for this function with edge cases and failure cases.",
    code: "def clamp(value, low, high):\n    return max(low, min(value, high))\n",
    target_language: "",
  },
};

const setStatus = (label, className) => {
  statusPill.textContent = label;
  statusPill.className = `status-pill ${className}`;
};

const syncTaskUI = (task) => {
  const preset = taskPresets[task];
  taskHint.textContent =
    preset?.hint || "Choose a feature to load a task-specific prompt pattern.";

  if (!promptInput.value.trim() && preset?.prompt) {
    promptInput.value = preset.prompt;
  }

  const showTargetLanguage = task === "translate";
  targetLanguageField.classList.toggle("hidden", !showTargetLanguage);
  if (!showTargetLanguage) {
    targetLanguageInput.value = "";
  }

  document.querySelectorAll(".feature-chip").forEach((chip) => {
    chip.classList.toggle("active", chip.dataset.task === task);
  });
};

const applyScenario = (scenario) => {
  if (!scenario) {
    return;
  }

  taskSelect.value = scenario.task;
  languageInput.value = scenario.language;
  pathInput.value = scenario.path;
  promptInput.value = scenario.prompt;
  codeInput.value = scenario.code;
  targetLanguageInput.value = scenario.target_language || "";
  syncTaskUI(taskSelect.value);

  document.querySelector("#workspace")?.scrollIntoView({ behavior: "smooth", block: "start" });
};

featureStrip.addEventListener("click", (event) => {
  const button = event.target.closest(".feature-chip");
  if (!button) {
    return;
  }

  taskSelect.value = button.dataset.task;
  syncTaskUI(taskSelect.value);
});

taskSelect.addEventListener("change", () => {
  syncTaskUI(taskSelect.value);
});

randomDemoButton?.addEventListener("click", () => {
  const scenarios = Object.values(demoScenarios);
  const choice = scenarios[Math.floor(Math.random() * scenarios.length)];
  applyScenario(choice);
});

demoCards.forEach((card) => {
  card.addEventListener("click", () => {
    applyScenario(demoScenarios[card.dataset.demo]);
  });
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const payload = {
    task: taskSelect.value,
    language: languageInput.value.trim(),
    path: pathInput.value.trim(),
    target_language: targetLanguageInput.value.trim(),
    prompt: promptInput.value,
    code: codeInput.value,
  };

  submitButton.disabled = true;
  setStatus("Thinking...", "loading");
  answer.textContent = "Running task-specific pipeline...";
  astOutput.textContent = "Parsing code structure...";
  contextOutput.textContent = "Collecting sliding-window context...";
  metaOutput.textContent = "Awaiting response...";

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.error || "Request failed.");
    }

    answer.textContent = result.answer;
    astOutput.textContent = JSON.stringify(result.analysis.ast, null, 2);
    contextOutput.textContent = JSON.stringify(result.analysis.context, null, 2);
    metaOutput.textContent = JSON.stringify(
      {
        task: result.task,
        target_language: result.target_language,
        cache: result.cache,
        latency_ms: result.latency_ms,
        architecture: result.architecture,
      },
      null,
      2
    );
    setStatus("Complete", "success");
  } catch (error) {
    answer.textContent = error.message;
    astOutput.textContent = "AST analysis unavailable due to request failure.";
    contextOutput.textContent =
      "Context extraction unavailable due to request failure.";
    metaOutput.textContent = JSON.stringify({ error: error.message }, null, 2);
    setStatus("Error", "error");
  } finally {
    submitButton.disabled = false;
  }
});

syncTaskUI(taskSelect.value);
