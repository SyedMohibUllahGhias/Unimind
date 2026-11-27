# UniMind -- Development Prompts

These prompts are used to build UniMind.
The goal is to create a complete Agentic AI-powered University Learning
Management System for teachers and students.

## Project brief and fixed architecture

UniMind allows teachers to upload course materials, check the detected
subject, semester and topics against the selected course and its
official outline, review the AI validation report and explicitly
approve or reject the material. Only teacher-approved materials and
published to Google Drive.Students and teachers can select a subject and semester
ask questions and receive answers from approved course materails and outlines.

------------------------------------------------------------------------

## Prompt 1

See this uploaded potfolio carefully first make the project brief into a practical architecture and
implementation plan. Define the main user roles (teacher and student),core features,
backend modules, frontend screens, database entities, agent responsibilities and the
two main workflows: document upload/approval and course-grounded question answering.
Then create the separate backend and frontend directories, root documentation and .gitignore
files for both. Set up a Django project and a React/Vite application with Tailwind CSS. Add 
dependency files and .env.example files with placeholders. Make sure both applications start
successfully finish with exact setup and run commands for Windows.

## Prompt 2 

Now implement the backend foundation in Django and Django REST
Framework. Configure PostgreSQL through environment variables and create
clean Django modules for accounts, academics, submissions, chat and
agents must be appropriate. Design models for users and roles,
semesters, subjects, course outlines, file submissions, validation
results, publishing status, chat sessions, messages, document
chunks and agent execution. Add migrations, serializers, API
routes, permissions and Django Admin registration. Implement secure
teacher and student authentication with JWT, role-based access control
and clear API error responses. Teachers must be able to manage their own
course materials, while students must only access permitted course
content. Add model and API tests. Keep business logic out of large view
functions and explain the database relationships.

## Prompt 3

Create the UniMind frontend using React, Vite, Tailwind CSS and
JavaScript. Build a clean, responsive interface with authentication,
roles, teacher dashboard, student dashboard, subject and semester selector,
document upload area, validation report, approval and rejection controls, 
chat interface, chat history, profile and Google Drive connection status.
Organize the frontend into reusable components, contexts, hooks and API service
modules. Configure a central Axios client, JWT handling, protected routes, 
loading states, empty states, notifications and error handling. Connect
the authentication and course screens to the Django APIs created in
earlier stages. Do not add unnecessary UI libraries.

## Prompt 4

Create a backend LLM integration layer for views or agents. Implement
a common interface and provider configuration for Anthropic Claude as the primary
Supervisor and Google Gemini as the secondary document classification and validation
model. Configure API keys, model names, retry limits and token settings through
environment variables. Add structured JSON handling and exception handling.
Implement safe fallback behavior only where it is explicitly configured. Add mocked
unit tests so ordinary test runs do not consume API credits.

## Prompt 5

Implement the agent architecture. Verify the correct package first 
then create a Supervisor Agent and two specialized workers:
Upload Validation Agent and Course Retrieval Agent. The Supervisor
powered by Claude should interpret the request, identify
whether it is an upload or validation task, a course question, a mixed
request or an unsupported request and route it to the appropriate
worker. The Upload Validation Agent should use Gemini for
document classification and structured extraction. The Course Retrieval
Agent should retrieve approved course and prepare it for
grounded answer generation. Define clear agent tools, state or context,
bounded execution limits and error behavior.
Validate every structured with JSON Schema. Keep the Supervisor
responsible for coordination not for duplicating worker tasks. Add
tests for routing decisions, invalid output and failures.

## Prompt 6

Build the complete teacher document upload workflow. Create secure
upload APIs and frontend interactions for supported formats such as PDF
and DOCX only add other formats when extraction and validation are supported.
Validate file size, extension and file contents. Extract text, calculate a SHA256
hash for duplicate detection and associate the submission with the teacher selected subject and
semester. Use the Upload Validation Agent and Gemini to identify the
document actual subject, semester, topics and relevant course
information then compare the findings with the selected course and its
teacher provided official outline. Return a structured validation report, matched topics,
mismatch reasons, confidence where supported and an explicit approval requirement. Reject
malformed model output or retry it safely. Store the submission as
pending review. Do not upload it to Google Drive or make it available to
student retrieval at this stage. Add tests for valid, duplicate, empty,
corrupt, unsupported and mismatched files.

