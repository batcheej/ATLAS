# Implementation Plan - AITLG

## Goal Description
Build the AI-Driven Interactive Training Lesson Generator (AITLG), a local-first system to convert documents into interactive HTML5 training lessons using Ollama, ComfyUI, and RAG.

## User Review Required
> [!IMPORTANT]
> This system requires **Ollama** and **ComfyUI** to be running locally and accessible via API ports (default 11434 and 8188 respectively).
> The system will be built as a Python application exposing a web interface.

## Proposed Changes

### Project Structure
#### [NEW] [AITLG](file:///d:/AITLG)
- `main.py`: Entry point for the FastAPI application.
- `requirements.txt`: Python dependencies.
- `app/`: Core application logic.
    - `api/`: REST endpoints.
    - `core/`: Business logic (Ingestion, RAG, Generation).
    - `services/`: Clients for Ollama, ComfyUI.
    - `static/`: Frontend assets (HTML/CSS/JS).
    - `templates/`: Jinja2 templates (if needed, or just static HTML).

### Core Infrastructure
#### [NEW] [ingestion.py](file:///d:/AITLG/app/core/ingestion.py)
- Handles PDF/PPTX parsing using `unstructured` or `pypdf`/`python-pptx`.
- Extracts text and images.

#### [NEW] [rag.py](file:///d:/AITLG/app/core/rag.py)
- Manages ChromaDB (or similar local vector store).
- Handles embedding generation via Ollama.

### AI Orchestration
#### [NEW] [llm_client.py](file:///d:/AITLG/app/services/llm_client.py)
- Wrapper for Ollama API interactions.
- Handles prompt construction and structured output parsing.

#### [NEW] [image_client.py](file:///d:/AITLG/app/services/image_client.py)
- Wrapper for ComfyUI API.
- Manages WebSocket connection for progress tracking.

### Lesson Generation
#### [NEW] [generator.py](file:///d:/AITLG/app/core/generator.py)
- Orchestrates the lesson creation flow: Plan -> Content -> Activities -> Assembly.

#### [NEW] [assembler.py](file:///d:/AITLG/app/core/assembler.py)
- Generates the final HTML5 structure.
- Injects H5P-style JS/CSS.

### UI
#### [NEW] [index.html](file:///d:/AITLG/app/static/index.html)
- Simple, modern interface for file upload and status monitoring.

## Verification Plan
### Automated Tests
- Unit tests for file ingestion and text extraction.
- Mock tests for LLM and ComfyUI API calls.

### Manual Verification
- Run the app locally: `uvicorn main:app --reload`
- Upload a sample PDF.
- Verify that:
    1. Text is extracted.
    2. RAG index is built.
    3. Lesson plan is generated.
    4. Final HTML is produced and viewable in browser.
