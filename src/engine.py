"""AI chat engine using local Ollama."""
import requests
from typing import List


class AIEngine:
    def __init__(self, model="llama3.2", host="http://localhost:11434"):
        self.model = model
        self.host = host
        self.api_url = f"{host}/api/generate"
    
    def is_available(self) -> bool:
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def get_installed_models(self) -> List[str]:
        try:
            response = requests.get(f"{self.host}/api/tags")
            data = response.json()
            return [m['name'] for m in data.get('models', [])]
        except:
            return []
    
    def generate(self, prompt: str, context: str = "") -> str:
        if not self.is_available():
            return "ERROR: Ollama is not running. Please start Ollama first."
        
        full_prompt = f"""You are a helpful document assistant. Use the provided context to answer questions accurately and concisely.

Context:
{context}

User Question: {prompt}

Answer:"""
        
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 500
            }
        }
        
        try:
            response = requests.post(self.api_url, json=payload, timeout=60)
            response.raise_for_status()
            return response.json().get("response", "No response generated.")
        except requests.exceptions.ConnectionError:
            return "ERROR: Cannot connect to Ollama. Is it running?"
        except requests.exceptions.Timeout:
            return "ERROR: Request timed out. The model may be loading."
        except Exception as e:
            return f"ERROR: {str(e)}"
    
    def summarize(self, text: str, max_length: str = "short") -> str:
        length_instruction = {
            "short": "Provide a brief 2-3 sentence summary.",
            "medium": "Provide a paragraph summary of key points.",
            "detailed": "Provide a comprehensive summary with main points and conclusions."
        }.get(max_length, "Provide a brief summary.")
        
        prompt = f"""Summarize the following document. {length_instruction}

Document:
{text[:4000]}

Summary:"""
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.3, "num_predict": 400}
        }
        
        try:
            response = requests.post(self.api_url, json=payload, timeout=60)
            return response.json().get("response", "Could not generate summary.")
        except Exception as e:
            return f"Error: {str(e)}"