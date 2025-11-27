import requests
import json
from typing import List, Dict, Any, Optional

from app.core.config import get_settings

class OllamaClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or get_settings().ollama_url

    def generate(self, model: str, prompt: str, system: str = "", format: str = "") -> str:
        """
        Generate text using Ollama.
        """
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": model,
            "prompt": prompt,
            "system": system,
            "stream": False
        }
        if format == "json":
            payload["format"] = "json"

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json().get("response", "")
        except requests.exceptions.RequestException as e:
            print(f"Error calling Ollama: {e}")
            raise Exception(f"Ollama API Error: {str(e)}")

    def chat(self, model: str, messages: List[Dict[str, str]], format: str = "") -> str:
        """
        Chat completion using Ollama.
        """
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": model,
            "messages": messages,
            "stream": False
        }
        if format == "json":
            payload["format"] = "json"

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json().get("message", {}).get("content", "")
        except requests.exceptions.RequestException as e:
            print(f"Error calling Ollama: {e}")
            raise Exception(f"Ollama API Error: {str(e)}")

    def embed(self, model: str, input_text: str) -> List[float]:
        """
        Generate embeddings for a single string.
        """
        url = f"{self.base_url}/api/embeddings"
        payload = {
            "model": model,
            "prompt": input_text
        }

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json().get("embedding", [])
        except requests.exceptions.RequestException as e:
            print(f"Error calling Ollama embeddings: {e}")
            raise Exception(f"Ollama API Error: {str(e)}")
