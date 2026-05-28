import os
from database import get_connection
from dotenv import load_dotenv

load_dotenv()

def list_chunks():
    print("\n" + "="*50)
    print("DATABASE CONTENT INSPECTOR")
    print("="*50)
    
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Get total count
        cur.execute("SELECT COUNT(*) FROM chunks")
        total = cur.fetchone()[0]
        print(f"Total chunks stored: {total}")
        
        # Get unique source files
        cur.execute("SELECT DISTINCT source_id FROM chunks")
        sources = cur.fetchall()
        print(f"Sources processed: {[s[0] for s in sources]}")
        print("-" * 50)

        # List all chunks ordered by source and then by ingestion order
        cur.execute("""
            SELECT id, source_id, "order", content, vector::text
            FROM chunks 
            ORDER BY source_id, "order"
        """)
        
        rows = cur.fetchall()
        for row in rows:
            id, source, order, content, vector_str = row
            
            # Parse the vector string "[v1, v2, ...]" to get the first 10 elements
            # vector_str comes as '[0.123, -0.456, ...]'
            vector_values = []
            if vector_str:
                # Remove brackets and split
                clean_vec = vector_str.strip('[]').split(',')
                vector_values = [float(v) for v in clean_vec[:10]]

            print(f"ID: {id} | Source: {source} | Order: {order}")
            print(f"Content: {content[:100]}..." if len(content) > 100 else f"Content: {content}")
            print(f"Vector (First 10 values): {vector_values}")
            print("-" * 30)
            
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
    
    print("="*50 + "\n")

if __name__ == "__main__":
    list_chunks()
