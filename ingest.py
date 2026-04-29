import json
import shutil
import lancedb
import os

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from utils.schema import Chunks

load_dotenv(dotenv_path=os.path.join(os.getcwd(), ".env"))

# --------------------------------------------------------------
# CONFIGURATION SECTION
# --------------------------------------------------------------

CHUNKS_FILE = "data/chunks.json"
DB_PATH = "data/lancedb"
TABLE_NAME = "docling"

"""
We are using a local embedding model instead of OpenAI.

Model: all-MiniLM-L6-v2
- Produces 384-dimensional embeddings
- Lightweight and fast
- Works offline (no API key needed)

Think of it as:
    Text → 384-number vector (meaning representation)
"""
model = SentenceTransformer("all-MiniLM-L6-v2")

BATCH_SIZE = 32  # controls how many texts we process at once

# --------------------------------------------------------------
# RESET DATABASE
# --------------------------------------------------------------

"""
We delete the existing LanceDB folder to ensure:
- No old schema conflicts
- Clean restart every time script runs

This is useful during development but optional in production.
"""
shutil.rmtree(DB_PATH, ignore_errors=True)

# --------------------------------------------------------------
# LOAD CHUNKS
# --------------------------------------------------------------

"""
We load pre-processed chunks from chunking.py.

Each chunk looks like:

{
    "text": "Machine learning is ...",
    "metadata": {
        "filename": "doc1.md",
        "page_numbers": [1, 2],
        "title": "Introduction"
    }
}

So:
- text → used for embeddings
- metadata → stored for filtering/search context
"""
with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
    chunks = json.load(f)

# Remove empty chunks (important for embedding quality)
chunks = [c for c in chunks if c["text"].strip()]

print(f"Loaded {len(chunks)} chunks")

# --------------------------------------------------------------
# EMBEDDING FUNCTION
# --------------------------------------------------------------

def embed_texts(texts, batch_size=BATCH_SIZE):
    """
    Converts a list of text strings into vector embeddings.

    Example input:
        [
            "Hello world",
            "AI is powerful",
            "Vector DBs are useful"
        ]

    Example output:
        [
            [0.12, -0.33, ...],   # embedding of "Hello world"
            [0.44, 0.91, ...],    # embedding of "AI is powerful"
            [0.77, -0.11, ...]     # embedding of "Vector DBs are useful"
        ]

    Why batching?
    ----------------
    We do NOT send all texts at once because:
    - It can crash memory
    - Slows down processing
    - Batch processing is more stable

    So we process:
        32 texts → encode → store
        next 32 → encode → store
    """

    all_vectors = []

    for i in range(0, len(texts), batch_size):

        # Take a slice of texts
        batch = texts[i:i + batch_size]

        # Convert text → vector using SentenceTransformer
        vectors = model.encode(batch).tolist()

        # Add to final result
        all_vectors.extend(vectors)

        print(f"Embedded batch {i // batch_size + 1}")

    return all_vectors


# --------------------------------------------------------------
# EXTRACT TEXTS (INPUT PREPARATION)
# --------------------------------------------------------------

"""
We extract ONLY text from chunks because:

Embedding models do NOT understand metadata.
They only work with raw text.

So we convert:

chunks → texts

Example:
[
    {"text": "Hello world", ...},
    {"text": "AI is powerful", ...}
]

becomes:

[
    "Hello world",
    "AI is powerful"
]
"""
texts = [c["text"] for c in chunks]

# Generate embeddings for all texts
vectors = embed_texts(texts)

# --------------------------------------------------------------
# BUILD FINAL STRUCTURE
# --------------------------------------------------------------

"""
Now we combine everything:

For each chunk:
    text + vector + metadata

This is the format LanceDB expects.

Think of it like:

 Document → Embedding →  Database Row
"""
processed = []

for chunk, vector in zip(chunks, vectors):

    # Safe extraction of metadata
    meta = chunk.get("metadata") or {}

    processed.append(
        {
            "text": chunk["text"],
            "vector": vector,

            # Metadata is stored separately for filtering/search
            "metadata": {
                "filename": meta.get("filename"),
                "page_numbers": meta.get("page_numbers"),
                "title": meta.get("title"),
            },
        }
    )

# --------------------------------------------------------------
# STORE INTO LANCEDB
# --------------------------------------------------------------

"""
LanceDB is a vector database used for:
- similarity search
- RAG pipelines
- AI retrieval systems

We store:
    text      → original content
    vector    → embedding for search
    metadata  → filtering info
"""
db = lancedb.connect(DB_PATH)

table = db.create_table(
    TABLE_NAME,
    schema=Chunks,
    mode="overwrite",
)

table.add(processed)

print("✅ Ingestion complete")

# --------------------------------------------------------------
# VERIFY DATA
# --------------------------------------------------------------

"""
Sanity checks:
- How many rows inserted?
- Preview data

This ensures ingestion worked correctly.
"""
print("Rows:", table.count_rows())
print(table.to_pandas().head())