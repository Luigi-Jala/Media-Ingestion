import sys
import os
from database import get_connection
from utils import transcribe_audio, extract_chunks, get_embedding

def process_media(file_path: str, source_id: str = None):
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        return

    if source_id is None:
        source_id = os.path.basename(file_path)

    print(f"Step 1: Transcribing {file_path}...")
    transcription = transcribe_audio(file_path)
    print("\n--- FULL TRANSCRIPTION ---\n")
    print(transcription)
    print("\n---------------------------\n")

    print("Step 2: Extracting knowledge chunks...")
    chunks = extract_chunks(transcription)
    print(f"Extracted {len(chunks)} chunks:")
    for i, chunk in enumerate(chunks):
        print(f"  [{i}] {chunk}")

    print("\nStep 3 & 4: Vectorizing and storing chunks...")

    conn = get_connection()
    cur = conn.cursor()
    
    for i, content in enumerate(chunks):
        print(f" Processing chunk {i+1}/{len(chunks)}...")
        vector = get_embedding(content)
        
        cur.execute(
            "INSERT INTO chunks (content, vector, source_id, \"order\") VALUES (%s, %s, %s, %s)",
            (content, vector, source_id, i)
        )
    
    conn.commit()
    cur.close()
    conn.close()
    print("Ingestion completed successfully.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingestion.py <path_to_media_file>")
    else:
        process_media(sys.argv[1])
