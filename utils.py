import os
import requests
import google.generativeai as genai
from typing import List
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
GENAI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GENAI_API_KEY)

# Whisper Configuration
WHISPER_URL = os.getenv("WHISPER_URL", "http://localhost:8000/v1/audio/transcriptions")

class KnowledgeChunks(BaseModel):
    chunks: List[str]

def transcribe_audio(file_path: str) -> str:
    """Transcribe audio using the Whisper container."""
    with open(file_path, "rb") as f:
        files = {"file": f}
        data = {"model": "whisper-1"} # Model name might vary depending on the container
        response = requests.post(WHISPER_URL, files=files, data=data)
        response.raise_for_status()
        return response.json()["text"]

def extract_chunks(transcription: str) -> List[str]:
    """Extract context-independent knowledge chunks using Gemini."""
    model = genai.GenerativeModel("gemini-2.5-flash")
    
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
    """
    
    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            response_schema=KnowledgeChunks
        )
    )
    
    # Parse structured output
    import json
    data = json.loads(response.text)
    return data.get("chunks", [])

def get_embedding(text: str) -> List[float]:
    """Get embedding for a text chunk using Gemini."""
    result = genai.embed_content(
        model="models/gemini-embedding-2",
        content=text,
        task_type="retrieval_document"
    )
    return result["embedding"]
