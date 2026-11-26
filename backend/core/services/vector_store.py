import hashlib
import logging
import os
import tempfile
from pathlib import Path

import faiss
import numpy as np
from django.conf import settings

logger = logging.getLogger(__name__)


def _vectors(query_embedding, records):
    query = np.asarray(query_embedding, dtype=np.float32)
    if query.ndim != 1 or query.size == 0:
        raise ValueError('The query embedding must be a non-empty vector.')
    if not np.isfinite(query).all():
        raise ValueError('The query embedding contains non-finite values.')

    vectors = []
    ids = []
    for record in records:
        vector = np.asarray(record.embedding, dtype=np.float32)
        if vector.shape != query.shape:
            raise ValueError(
                f'Embedding for record {record.pk} has dimension {vector.size}; '
                f'expected {query.size}.'
            )
        if not np.isfinite(vector).all():
            raise ValueError(f'Embedding for record {record.pk} contains non-finite values.')
        vectors.append(vector)
        ids.append(record.pk)
    if not vectors:
        return query, np.empty((0, query.size), dtype=np.float32), np.empty(0, dtype=np.int64)
    return (
        query,
        np.ascontiguousarray(vectors, dtype=np.float32),
        np.asarray(ids, dtype=np.int64),
    )


def _index_path(scope, vectors, ids):
    scope_hash = hashlib.sha256(scope.encode('utf-8')).hexdigest()[:16]
    fingerprint = hashlib.sha256(ids.tobytes() + vectors.tobytes()).hexdigest()
    directory = Path(settings.FAISS_INDEX_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    return directory / f'{scope_hash}-{fingerprint}.faiss', scope_hash


def _load_or_build_index(path, scope_hash, vectors, ids):
    if path.exists():
        try:
            index = faiss.read_index(str(path))
            if index.d == vectors.shape[1] and index.ntotal == len(ids):
                return index
            logger.warning('Rebuilding stale FAISS index at %s.', path)
        except (RuntimeError, OSError):
            logger.warning('Rebuilding unreadable FAISS index at %s.', path, exc_info=True)

    normalized = vectors.copy()
    faiss.normalize_L2(normalized)
    index = faiss.IndexIDMap2(faiss.IndexFlatIP(vectors.shape[1]))
    index.add_with_ids(normalized, ids)

    fd, temporary_path = tempfile.mkstemp(prefix=f'{scope_hash}-', suffix='.tmp', dir=path.parent)
    os.close(fd)
    try:
        faiss.write_index(index, temporary_path)
        os.replace(temporary_path, path)
    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)

    for stale_path in path.parent.glob(f'{scope_hash}-*.faiss'):
        if stale_path != path:
            stale_path.unlink(missing_ok=True)
    return index


def search(query_embedding, records, *, scope, limit):
    if limit <= 0:
        return []
    records = [record for record in records if record.embedding is not None]
    query, vectors, ids = _vectors(query_embedding, records)
    if not len(ids):
        return []

    path, scope_hash = _index_path(scope, vectors, ids)
    index = _load_or_build_index(path, scope_hash, vectors, ids)
    normalized_query = np.ascontiguousarray(query.reshape(1, -1))
    faiss.normalize_L2(normalized_query)
    scores, result_ids = index.search(normalized_query, min(limit, index.ntotal))
    records_by_id = {record.pk: record for record in records}
    return [
        (records_by_id[int(record_id)], float(score))
        for record_id, score in zip(result_ids[0], scores[0])
        if record_id >= 0
    ]


_MEM={}

def cached_search(query_embedding, records_loader, *, scope, version, limit):
    """Load records and a persistent FAISS index only on cache miss."""
    key=(scope,version)
    hit=_MEM.get(key)
    if hit is None:
        records=[r for r in records_loader() if r.embedding is not None]
        dim=len(query_embedding)
        records=[r for r in records if len(r.embedding)==dim]  # skip stale-dimension rows
        if not records:
            hit=(None,{})
        else:
            _, vectors, ids = _vectors(query_embedding, records)
            path, scope_hash = _index_path(scope, vectors, ids)
            index = _load_or_build_index(path, scope_hash, vectors, ids)
            hit=(index,{r.pk:r for r in records})
        for k in [k for k in _MEM if k[0]==scope]: _MEM.pop(k,None)
        if len(_MEM)>64: _MEM.clear()
        _MEM[key]=hit
    index,rows=hit
    if index is None or index.d!=len(query_embedding): return []
    q=np.ascontiguousarray(np.asarray(query_embedding,dtype=np.float32).reshape(1,-1))
    faiss.normalize_L2(q)
    scores,ids=index.search(q,min(limit,index.ntotal))
    return [(rows[int(i)],float(sc)) for i,sc in zip(ids[0],scores[0]) if i>=0]
