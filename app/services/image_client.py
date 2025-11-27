import websocket
import uuid
import json
import urllib.request
import urllib.parse
import requests
from typing import Dict, Any, Optional
from app.core.config import get_settings

class ComfyUIClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or get_settings().comfyui_url
        # Parse host and port for websocket
        parsed = urllib.parse.urlparse(self.base_url)
        self.server_address = f"{parsed.hostname}:{parsed.port}"
        self.client_id = str(uuid.uuid4())

    def queue_prompt(self, prompt: Dict[str, Any]) -> Dict[str, Any]:
        p = {"prompt": prompt, "client_id": self.client_id}
        data = json.dumps(p).encode('utf-8')
        url = f"{self.base_url}/prompt"
        req = urllib.request.Request(url, data=data)
        return json.loads(urllib.request.urlopen(req).read())

    def get_image(self, filename: str, subfolder: str, folder_type: str) -> bytes:
        data = {"filename": filename, "subfolder": subfolder, "type": folder_type}
        url_values = urllib.parse.urlencode(data)
        with urllib.request.urlopen(f"{self.base_url}/view?{url_values}") as response:
            return response.read()

    def get_history(self, prompt_id: str) -> Dict[str, Any]:
        with urllib.request.urlopen(f"{self.base_url}/history/{prompt_id}") as response:
            return json.loads(response.read())

    def generate_image(self, workflow: Dict[str, Any]) -> Optional[bytes]:
        """
        Execute a workflow and return the first generated image.
        This is a simplified synchronous implementation.
        """
        try:
            # 1. Connect to WebSocket
            ws = websocket.WebSocket()
            ws.connect(f"ws://{self.server_address}/ws?clientId={self.client_id}")
            
            # 2. Queue prompt
            prompt_response = self.queue_prompt(workflow)
            prompt_id = prompt_response['prompt_id']
            
            # 3. Wait for completion
            while True:
                out = ws.recv()
                if isinstance(out, str):
                    message = json.loads(out)
                    if message['type'] == 'executing':
                        data = message['data']
                        if data['node'] is None and data['prompt_id'] == prompt_id:
                            break # Execution finished
            
            # 4. Get history to find output images
            history = self.get_history(prompt_id)[prompt_id]
            for node_id in history['outputs']:
                node_output = history['outputs'][node_id]
                if 'images' in node_output:
                    for image in node_output['images']:
                        return self.get_image(image['filename'], image['subfolder'], image['type'])
                        
            return None
            
        except Exception as e:
            print(f"Error generating image: {e}")
            return None
