import sys
import os
import google.generativeai as genai
from database import get_connection
from utils import get_embedding
from dotenv import load_dotenv

load_dotenv()

def generate_quiz(user_topic: str, num_questions: int = 5):
    print(f"\nStep 1 & 2: Vectorizing user prompt: '{user_topic}'...")
    query_vector = get_embedding(user_topic)
    vector_sample = str(query_vector[:5])[:-1] + ", ...]"
    print(f" [Query Vector] Dim: {len(query_vector)} | Sample: {vector_sample}")

    print("\nStep 3: Searching for similar chunks in the database (RAG)...")
    conn = get_connection()
    cur = conn.cursor()
    
    # Similarity search using <=> (cosine distance)
    # We select the content, the 'order', and the calculated distance
    cur.execute("""
        SELECT content, "order", (vector <=> %s::vector) as distance
        FROM chunks 
        ORDER BY distance 
        LIMIT 10
    """, (query_vector,))
    
    results = cur.fetchall()
    context_chunks = [row[0] for row in results]
    
    print(f"FOUND {len(results)} RELEVANT CHUNKS:")
    print("-" * 30)
    for i, (content, order_id, distance) in enumerate(results):
        print(f"Result #{i+1} [Ingestion Order: {order_id}] | Cosine Distance: {distance:.4f}:")
        print(f"Content: {content}")
        print("-" * 30)

    cur.close()
    conn.close()

    if not context_chunks:
        print("No relevant information found in the database to generate a quiz.")
        return

    print("\nStep 4: Generating quiz using LLM...")
    context_text = "\n".join([f"- {c}" for c in context_chunks])
    
    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = f"""
    You are an expert educator. Based on the following context extracted from a class, 
    generate a quiz with {num_questions} multiple-choice questions about '{user_topic}'.
    
    Context:
    {context_text}
    
    Instructions:
    1. Each question must have 4 options (A, B, C, D).
    2. Indicate the correct answer for each question.
    3. Ensure the questions are directly based on the provided context.
    4. If there isn't enough information in the context to create {num_questions} questions, create as many as you can.
    
    Output the quiz in a clear Markdown format.
    """
    
    print("\n" + "="*50)
    print("FINAL PROMPT SENT TO LLM:")
    print("="*50)
    print(prompt)
    print("="*50 + "\n")
    
    response = model.generate_content(prompt)
    print("\n--- GENERATED QUIZ ---\n")
    print(response.text)
    return response.text

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generation.py <user_topic>")
    else:
        topic = " ".join(sys.argv[1:])
        generate_quiz(topic)
