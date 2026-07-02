import time
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, UploadFile, File

from app.api.schemas import QuestionRequest, QuestionResponse, SourceDocument, StatsResponse
from app.config.settings import (
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    OLLAMA_MODEL,
    RAW_DATA_DIR,
)
from app.exceptions.rag_exceptions import RAGException
from app.indexer import Indexer
from app.rag_pipeline import RAGPipeline
from app.evaluation.evaluator import Evaluator
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

try:
    pipeline = RAGPipeline()
    evaluator = Evaluator()
    indexer = Indexer()
except Exception as e:
    logger.critical("Failed to initialize RAG components for API: %s", e)
    pipeline = None
    evaluator = None
    indexer = None


@router.get("/", include_in_schema=False)
def root() -> dict[str, str]:
    """Redirect root path to interactive Swagger documentation."""
    raise HTTPException(status_code=307, headers={"Location": "/docs"})


@router.get("/health")
def health() -> dict[str, str]:
    """Retrieve system health and status.

    Returns:
        A dictionary indicating system health status.
    """
    if pipeline is None or evaluator is None:
        raise HTTPException(
            status_code=503,
            detail="RAG pipeline services are currently unavailable."
        )
    return {"status": "healthy"}


@router.get("/stats", response_model=StatsResponse)
def get_stats() -> StatsResponse:
    """Retrieve active database statistics and configured model specifications.

    Returns:
        A StatsResponse containing collection size and active models.
    """
    if indexer is None:
        raise HTTPException(
            status_code=503,
            detail="Indexer and database services are currently unavailable."
        )
    try:
        total_chunks = indexer.vector_store.count()
        return StatsResponse(
            total_chunks=total_chunks,
            collection_name=COLLECTION_NAME,
            embedding_model=EMBEDDING_MODEL,
            llm_model=OLLAMA_MODEL,
        )
    except Exception as e:
        logger.error("Failed to query database stats: %s", e)
        raise HTTPException(status_code=500, detail=f"Failed to fetch stats: {e}")


@router.post("/upload")
def upload_files(files: list[UploadFile] = File(...)) -> dict[str, Any]:
    """Upload PDF files to the local storage path for indexing.

    Args:
        files: List of files uploaded via multipart form.

    Returns:
        A status dictionary indicating successfully uploaded files.
    """
    # Target index folder
    target_dir = Path(RAW_DATA_DIR)
    target_dir.mkdir(parents=True, exist_ok=True)

    uploaded_filenames = []
    for file in files:
        if not file.filename.endswith(".pdf"):
            logger.warning("Attempted upload of non-PDF file: %s", file.filename)
            continue
        
        file_path = target_dir / file.filename
        try:
            logger.info("Saving uploaded file stream to: %s", file_path)
            with open(file_path, "wb") as f:
                content = file.file.read()
                f.write(content)
            uploaded_filenames.append(file.filename)
        except Exception as e:
            logger.error("Failed to write uploaded file %s: %s", file.filename, e)
            raise HTTPException(status_code=500, detail=f"Failed to save file {file.filename}: {e}")
        finally:
            file.file.close()

    return {
        "status": "success",
        "message": f"Successfully uploaded {len(uploaded_filenames)} file(s).",
        "files": uploaded_filenames
    }


@router.post("/index")
def trigger_index() -> dict[str, str]:
    """Trigger background batch indexing of all documents inside the raw storage path.

    Returns:
        A status indicator of database index generation.
    """
    if indexer is None:
        raise HTTPException(
            status_code=503,
            detail="Indexer and database services are currently unavailable."
        )
    
    target_dir = str(Path(RAW_DATA_DIR))
    logger.info("Starting background indexing run on directory: %s", target_dir)
    try:
        indexer.index_directory(target_dir)
        return {"status": "success", "message": "Directory indexing completed."}
    except Exception as e:
        logger.error("Batch indexing operation failed: %s", e)
        raise HTTPException(status_code=500, detail=f"Indexing failed: {e}")


@router.post("/reset")
def reset_database() -> dict[str, str]:
    """Wipe the existing document collections and reset database files.

    Returns:
        A status indicator of collection reset.
    """
    if indexer is None:
        raise HTTPException(
            status_code=503,
            detail="Indexer and database services are currently unavailable."
        )
    try:
        logger.info("Wiping database collection.")
        indexer.vector_store.reset()
        return {"status": "success", "message": "Database collection has been reset."}
    except Exception as e:
        logger.error("Database reset operation failed: %s", e)
        raise HTTPException(status_code=500, detail=f"Reset operation failed: {e}")


@router.post("/ask", response_model=QuestionResponse)
def ask(request: QuestionRequest) -> QuestionResponse:
    """Submit a question to the RAG pipeline to retrieve relevant context and generate an answer.

    Args:
        request: The incoming request payload containing the question.

    Returns:
        The generated answer along with retrieval count, latency, and context sources.

    Raises:
        HTTPException: If the RAG pipeline execution fails.
    """
    if pipeline is None or evaluator is None:
        raise HTTPException(
            status_code=503,
            detail="RAG pipeline services are currently unavailable."
        )

    logger.info("Received API request: '%s'", request.question)
    start_time = time.perf_counter()

    try:
        result = pipeline.ask(request.question)
        latency = time.perf_counter() - start_time

        metrics = evaluator.evaluate(
            question=result["question"],
            documents=result["documents"],
            answer=result["answer"],
            latency=latency,
        )

        # Convert retrieved Documents into Pydantic SourceDocument schemas
        source_docs = []
        for doc in result.get("documents", []):
            source_docs.append(
                SourceDocument(
                    source=doc.metadata.get("source", "unknown"),
                    page=int(doc.metadata.get("page", 0)) + 1,  # human-readable 1-indexed
                    content=doc.page_content[:400] + "..." if len(doc.page_content) > 400 else doc.page_content,
                )
            )

        logger.info("Successfully processed API query in %.3f seconds", latency)
        return QuestionResponse(
            answer=result["answer"],
            retrieval_count=metrics["retrieval_count"],
            latency=metrics["latency"],
            sources=source_docs,
        )
    except RAGException as e:
        logger.error("RAG execution failed for API request: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error("Unexpected failure in API request handler: %s", e)
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
