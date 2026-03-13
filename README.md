# LLM-Powered Prompt Router (Groq Edition) 🚀

An intelligent, high-speed intent classification and routing service that directs user queries to specialized AI expert personas. Built with Python, Docker, and the Groq Cloud API for ultra-low latency inference.

## 📖 Table of Contents
- [Project Overview](#-project-overview)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Expert Personas](#-expert-personas)
- [Setup & Installation](#-setup--installation)
- [Usage](#-usage)
- [Observability & Logging](#-observability--logging)
- [Resiliency & Error Handling](#-resiliency--error-handling)
- [Project Structure](#-project-structure)

---

## 🏗 Project Overview

The **LLM-Powered Prompt Router** solves the "Mega-Prompt" problem. Instead of using a single, massive, and expensive prompt for all tasks, this service identifies user intent and routes it to a lean, highly-specialized "expert" persona. This results in:
- **Higher Accuracy**: Specific experts get specific instructions.
- **Lower Costs**: Smaller, targeted prompts reduce token usage.
- **Better Performance**: Faster response times by avoiding unnecessary context.

## ⚙️ Architecture

The system operates as a **two-step pipeline**:

1.  **The Classifier**: A lightweight, deterministic LLM call that parses the user's message and selects the most appropriate expert persona. It outputs a standardized JSON object: `{"intent": "code", "confidence": 0.95}`.
2.  **The Expert Persona**: Based on the classification, the request is injected into a specialized system prompt. If the intent is `unclear`, the system gracefully asks for clarification instead of wasting resources on an LLM query.

## 🛠 Tech Stack

- **Core**: Python 3.11+
- **LLM API**: [Groq Cloud](https://groq.com/) (using `llama-3.3-70b-versatile`)
- **Containerization**: Docker & Docker Compose
- **Configuration**: `dotenv` for environment variable management
- **Logging**: JSON Lines (`.jsonl`) for structured audit trails

## 🧙 Expert Personas

The router supports four built-in specialist personas, managed in `prompts.py`:

| Persona | Responsibility | Behavior |
| :--- | :--- | :--- |
| **Code Expert** | Technical Implementation | Provides production-ready code with minimal conversational chatter. |
| **Data Analyst** | Statistical Interpretation | Interprets patterns, suggests visualizations, and uses statistical terminology. |
| **Writing Coach** | Text Refinement | Provides constructive feedback on clarity/tone without rewriting the text. |
| **Career Advisor** | Actionable Career Advice | Asks clarifying questions and provides concrete steps for career growth. |

## 🚀 Setup & Installation

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed.
- A **Groq API Key** (obtainable from the [Groq Console](https://console.groq.com/keys)).

### Steps
1.  **Clone the Repository**
2.  **Configure Environment Variables**:
    Copy the example environment file:
    ```bash
    cp .env.example .env
    ```
    Open `.env` and add your key:
    ```env
    GROQ_API_KEY=gsk_your_key_here
    ```
3.  **Launch with Docker**:
    ```bash
    docker-compose up --build
    ```

---

## 🏃 Usage

### Running the Test Suite
The project comes with a built-in test loop in `main.py` that processes 15 diverse scenarios (Code, Data, Career, Writing, and Unclear queries). 

### Modifying Test Scenarios
To test your own prompts, modify the `TEST_MESSAGES` list in `main.py`.

### Local Development (Manual)
If you prefer to run without Docker:
```bash
pip install -r requirements.txt
python main.py
```

## 📊 Observability & Logging

Every request made to the router is logged to `route_log.jsonl`. This provides a complete audit trail of:
- `intent`: The detected category.
- `confidence`: Probability score of the detection.
- `user_message`: The raw input.
- `final_response`: The expert's output.

**Example Entry:**
```json
{"intent": "code", "confidence": 1.0, "user_message": "how do i sort a list in python?", "final_response": "```python\nmy_list.sort()\n```"}
```

## 🛡 Resiliency & Error Handling

- **Lazy Client Initialization**: The Groq client is initialized only when needed, preventing crashes during module imports if keys are missing.
- **Exponential Backoff**: Includes built-in retry logic (up to 3 retries) with sleeping buffers to handle `429 Too Many Requests` or `RESOURCE_EXHAUSTED` errors from the API.
- **Safe Fallbacks**: If classification fails or returns invalid JSON, the system defaults to an `unclear` intent and asks the user for more context.

## 📂 Project Structure

```text
llm-prompt-router/
├── main.py            # Test suite & entry point
├── router.py          # Core routing logic & Groq integration
├── prompts.py         # System prompt definitions (Experts & Classifier)
├── requirements.txt   # Python dependencies
├── .env.example       # Template for API keys
├── .gitignore         # Prevents secrets from being committed
├── Dockerfile         # Container build instructions
├── docker-compose.yml # Service orchestration
└── route_log.jsonl    # Transaction logs (auto-generated)
```

---
*Created with focus on high-speed intent-based routing.*
