# University AI LMS — Django Backend

Django REST backend for a university learning assistant using a configurable two-provider agent architecture, Google Drive, PostgreSQL and FAISS.

## Requirements
- Python 3.12+
- PostgreSQL 16 (the included Docker Compose provides it)
- FAISS CPU (installed from `requirements.txt`)
- Ollama with `embeddinggemma:latest` (`ollama pull embeddinggemma:latest`)
- Gemini API key (when either agent role uses Gemini)
- Anthropic API key (when either agent uses Claude)
- Google Cloud OAuth client with Google Drive API enabled

## Setup
1. Create and activate a virtual environment.
2. `uv sync` (or install the dependencies from `pyproject.toml`).
3. `cp .env.example .env` (on Windows: copy `.env.example` `.env`) and fill in secrets.
4. Start PostgreSQL: `docker compose up -d`.
5. `python manage.py migrate` (checked-in initial migration creates core tables; `core` seeds Semester 1–8 after migration).
6. `python manage.py createsuperuser`
7. `python manage.py runserver`

Semester 1 through Semester 8 are seeded after database tables are created. You can manage semester records in Django Admin.

API base URL: `http://localhost:8000/api/`. Admin: `/admin/`.

## Google Drive setup
Create a Google OAuth Web Client, enable Google Drive API, and set the redirect URI to the value in `.env`. Put semester folders directly inside the shared university Drive root folder; put subject folders inside semester folders. Set `GOOGLE_DRIVE_ROOT_FOLDER_ID` to the root folder ID. A teacher account connects the Drive from the frontend. The integration requests Google Drive access. Only teachers can submit course files. A pending submission is validated first; it is published and indexed only after an explicit teacher approval. Students can attach images/documents inside chat; those are read in memory for that answer only and are never saved or sent to Drive. Configure the OAuth consent screen carefully; Drive write scopes may require Google verification for public production use.

## LLM providers and agents
Set `SUPERVISOR_LLM_PROVIDER` / `SUPERVISOR_LLM_MODEL` and `VALIDATION_LLM_PROVIDER` / `VALIDATION_LLM_MODEL` independently in `.env`. Supported providers are `gemini` and `anthropic`.

Example proposal configuration (Claude Supervisor, Gemini validator):
```env
SUPERVISOR_LLM_PROVIDER=anthropic
SUPERVISOR_LLM_MODEL=claude-haiku-5-5
VALIDATION_LLM_PROVIDER=gemini
VALIDATION_LLM_MODEL=gemini-3.8-flash
ANTHROPIC_API_KEY=...
GEMINI_API_KEY=...
```

The model identifiers above are examples; use model IDs enabled for your API accounts. Provider SDK calls live in `core/llm/`; Supervisor/worker orchestration lives in `core/agents/`; JSON contracts live in `core/schemas/`; prompt documentation lives in `core/prompts/prompts.md`. Agent execution metadata (provider, model, duration, status, safe input summaries, tool calls, source IDs, schema result, retries and error type) is written to `AgentTrace` and emitted through the `unimind.agents` logger. Document text is never persisted in traces. Document and chat embeddings are generated locally through Ollama using `embeddinggemma:latest`, so embedding requests do not require Gemini API permissions.

## Course outlines
Teachers can set an outline for the selected subject with `POST /api/subjects/<subject_id>/outline/`, sending either a PDF/DOCX `file` or manual `topics` text. The API does not depend on the filename containing the word "outline". The teacher panel shows whether an outline exists.

## Teacher approval gate
`POST /api/files/upload/` extracts and validates the uploaded material and creates a `pending` submission. It does not publish or index the document. Teachers review `GET /api/submissions/` and explicitly call `POST /api/submissions/<id>/review/` with `{"decision":"approve"}` or `{"decision":"reject"}`. Only approval publishes the original file to Drive and indexes its extracted text for retrieval.

## Important implementation notes
- Chat history is scoped to the authenticated user's own messages and searched first using locally generated embeddings with cosine similarity in FAISS. Document chunks and embeddings are stored in PostgreSQL; persistent FAISS index files are stored under `faiss_indexes/` (configurable with `FAISS_INDEX_DIR`) and rebuilt as data changes. Cached answers are subject/semester scoped and invalidated when an in-scope DriveFile or DocumentChunk changes.
- Drive sync currently indexes PDF, DOCX, TXT, CSV, PNG, JPG and WEBP files in the semester/subject folder layout. Images are processed through Gemini vision to extract readable text and describe educational diagrams. Google-native Docs/Slides still need an export adapter before they can be indexed.
- Drive synchronization reads academic resources. Publishing is a separate teacher-only action: a teacher must approve a submission using the Approve & publish action. Drive OAuth tokens use a Fernet-backed encrypted text field. Set `DRIVE_TOKEN_ENCRYPTION_KEY` to a stable key generated with `cryptography.fernet.Fernet.generate_key()` and store it in a secret manager; do not rotate it without re-encrypting existing rows. When omitted, a key derived from `DJANGO_SECRET_KEY` is used for local development only.
- Set `DEBUG=False`, use HTTPS, secure secrets, configure trusted hosts, backups, rate limits, audit logs and proper institutional account provisioning before deployment.
- Teacher self-registration is disabled by default; set `ALLOW_TEACHER_SELF_REGISTRATION=True` only for controlled development. Provision production teachers through an administrator. Create the initial superuser with `python manage.py createsuperuser`, then set its role/semester in Django Admin if needed.

## Response-speed design (chat routing)
`POST /api/chat/ask/` (JSON or multipart with optional `attachment`, `subject_id`):
1. Supervisor interprets intent and selects the appropriate workflow using the configured primary model.
2. Follow-up/history matching can reuse recent conversation content.
3. Course question -> history matching -> local FAISS retrieval filtered by semester/subject -> grounded answer from the configured primary model.
4. Ephemeral chat attachment -> answered from the attachment and never saved to Drive. Teacher course submissions use the separate validation and approval workflow.
Drive itself is never called while chatting; locally stored chunks are searched through a persistent FAISS index and an in-memory cache.
Ensure Ollama is running and `embeddinggemma:latest` is pulled locally (`ollama pull embeddinggemma:latest`). After switching from Gemini embeddings, run `python manage.py reembed_vectors` once so existing document chunks and chat history use the local model; embeddings from different models are incompatible even when their dimensions match. Restart the backend after re-embedding to clear in-memory caches. FAISS index files are rebuilt automatically when vectors change.

## Tests, evaluation and smoke test

Run the mocked application tests with `python manage.py test core.tests`. They are designed not to call live LLM or Drive providers. The sample evaluation datasets are under `evaluation/`; replace them with real course examples before interpreting results, then run:

```bash
python manage.py run_evaluation
```

CSV and JSON reports are written under `evaluation/reports/`. Run `python ../scripts/smoke_test.py` against a running API (or set `API_BASE_URL`) to check health, student registration/login and an authenticated endpoint.

Build the backend image from this directory with `docker build -t unimind-backend .`. The Compose file starts PostgreSQL 16; the API container can be run separately with the configured environment.

## Teacher self-registration key

Set `teacher_key` in the backend `.env` file to a private value and restart Django.
A person registering with the **Teacher** role must enter that exact key in the
frontend registration form. Teacher registration is rejected when the key is
missing, incorrect, or not configured. Keep this value private and do not expose
it in frontend environment variables. Student registration continues to use the
semester field and does not require the teacher key.


