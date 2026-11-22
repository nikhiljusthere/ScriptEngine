"""Vector storage, via Qdrant in local (embedded) mode.

Same client API as the server, no process to manage. Each series gets its own
storage directory, so deleting a series is deleting a folder.

Qdrant's local mode holds an exclusive lock on its directory, so the store is
opened lazily and closed explicitly; otherwise indexing and serving in the same
session fight over it.
"""

from __future__ import annotations

import logging
import shutil
import threading
from pathlib import Path
from typing import Any, Iterable, Sequence

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchAny,
    MatchValue,
    PointStruct,
    VectorParams,
)

logger = logging.getLogger(__name__)

COLLECTION = "chunks"


# One reader per series directory, because opening a local Qdrant collection
# reads every vector off disk. Measured on a warm `qa` request against Dragon
# Ball: 3.15 of 3.87 seconds went to `QdrantClient.__init__` loading all 42,012
# vectors, and the retriever built a fresh `VectorStore` for every request.
#
# Keyed by resolved path so the eight series keep their own reader, and only for
# reading. `recreate()` deliberately drops the shared handle, since indexing
# removes the directory underneath it.
_READERS: dict[str, "VectorStore"] = {}
_READERS_LOCK = threading.RLock()


def shared_reader(path: Path | str) -> "VectorStore":
    key = str(Path(path).resolve())
    with _READERS_LOCK:
        found = _READERS.get(key)
        if found is None:
            found = VectorStore(path)
            _READERS[key] = found
        return found


def _forget_reader(path: Path | str) -> None:
    key = str(Path(path).resolve())
    with _READERS_LOCK:
        stale = _READERS.pop(key, None)
    if stale is not None:
        stale.close()


class VectorStore:
    """Embedded vector storage for one series."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)
        self._client: QdrantClient | None = None
        self._warned = False

    @property
    def client(self) -> QdrantClient:
        # Under the lock: the reader is shared across the API's request
        # threads, and two first requests arriving together each built a
        # client. The second was refused the directory by the first (local
        # Qdrant allows one) and answered without the vector leg.
        with _READERS_LOCK:
            if self._client is None:
                self._client = QdrantClient(path=str(self.path))
            return self._client

    def __enter__(self) -> "VectorStore":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None

    # ── writing ──────────────────────────────────────────────────────────────

    def recreate(self, dimensions: int) -> None:
        """Start genuinely empty. Indexing is a rebuild, not an append.

        The storage directory is removed rather than the collection dropped.
        Neither `recreate_collection` nor `delete_collection` cleared local-mode
        storage here: a rebuild reported the right count while it held the
        client open, and 3,216 vectors belonging to no current chunk reappeared
        the moment a new client opened the same folder.

        That is not a cosmetic leak. Point ids are SQLite rowids, and rowids
        restart at 1 when the tables are dropped, so a stale vector for id 8000
        resolves against whatever row holds id 8000 today, so a search returns
        confident, well-scored, entirely unrelated text.
        """
        self.close()
        # Any shared reader is holding a handle on the directory about to be
        # removed, and would otherwise go on answering from vectors that no
        # longer exist: the exact stale-rowid hazard described above.
        _forget_reader(self.path)
        if self.path.exists():
            shutil.rmtree(self.path, ignore_errors=True)
        self.path.mkdir(parents=True, exist_ok=True)

        self.client.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=dimensions, distance=Distance.COSINE),
        )

    def upsert(self, chunks: Sequence[dict[str, Any]], vectors: Sequence[Sequence[float]]) -> None:
        """Store vectors keyed by chunk id.

        The chunk id from SQLite is reused as the point id, so a vector hit maps
        straight back to a row without a second lookup table to keep in sync.
        """
        points = [
            PointStruct(
                id=int(chunk["chunk_id"]),
                vector=list(vector),
                payload={
                    "doc_title": chunk["doc_title"],
                    "breadcrumb": chunk["breadcrumb"],
                    "level": chunk["level"],
                    "page_type": chunk.get("page_type", ""),
                    "ordinal": chunk.get("ordinal", 0),
                },
            )
            for chunk, vector in zip(chunks, vectors)
        ]
        if points:
            # Waiting costs little next to the embedding itself, and makes the
            # count reported after a build the real one.
            self.client.upsert(collection_name=COLLECTION, points=points, wait=True)

    # ── reading ──────────────────────────────────────────────────────────────

    def search(
        self,
        vector: Sequence[float],
        limit: int = 30,
        levels: Iterable[int] | None = None,
        doc_titles: Iterable[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Nearest chunks, optionally restricted to a level or a set of pages.

        Filtering is by document rather than by "entities mentioned in the
        chunk". The previous design filtered on a per-chunk entity list built by
        substring matching, so a single mis-tagged chunk was invisible to a
        query naming its subject. Restricting to graph-selected documents keeps
        the precision benefit without letting a tagging error erase content.
        """
        # Only levels 0 and 2 are ever embedded, and both should be searchable.
        # Filtering to level 2, as this did, made every document card dead
        # weight: they were embedded, stored, and then never looked at, which is
        # precisely what a question like "what is a binding vow" needs, since a
        # card carries the page's title, type, infobox facts and lead together.
        conditions = []
        wanted = list(levels) if levels is not None else []
        if wanted:
            conditions.append(
                FieldCondition(key="level", match=MatchAny(any=wanted))
                if len(wanted) > 1
                else FieldCondition(key="level", match=MatchValue(value=wanted[0]))
            )
        titles = list(doc_titles or ())
        if titles:
            conditions.append(
                FieldCondition(key="doc_title", match=MatchAny(any=titles))
            )

        hits = self.client.query_points(
            collection_name=COLLECTION,
            query=list(vector),
            query_filter=Filter(must=conditions) if conditions else None,
            limit=limit,
            with_payload=True,
        ).points

        return [
            {
                "chunk_id": int(hit.id),
                "doc_title": (hit.payload or {}).get("doc_title", ""),
                "breadcrumb": (hit.payload or {}).get("breadcrumb", ""),
                "level": (hit.payload or {}).get("level", 2),
                "vector_score": float(hit.score),
            }
            for hit in hits
        ]

    def count(self) -> int:
        try:
            return int(self.client.count(collection_name=COLLECTION).count)
        except Exception:
            return 0

    def exists(self) -> bool:
        try:
            return self.client.collection_exists(COLLECTION)
        except Exception as error:
            # Local Qdrant gives its directory to one process. A second one (an
            # API started with several workers, a CLI run beside the API) lands
            # here and used to answer from the lexical and graph legs alone
            # with nothing said: the 2026-11-22 sweep ran against four workers
            # and three of them had no vectors. Still not fatal, but said.
            if not self._warned:
                self._warned = True
                logger.error(
                    "vector store %s could not be opened, answering without the "
                    "vector leg: %s", self.path, str(error)[:200])
            return False
