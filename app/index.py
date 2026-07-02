from app.config.settings import RAW_DATA_DIR
from app.indexer import Indexer


def main() -> None:
    """Run the batch document indexing pipeline.

    Initializes the database indexer, clears any existing HNSW collection,
    and indexes all PDF files in the target data directory.
    """
    print("=" * 60)
    print("Building Vector Database...")
    print("=" * 60)

    indexer = Indexer()

    # Reset collection to clear stale/corrupted HNSW indices
    indexer.vector_store.reset()

    indexer.index_directory(str(RAW_DATA_DIR))

    print("\nVector database created successfully.")


if __name__ == "__main__":
    main()