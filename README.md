# ATLAS - AI-Driven Interactive Training Lesson Generator

ATLAS (AI Training Lesson Assembly System) is a self-contained, locally-hosted AI solution that converts raw source documents (PDF, PPTX) into fully-structured, interactive HTML5 training lessons with gamification.

## Features

- 📄 **Document Ingestion**: Process PDF and PPTX files
- 🤖 **AI-Powered Content Generation**: Uses local Ollama LLM for intelligent content creation
- 🎨 **Professional Design**: H5P-inspired, modern, responsive interface
- 🎯 **Interactive Activities**: Auto-generated quizzes, fill-in-the-blank, and more
- 🏆 **Gamification**: Points, progress tracking, and completion rewards
- 🖼️ **Optional Image Generation**: ComfyUI integration for AI-generated visuals
- 📚 **RAG Pipeline**: ChromaDB-powered retrieval for context-aware content
- 🌐 **Self-Contained Output**: Generates standalone HTML5 lessons

## Architecture

```
AITLG/
├── app/
│   ├── core/
│   │   ├── ingestion.py      # PDF/PPTX processing
│   │   ├── rag.py             # RAG pipeline with ChromaDB
│   │   ├── generator.py       # Lesson & activity generation
│   │   ├── assembler.py       # HTML5 output assembly
│   │   └── config.py          # Configuration management
│   ├── services/
│   │   ├── llm_client.py      # Ollama integration
│   │   └── image_client.py    # ComfyUI integration
│   ├── static/
│   │   ├── index.html         # Web UI
│   │   └── lessons/           # Generated lessons
│   └── workflows/
│       └── t2i.json           # ComfyUI workflow
├── main.py                    # FastAPI application
└── requirements.txt           # Python dependencies
```

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai/) with a model installed (e.g., `llama3.1:8b`)
- (Optional) [ComfyUI](https://github.com/comfyanonymous/ComfyUI) for image generation

## Installation

1. Clone the repository:
```bash
git clone https://github.com/batcheej/ATLAS.git
cd ATLAS
```

2. Create a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Ensure Ollama is running with your preferred model:
```bash
ollama pull llama3.1:8b
ollama serve
```

## Usage

1. Start the application:
```bash
uvicorn main:app --reload
```

2. Open your browser to `http://localhost:8000`

3. Configure AI services:
   - Set Ollama URL (default: `http://localhost:11434`)
   - Set LLM model name (e.g., `llama3.1:8b`)
   - Optionally enable ComfyUI for image generation

4. Upload a source document (PDF or PPTX)

5. Click "Generate Lesson Plan" to create your interactive lesson

6. View the generated lesson with interactive activities and gamification!

## Configuration

All settings are configurable via the web UI:

- **Ollama URL**: Local Ollama instance endpoint
- **LLM Model**: Model name (must be pulled in Ollama)
- **ComfyUI URL**: ComfyUI instance endpoint (optional)
- **Enable ComfyUI**: Toggle image generation on/off

## Generated Lesson Features

- **Modern Design**: Purple gradient theme with card-based layout
- **Learning Objectives**: Clearly displayed at the top
- **Structured Content**: Overview, key points, and takeaways for each topic
- **Interactive Activities**: Auto-generated quizzes and exercises
- **Gamification Bar**: Real-time score and progress tracking
- **Smooth Navigation**: Sticky nav with smooth scrolling
- **Responsive**: Mobile-friendly design

## Technology Stack

- **Backend**: FastAPI, Python 3.10+
- **LLM**: Ollama (local inference)
- **Vector DB**: ChromaDB
- **Image Generation**: ComfyUI (optional)
- **Document Processing**: PyPDF, python-pptx
- **Frontend**: Vanilla HTML/CSS/JavaScript with Inter font

## Development

The project follows a modular architecture:

1. **Ingestion Layer**: Extracts text and images from documents
2. **RAG Layer**: Stores and retrieves relevant context
3. **Generation Layer**: Creates lesson plans and content using LLM
4. **Assembly Layer**: Compiles everything into HTML5

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- Inspired by [H5P](https://h5p.org/) for interactive content design
- Built with [Ollama](https://ollama.ai/) for local LLM inference
- Uses [ChromaDB](https://www.trychroma.com/) for vector storage
