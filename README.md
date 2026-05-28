# MediaIngestion: AI-Powered Quiz Generator 🎓🚀

Este proyecto automatiza la creación de cuestionarios (quizzes) a partir de grabaciones de clases (video o audio). Utiliza una arquitectura de **RAG (Retrieval-Augmented Generation)** para asegurar que las preguntas se basen estrictamente en el contenido de la clase.

---

## 🛠 Arquitectura Técnica

El sistema utiliza un stack moderno de Inteligencia Artificial:
- **Transcripción:** OpenAI Whisper (vía Docker).
- **Orquestación de IA:** Google Gemini 2.0 Flash (para extracción y generación).
- **Embeddings:** Gemini Embedding 2 (3072 dimensiones).
- **Base de Datos Vectorial:** PostgreSQL + `pgvector`.

---

## 📥 1. Proceso de Ingesta (Ingestion)

La ingesta transforma un archivo multimedia en una base de conocimientos estructurada.

### Paso 1: Transcripción (Speech-to-Text)
- **Acción:** El archivo (MP4/MP3) se envía a un contenedor de **Whisper**.
- **Detalle Técnico:** Whisper procesa el audio y devuelve un texto plano con todo lo dicho en la clase.
- **Script:** `utils.transcribe_audio()`

### Paso 2: Extracción de "Knowledge Chunks" (LLM)
- **Acción:** Gemini analiza la transcripción para extraer piezas discretas de conocimiento.
- **La Regla de Oro:** Cada fragmento debe ser **independiente del contexto**. 
    - *Mal:* "Él nació en 1769."
    - *Bien:* "Napoleón Bonaparte nació en 1769."
- **Script:** `utils.extract_chunks()`

### Paso 3: Vectorización (Embeddings)
- **Acción:** Cada fragmento de texto se convierte en un **vector numérico** de 3072 dimensiones.
- **Concepto:** Este vector representa el "significado matemático" de la frase. Frases con significados similares tendrán vectores cercanos en el espacio.
- **Script:** `utils.get_embedding()`

### Paso 4: Almacenamiento
- **Acción:** Se guarda el texto, el vector, el nombre del archivo fuente y su número de orden en PostgreSQL.
- **Script:** `ingestion.py`

---

## 🧠 2. Proceso de Generación (Generation)

Este flujo responde a la pregunta del usuario creando un examen personalizado.

### Paso 1: Vectorización de la Consulta
- **Acción:** El tema que el usuario escribe (ej. *"Causas de la Revolución"*) se convierte en un vector usando el mismo modelo de la ingesta.

### Paso 2: Búsqueda Semántica (RAG)
- **Acción:** Se realiza una consulta a la base de datos usando **Distancia de Coseno (`<=>`)**.
- **Detalle Técnico:** El sistema busca los 10 fragmentos en la base de datos cuyos vectores sean más parecidos al vector de la consulta del usuario. Esto garantiza que recuperamos información relevante aunque no se usen las mismas palabras exactas.

### Paso 3: Generación del Quiz (Augmented Generation)
- **Acción:** Se construye un "Súper Prompt" que incluye:
    1. Las instrucciones de ser un experto educador.
    2. Los 10 fragmentos recuperados de la base de datos como **única fuente de verdad**.
    3. El tema solicitado por el usuario.
- **Resultado:** Gemini genera un cuestionario en formato Markdown con preguntas de opción múltiple y sus respuestas correctas.

---

## 🚀 Cómo usar el proyecto

### Configuración Inicial
1. Asegúrate de tener Docker corriendo: `docker-compose up -d`.
2. Configura tu `.env` con tu `GEMINI_API_KEY`.
3. Instala dependencias: `pip install -r requirements.txt`.

### Ejecución
1. **Ingesta un video:**
   ```powershell
   python ingestion.py test1.mp4
   ```
2. **Verifica los datos:**
   ```powershell
   python inspect_db.py
   ```
3. **Genera un Quiz:**
   ```powershell
   python generation.py "Tema de la clase"
   ```

---

## 🔍 Scripts de Utilidad
- `database.py`: Inicializa la tabla de vectores y la extensión `pgvector`.
- `inspect_db.py`: Permite ver el contenido de la DB y los primeros 10 valores de los vectores almacenados.
- `check_models.py`: Verifica la conexión con Google Generative AI y lista los modelos disponibles.
