# Research Agent 5

Multi-agent research system built with LangChain/LangGraph, ACP subagents, and MCP tool servers.

## What this project does

- Plans a research workflow from a user request.
- Executes research using web and local knowledge base tools.
- Critiques findings and asks for revisions when quality is insufficient.
- Saves the final report to `output/*.md` only after critique approval.
- Supports human-in-the-loop approval/edit/reject before writing a report.

## Architecture

The system consists of 4 runtime components:

1. `search_tools_mcp` (`127.0.0.1:8901`)
   - `web_search` - DuckDuckGo text search
   - `read_url` - fetch and extract article content
   - `knowledge_search` - hybrid retrieval from local indexed PDFs
2. `report_tools_mcp` (`127.0.0.1:8902`)
   - `write_report` - writes final markdown report to disk
3. `subagents_acp` (`127.0.0.1:8903`)
   - `planner_agent`
   - `research_agent`
   - `critic_agent`
4. `supervisor` (started via `app.py`)
   - Orchestrates `plan -> research -> critique -> write_report`
   - Runs up to 2 additional research/critique revision rounds
   - Uses human approval gate on `write_report`

## Requirements

- Python 3.11+ (recommended)
- OpenAI API key
- Installed dependencies from `requirements.txt`

## Installation

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

1. Copy env template:

```powershell
copy .env.example .env
```

2. Fill `.env`:

```env
OPENAI_API_KEY=your_openai_api_key
REGULAR_MODEL_NAME=gpt-4.1-mini
EMBEDDING_MODEL_NAME=text-embedding-3-small
```

You can use any compatible model names available in your OpenAI account.

## Prepare knowledge base (PDF ingestion)

Place PDF files into `data/` and run:

```powershell
python ingest.py
```

This creates:

- `data/index/` - FAISS index
- `data/chunks/chunks.json` - chunked document store for BM25/hybrid retrieval

## Run the system

Open **4 terminals** in project root and run:

### Terminal 1 - Search MCP server

```powershell
python search_tools_mcp/server.py
```

### Terminal 2 - Report MCP server

```powershell
python report_tools_mcp/server.py
```

### Terminal 3 - ACP subagents server

```powershell
python subagents_acp/server.py
```

### Terminal 4 - CLI app (supervisor)

```powershell
python app.py
```

## Usage flow

1. Enter `thread_id` in CLI.
2. Enter a research prompt.
3. Supervisor calls tools in strict order:
   - `plan`
   - `research`
   - `critique`
4. If critique verdict is `REVISE`, extra rounds are executed (max 2).
5. Before saving final report, app asks you to:
   - `approve`, or
   - `edit` (provide feedback), or
   - `reject`
6. Approved report is saved to `output/<filename>.md`.

## Project structure

```text
.
|- app.py
|- ingest.py
|- config.py
|- supervisor/
|  |- agent.py
|  |- tools.py
|  |- system_prompts.py
|  `- schemas.py
|- subagents_acp/
|  |- server.py
|  |- planner_agent/
|  |- research_agent/
|  `- critic_agent/
|- search_tools_mcp/
|  |- server.py
|  |- tools.py
|  |- resources.py
|  `- utils/retriever.py
|- report_tools_mcp/
|  |- server.py
|  |- tools.py
|  `- resources.py
|- data/
`- output/
```

## Notes and troubleshooting

- If `knowledge_search` fails on startup, ensure `python ingest.py` was run successfully.
- All local services bind to `127.0.0.1`; ports `8901`, `8902`, `8903` must be free.
- If PowerShell blocks venv activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

- Type `exit`/`quit`/`bye` in CLI to stop the app.

