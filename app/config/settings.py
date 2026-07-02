from pathlib import Path

# ==========================================================
# PROJECT PATHS
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
VECTOR_DB_DIR = PROJECT_ROOT / "vector_db"
LOG_DIR = PROJECT_ROOT / "logs"

# ==========================================================
# INGESTION
# ==========================================================

SUPPORTED_FILE_TYPES = {
    ".pdf",
    ".txt",
    ".csv",
    ".jsonl",
}

DEFAULT_ENCODING = "utf-8"

# ==========================================================
# CHUNKING
# ==========================================================

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# ==========================================================
# EMBEDDINGS
# ==========================================================

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

EMBEDDING_DEVICE = "cpu"
NORMALIZE_EMBEDDINGS = True

# ==========================================================
# VECTOR DATABASE
# ==========================================================

VECTOR_DB_PATH = str(VECTOR_DB_DIR)

COLLECTION_NAME = "documents"

# ==========================================================
# RETRIEVAL
# ==========================================================

TOP_K = 5

# Future Hybrid Search
BM25_WEIGHT = 0.3
VECTOR_WEIGHT = 0.7

# ==========================================================
# LLM
# ==========================================================

OLLAMA_MODEL = "llama3.2"

OLLAMA_HOST = "http://localhost:11434"

TEMPERATURE = 0.0

MAX_TOKENS = 2048

# ==========================================================
# EVALUATION
# ==========================================================

SHOW_SOURCES = True

SHOW_RETRIEVAL_SCORES = True

# ==========================================================
# LOGGING
# ==========================================================

LOG_LEVEL = "INFO"

LOG_FILE = LOG_DIR / "rag.log"

# ==========================================================
# APPLICATION
# ==========================================================

APP_NAME = "RAG QA System"

APP_VERSION = "1.0.0"

DEBUG = False