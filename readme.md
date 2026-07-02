# Enterprise Local RAG System

An enterprise-grade, locally executed Retrieval-Augmented Generation (RAG) system with structured logging, central configurations, timed evaluation, FastAPI REST services, and a premium glassmorphic Streamlit analytics dashboard.

![Dashboard Preview](assets/dashboard_mockup.png)

## System Architecture

```
+------------------+      (HTTP)      +------------------+
|                  | ------------>>> |                  |
|  Streamlit UI    |                 |   FastAPI App    |
|  (User Portal)   | <<<------------ |   (REST API)     |
|                  |      (JSON)      +------------------+
+------------------+                            |
                                                | (Pipes Data)
                                                v
+------------------+                  +------------------+
|                  |                  |                  |
|    Ollama LLM    |                  |   RAG Pipeline   |
|   (llama3.2)     |                  |   Orchestration  |
+------------------+                  +------------------+
         ^                                      |
         | (Queries Prompt)                     | (Queries Context)
         |                                      v
+------------------+                  +------------------+
|                  |                  |                  |
| Prompt Builder   |                  |  ChromaDB Store  |
|                  |                  | (Vector Storage) |
+------------------+                  +------------------+
```

### Components Summary

1. **Streamlit UI**: A space-dark frontend dashboard containing analytics telemetry cards, file upload utilities, index managers, and chat memory sessions.
2. **FastAPI REST API**: Decouples client queries and management commands from the underlying pipeline, offering `/health`, `/stats`, `/upload`, `/index`, `/reset`, and `/ask` endpoints.
3. **RAG Pipeline**: Resolves semantic query embeddings, fetches matching document chunks from ChromaDB, constructs optimized anti-hallucination prompts, and runs local Ollama inference.
4. **Vector Database**: Persists document chunk hashes, text, and embeddings locally using ChromaDB collections.
5. **Evaluator**: Standardizes system turn analytics (generation latencies, chunk usage limits, context volumes).

---

## Setup & Ingest Instructions

### Prerequisites
- **Python 3.10+** (Tested on Python 3.14 on Windows)
- **Ollama** installed and running locally with the `llama3.2` model pulled:
  ```bash
  ollama pull llama3.2
  ```

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd RAG
   ```

2. **Create and activate a virtual environment**:
   ```powershell
   # Windows PowerShell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   # Or install core dependencies manually:
   pip install langchain-core langchain-community sentence-transformers chromadb ollama fastapi uvicorn requests streamlit pydantic
   ```

---

## Running the Application

To run the complete system, launch the services in separate terminal windows with the virtual environment activated:

### Step 1: Start the FastAPI API Backend
Start Uvicorn to host the REST API service (binds to port 8000 by default):
```powershell
uvicorn app.api.server:app --port 8000 --reload
```
You can view the interactive Swagger API documentation at: `http://127.0.0.1:8000/docs`.

### Step 2: Start the Streamlit Dashboard UI
Start the web client interface (binds to port 8501 by default):
```powershell
streamlit run app/ui/streamlit_app.py
```
Open your browser and navigate to: `http://localhost:8501`.

---

## How to Use the Streamlit UI

1. **Conversations Workspace (Main Panel - Left)**: Type questions into the chat input field and hit "Send Query". The dashboard persists the conversation history inside the chat container.
2. **Context Inspector (Main Panel - Right)**: Displays matching source files, page numbers, and text snippets used as prompt context for the latest question.
3. **System Connection Sidebar**: Shows the live network connectivity status to the FastAPI backend.
4. **Collection Management Sidebar**:
   - **Upload PDFs**: Drag and drop PDF files into the sidebar box, and click **Upload to Storage**.
   - **Run Document Indexing**: Recomputes embeddings and populates the vector store with files stored in your local directory.
   - **Wipe Database Collection**: Wipes document collections to start fresh.

---

## Document Ingestion Behavior

### Upload Feature Details
The **Upload to Storage** feature in the sidebar panel takes files uploaded through the web browser UI and sends them via a multipart HTTP stream to the FastAPI backend at `POST /upload`. 

- **Target Path**: The backend writes these files directly into the project's central raw data folder (`data/raw/`).
- **Data Safety**: Using the upload feature **does NOT ignore** existing files in `data/raw/`. 
- **Indexing Loop**: When you click **Run Document Indexing**, the database indexer scans the entire `data/raw/` directory. It aggregates and processes both newly uploaded files and any files already present in the folder, ensuring they are all chunked and indexed together in ChromaDB.
