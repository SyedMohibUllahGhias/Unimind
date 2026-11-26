"""Course Retrieval worker: approved-course filtering + FAISS evidence retrieval."""
from core.services.ai import retrieve_drive

def retrieve_course_evidence(*, user, query_embedding, subject=None, limit=5):
    # retrieve_drive filters by the authenticated user's semester and selected subject.
    # DriveFile rows are created only by approved publishing or configured Drive sync.
    return retrieve_drive(user, query_embedding, subject=subject, limit=limit)