## Prompt 7

Implement the human approval and publishing workflow. Build teacher only
APIs and UI actions to review a validation report and explicitly approve
or reject a submission. Only after an explicit approval should the publishing
service upload the original document to Google Drive, organized by semester and subject.
Store Drive file identifiers and publishing status in PostgreSQL. Extract and chunk
the approved document text, generate local embeddings through Ollama local embddingf model
and make a FAISS vector DB. Make publishing and indexing safe, avoid duplicate
Drive uploads and duplicate indexing and provide a recoverable failure
status. Protect Google OAuth credentials and tokens. Add tests proving
that pending or rejected files can never enter the approved retrieval
index.

## Prompt 8

Implement the complete student and teacher question answering workflow. A
user should select a subject and semester and submit a question through
the React chat interface. The Django API should pass the request to the
Supervisor which routes course questions to the Course Retrieval Agent.
Generate the query embedding using local Ollama search FAISS and apply
strict subject, semester and approval filters.
Return relevant passages with document identifiers and source metadata.
Pass only the retrieved evidence and necessary conversation context to
Claude for a grounded answer. The model must clearly say when the
approved materials do not contain enough information; it must not invent
course facts or cite sources that were not retrieved. Save chat
sessions, messages and source references in PostgreSQL. Keep ephemeral
chat attachments separate from teacher course submissions and never
publish them to Drive automatically. Add tests for retrieval relevance,
filter isolation, empty evidence, source attribution and unsupported
questions.

## Prompt 9

Now integrate the React application with all Django APIs. Complete the
teacher authentication, select a course, upload a file, see
processing status, review the validation report, approve or reject it
and see Drive status. Complete the student authentication, select a subject
and semester, ask a question, view the answer, inspect its sources and
revisit chat history. Ensure every frontend service uses the central API client
and the actual backend response contract. Handle expired JWTs, permission errors,
duplicate uploads, validation failures, provider outages, Drive failures, indexing
failures and slow responses with understandable messages. Add
confirmation dialogs for destructive or approval actions. Do not display
a successful state before the backend confirms it.

## Prompt 10 

Perform a systematic quality pass across the new repository. Run Python
checks, Django system checks, migrations, backend integration
tests, frontend build checks and the available end to end tests.
Test the complete upload to approval to publishing to indexing flow and
the question to retrieval to grounded answer flow. Use LLM and
Google Drive clients for repeatable automated tests and run separate
optional tests for real credentials. Check authentication, role
permissions, file validation, duplicate detection, JSON Schema
enforcement, provider timeouts, retry behavior, FAISS persistence,
database query performance and frontend error states. Fix real defects
rather than suppressing warnings or weakening tests. Measure slow stages
before optimizing. Improve performance with sensible timeouts, bounded
concurrency, embedding reuse, efficient database access. Add security checks for
secrets, upload handling, permissions, CORS, production settings and
logs.

## Prompt 11

Prepare UniMind for a complete demonstration and test deployment. Verify
the full system from a clean setup PostgreSQL starts, Django migrations
apply, the React production build succeeds, provider settings load,
Ollama and Google Drive OAuth can be configured. Demonstrate the teacher
flow from upload through Gemini validation, teacher approval, Google Drive storage,
local embedding generation and FAISS indexing. Demonstrate the student flow
from course selection through Supervisor routing, filtered FAISS
retrieval, Claude grounded answer generation and source display. Run the
full test suite and report actual results. Create clear root and
per application README files, architecture and agent flow diagrams, API
documentation, .env.example files, setup instructions, evaluation
datasets and a deployment checklist. Include exact Windows development
commands and production requirements. Identify unfinished features and
known limitations honestly.

------------------------------------------------------------------------
