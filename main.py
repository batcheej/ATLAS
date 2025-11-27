from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import shutil
import os
from app.core.ingestion import DocumentIngestor
from app.core.rag import RAGPipeline

app = FastAPI(title="AITLG")

from app.core.config import get_settings, update_settings, Settings
from app.core.ingestion import DocumentIngestor
from app.core.rag import RAGPipeline
from app.core.generator import LessonGenerator

app = FastAPI(title="AITLG")

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Initialize core components
ingestor = DocumentIngestor()
# Delay RAG initialization or allow it to be lazy-loaded/re-initialized
rag = RAGPipeline() 
generator = LessonGenerator() 

@app.get("/config")
def get_config():
    return get_settings()

@app.post("/config")
def set_config(settings: Settings):
    update_settings(settings)
    # Re-initialize components that depend on config if needed
    global rag
    rag = RAGPipeline() # Re-init to pick up new Ollama URL
    return {"status": "updated"}

@app.post("/generate")
def generate_lesson(filename: str):
    try:
        # 1. Generate Plan
        plan = generator.generate_lesson_plan(filename)
        if "error" in plan:
            return plan
            
        # 2. Generate Content
        modules_content = []
        for module in plan.get("modules", []):
            content = generator.generate_module_content(
                module["title"], 
                module["topics"],
                activity_idea=module.get("activity_idea", "")
            )
            modules_content.append(content)
            
        # 3. Assemble Lesson
        from app.core.assembler import HTML5Assembler
        assembler = HTML5Assembler()
        lesson_url = assembler.assemble_lesson(plan, modules_content)
        
        return {
            "status": "completed",
            "lesson_url": lesson_url,
            "plan": plan
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("app/static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        file_location = f"uploads/{file.filename}"
        os.makedirs("uploads", exist_ok=True)
        
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Process file
        result = ingestor.process_file(file_location)
        
        # Add to RAG
        rag.add_documents(result['text_segments'])
        
        return {
            "filename": file.filename,
            "status": "processed",
            "pages": result['metadata']['page_count'],
            "images_extracted": len(result['images'])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
