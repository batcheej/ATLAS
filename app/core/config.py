from pydantic import BaseModel

class Settings(BaseModel):
    ollama_url: str = "http://localhost:11434"
    comfyui_url: str = "http://localhost:8188"
    enable_comfyui: bool = True
    llm_model: str = "llama3.1:8b"

settings = Settings()

def get_settings():
    return settings

def update_settings(new_settings: Settings):
    global settings
    settings = new_settings
