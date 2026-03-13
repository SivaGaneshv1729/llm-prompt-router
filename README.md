# LLM-Powered Prompt Router

An intelligent prompt routing service built in Python that dynamically classifies user intentions and routes requests to specialized AI expert personas.

## Overview

This service prevents the use of "mega-prompts" by employing a two-step LLM pipeline:

1. **Classification**: A fast, zero-shot LLM call determines if the user needs a `code` expert, `data` analyst, `writing` coach, `career` advisor, or if the intent is `unclear`. (Optimized for Groq's high-speed inference).
2. **Response Generation**: Using the parsed intention, the system injects the request into a specifically tuned expert system prompt. If the intent is `unclear`, it gracefully asks the user for clarification without querying an expert.

## Core Features

- **Intent Routing**: Supports 4 distinct robust personas.
- **Deterministic JSON Classification**: Classification strictly enforces a JSON output structure (`intent`, `confidence`).
- **Resilience**: A fully functional error-handling system falls back to `'unclear'` if API rate limits hit or the classification LLM returns malformed JSON.
- **Observability**: Automatically logs every evaluated request to `route_log.jsonl`.

## Setup and Installation

### Prerequisites

- Docker and Docker Compose
- An authorized Groq API Key

### Steps

1. **Clone the repository and enter the directory.**
2. **Set up Environment Variables**:
   Copy `.env.example` to `.env` and insert your Groq API key.

   ```bash
   cp .env.example .env
   ```

   _(Edit `.env` and set `GROQ_API_KEY=gsk_...`)_

3. **Run via Docker Compose**:
   ```bash
   docker-compose up --build
   ```

## Local Development (Without Docker)

1. Ensure Python 3.11+ is installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

## Files

- `main.py`: The entry point that runs through 15 system-testing scenarios.
- `router.py`: Contains the `classify_intent` and `route_and_respond` business logic.
- `prompts.py`: Configuration file holding the classifier prompt and expert personas.
- `route_log.jsonl`: Output log file tracking actions.
