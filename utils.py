import os
import requests
import json
from typing import List
from dotenv import load_dotenv

load_dotenv()

# Ollama Configuration
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL", "llama3.2")
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

# Whisper Configuration
WHISPER_URL = os.getenv("WHISPER_URL", "http://localhost:8000/v1/audio/transcriptions")

def transcribe_audio(file_path: str) -> str:
    """Transcribe audio using the Whisper container."""
    with open(file_path, "rb") as f:
        files = {"file": f}
        data = {"model": "whisper-1"} 
        response = requests.post(WHISPER_URL, files=files, data=data)
        response.raise_for_status()
        return response.json()["text"]

def extract_chunks(transcription: str) -> List[str]:
    """Extract context-independent knowledge chunks using Ollama."""
    url = f"{OLLAMA_URL}/api/chat"
    
    prompt = f"""
    Analyze the following transcription from a class. 
    Extract discrete, context-independent "Knowledge Chunks".
    
    Rules for Chunks:
    1. Each chunk must represent a single piece of knowledge.
    2. Each chunk MUST be independent of previous or future context. 
    3. Always mention the subject. (e.g., instead of "It happened in 1789", use "The French Revolution happened in 1789").
    4. Remove filler words, greetings, or irrelevant comments.
    5. Maintain the logical order of the information.
    
    Transcription:
    {transcription}
    
    Respond in JSON format with a list of strings called 'chunks'.
    Example: {{"chunks": ["Chunk 1", "Chunk 2"]}}
    """
    
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": "You are an expert assistant that extracts structured knowledge. You always respond in JSON format."},
            {"role": "user", "content": prompt}
        ],
        "format": "json",
        "stream": False
    }
    
    response = requests.post(url, json=payload)
    response.raise_for_status()
    
    data = response.json()
    message_content = data.get("message", {}).get("content", "")
    
    try:
        parsed = json.loads(message_content)
        return parsed.get("chunks", [])
    except json.JSONDecodeError:
        print("Error: Could not parse JSON from Ollama response.")
        return []

def generate_text(prompt: str, system_prompt: str = "You are a helpful assistant.") -> str:
    """Generate text using Ollama."""
    url = f"{OLLAMA_URL}/api/chat"
    
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "stream": False
    }
    
    response = requests.post(url, json=payload)
    response.raise_for_status()
    
    data = response.json()
    return data.get("message", {}).get("content", "")

def get_embedding(text: str) -> List[float]:
    """Get embedding for a text chunk using Ollama."""
    url = f"{OLLAMA_URL}/api/embed"
    
    payload = {
        "model": EMBED_MODEL,
        "input": text
    }
    
    response = requests.post(url, json=payload)
    response.raise_for_status()
    
    data = response.json()
    # Ollama /api/embed returns {"embeddings": [[...]]} if input was a list or string
    # Depending on version it might be {"embedding": [...]}
    if "embeddings" in data:
        return data["embeddings"][0]
    return data.get("embedding", [])
