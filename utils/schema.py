from typing import List, Optional, Any

from lancedb.pydantic import LanceModel, Vector


class ChunkMetadata(LanceModel):
    filename: Optional[str] = None
    page_numbers: Optional[List[int]] = None
    title: Optional[str] = None


class Chunks(LanceModel):
    text: str

    vector: Vector(384)

    metadata: ChunkMetadata