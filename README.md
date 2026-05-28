# MediaIngestion: AI-Powered Quiz Generator 🎓🚀 (Local Edition)

Este proyecto automatiza la creación de cuestionarios (quizzes) a partir de grabaciones de clases (video o audio). Utiliza una arquitectura de **RAG (Retrieval-Augmented Generation)** 100% local para asegurar privacidad y control total.

---

## 🛠 Arquitectura Técnica

El sistema utiliza un stack moderno de IA ejecutándose localmente:
- **Transcripción:** OpenAI Whisper (vía Docker).
- **Motor LLM Local:** **Ollama** (vía Docker con soporte GPU).
- **LLM:** `llama3.2` (3B) - Ligero y optimizado para 16GB RAM.
- **Embeddings:** `nomic-embed-text` (768 dimensiones).
- **Base de Datos Vectorial:** PostgreSQL + `pgvector`.

---

## 📥 1. Proceso de Ingesta (Ingestion)

1. **Transcripción:** El audio se procesa en el contenedor de Whisper.
2. **Chunking Local:** Ollama (`llama3.2`) extrae fragmentos independientes en formato JSON.
3. **Vectorización:** Cada fragmento se convierte en un vector de 768 dimensiones usando `nomic-embed-text`.
4. **Almacenamiento:** Se guarda en la DB vectorial para búsquedas futuras.

---

## 🧠 2. Proceso de Generación (Generation)

1. **RAG:** El sistema busca en la DB local los fragmentos más parecidos a tu consulta usando **Distancia de Coseno**.
2. **Inferencia Local:** Se inyectan esos fragmentos en un prompt para `llama3.2`, que genera el quiz final en Markdown.

---

## 🚀 Instalación y Configuración

### 1. Levantar la Infraestructura
Asegúrate de tener instalados los drivers de NVIDIA y el **NVIDIA Container Toolkit** si vas a usar GPU.
```powershell
docker-compose up -d
```

### 2. Descargar Modelos (Solo la primera vez)
Ollama necesita descargar los pesos de los modelos dentro de su contenedor:
```powershell
docker exec -it ollama ollama pull llama3.2
docker exec -it ollama ollama pull nomic-embed-text
```

### 3. Configurar Entorno
Copia el archivo `.env.example` a `.env` y ajusta si es necesario (por defecto ya apunta a `localhost`).

### 4. Ejecutar
- **Ingesta:** `python ingestion.py test1.mp4`
- **Quiz:** `python generation.py "Tu Tema"`

---

## 🔍 Scripts de Utilidad
- `inspect_db.py`: Permite ver los chunks y los primeros 10 valores de los vectores (768 dims).
- `database.py`: Inicializa la base de datos con la dimensión correcta para el modelo local.
