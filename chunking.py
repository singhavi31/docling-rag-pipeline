import os
import json

from docling.chunking import HybridChunker
from docling.document_converter import DocumentConverter
from dotenv import load_dotenv

from utils.tokenizer import TokenizerWrapper

load_dotenv()

# --------------------------------------------------------------
# CONFIGURATION
# --------------------------------------------------------------

"""
This script converts markdown files into structured "chunks"
that can later be converted into embeddings and stored in a
vector database (LanceDB).

Pipeline:
    Markdown → Docling Document → Chunks → JSON file
"""

markdown_dir = "markdown"
output_file = "data/chunks.json"

# Tokenizer used by Docling chunker
tokenizer = TokenizerWrapper()

# Maximum tokens per chunk
# (controls chunk size for downstream embedding models)
MAX_TOKENS = 512

# --------------------------------------------------------------
# LOAD MARKDOWN FILES
# --------------------------------------------------------------

"""
We scan the markdown directory and collect all .md files.

Example:
    markdown/
        file1.md
        file2.md

Result:
    ["markdown/file1.md", "markdown/file2.md"]
"""
markdown_files = [
    os.path.join(markdown_dir, f)
    for f in os.listdir(markdown_dir)
    if f.endswith(".md")
]

print(f"Found {len(markdown_files)} markdown files")

# --------------------------------------------------------------
# INITIALIZE DOCLING PIPELINE
# --------------------------------------------------------------

"""
DocumentConverter:
    Converts raw markdown → structured Docling document

HybridChunker:
    Splits document into meaningful chunks based on:
    - headings
    - paragraphs
    - token limits
"""
converter = DocumentConverter()

chunker = HybridChunker(
    tokenizer=tokenizer,
    max_tokens=MAX_TOKENS,
    merge_peers=True,
)

all_chunks = []

# --------------------------------------------------------------
# CHUNKING PROCESS
# --------------------------------------------------------------

"""
For each markdown file:
1. Convert markdown → Docling document
2. Split document → chunks
3. Extract:
    - text (main content)
    - metadata (filename, pages, title)
4. Store in structured format
"""
for md_file in markdown_files:

    # Convert markdown into structured document
    conv_result = converter.convert(md_file)
    dl_doc = conv_result.document

    # Generate chunks
    chunks = list(chunker.chunk(dl_doc))

    print(f"{md_file} → {len(chunks)} chunks")

    # Process each chunk
    for chunk in chunks:

        all_chunks.append(
            {
                "text": chunk.text,

                "metadata": {
                    "filename": os.path.basename(md_file),

                    # Extract page numbers safely
                    "page_numbers": list(
                        sorted(
                            {
                                prov.page_no
                                for item in chunk.meta.doc_items
                                for prov in item.prov
                                if prov.page_no is not None
                            }
                        )
                    ) or None,

                    # First heading of chunk (if exists)
                    "title": chunk.meta.headings[0]
                    if chunk.meta.headings
                    else None,
                },
            }
        )

# --------------------------------------------------------------
# SAVE OUTPUT
# --------------------------------------------------------------

"""
We store chunks as JSON so they can be reused later for:
- embedding generation
- vector DB ingestion
- RAG pipelines
"""
os.makedirs("data", exist_ok=True)

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_chunks, f, indent=2)

print(f"Saved {len(all_chunks)} chunks → {output_file}")