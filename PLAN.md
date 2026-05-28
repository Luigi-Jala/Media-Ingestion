# MediaIngestion Project: AI-Powered Quiz Generator

This project aims to automate the creation of quizzes from recorded classes (MP4/MP3) by leveraging transcription, LLM-based knowledge extraction, and vector-based similarity search.

## System Architecture

The system is divided into two primary workflows: **Media Processing (Ingestion)** and **Quiz Generation**.

---

### Workflow 1: Media Processing (Ingestion)

The goal of this flow is to transform raw audio/video files into a searchable knowledge base of independent chunks.

1.  **Transcription (Speech-to-Text):**
    *   **Tool:** OpenAI Whisper (deployed via Docker).
    *   **Input:** MP4 or MP3 file.
    *   **Output:** Full text transcription.

2.  **Knowledge Chunking (LLM Extraction):**
    *   **Tool:** LLM (e.g., Gemini/GPT-4) with Structured Output.
    *   **Logic:** The LLM processes the transcription and extracts discrete "Knowledge Chunks".
    *   **Requirement:** Chunks must be **context-independent**. (e.g., "The French Revolution occurred in year X" instead of "It occurred in year X").
    *   **Output:** A structured list of self-contained knowledge statements.

3.  **Vectorization (Embeddings):**
    *   **Tool:** Embedding Model API.
    *   **Action:** Convert each knowledge chunk into a high-dimensional vector.

4.  **Storage (Vector Database):**
    *   **Tool:** PostgreSQL with `pgvector` extension (Dockerized).
    *   **Schema:** Table `chunks` with:
        *   `id`: Primary Key.
        *   `vector`: Embedding data.
        *   `content`: The original text chunk.
        *   `source_id`: Reference to the original file.
        *   `order`: Sequence index in the transcription.

---

### Workflow 2: Quiz Generation

The goal of this flow is to generate relevant quiz questions based on a user's topic of interest.

1.  **User Input:**
    *   **Input:** A specific topic or prompt (e.g., "The French Revolution").

2.  **Prompt Vectorization:**
    *   **Action:** Convert the user prompt into an embedding using the same model as in Workflow 1.

3.  **Similarity Search (RAG):**
    *   **Action:** Perform a similarity search in the `pgvector` database to retrieve the top-K chunks related to the user prompt.

4.  **Quiz Generation:**
    *   **Tool:** LLM.
    *   **Action:** Feed the user prompt and the retrieved chunks into the LLM.
    *   **Prompt:** "Based on the following context, create 5 quiz questions about: [User Topic]"
    *   **Output:** A structured quiz (JSON/Markdown).

---

## Technical Stack (Finalized)

*   **Language:** Python 3.10+
*   **AI Provider:** Local LLM via **Ollama** (Docker)
    *   **LLM:** `llama3.2` (3B) for chunking and quiz generation.
    *   **Embeddings:** `nomic-embed-text` (768 dimensions).
*   **Infrastructure (Docker):**
    *   **Database:** PostgreSQL 16 + `pgvector`.
    *   **ASR:** Whisper ASR API (e.g., `fedirz/faster-whisper-server`).
    *   **LLM Engine:** Ollama with GPU Support.
*   **Orchestration:** Docker Compose.

