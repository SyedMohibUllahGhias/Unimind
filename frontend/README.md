# UniMind — React frontend

React 18 + Vite + Tailwind. Students ask questions answered from approved course material; teachers upload material, review the AI's findings and approve or reject it.

## Run

```bash
npm install
cp .env.example .env     # set VITE_API_URL, default http://localhost:8000/api
npm run dev              # http://localhost:5173
npm run build            # production bundle in dist/
```

## Structure

```
src/
  api.js                  axios instance, single-flight token refresh, session-expired event
  services/               one file per API area (auth, chat, course, drive, submissions)
  context/                Theme, Toast, Auth, Course (semester + subject), Chat, Drive, Submissions
  hooks/                  useMediaQuery, useAutoResize, useHashView, useSemesters
  lib/                    cx, storage (safe localStorage), errors, files (validation), format
  components/
    ui/                   Button, IconButton, Field, Badge, Segmented, ConfirmDialog, Skeleton,
                          ToastViewport, TypingDots, Logo, EmptyPanel, ErrorBoundary, Spinner
    layout/               AppShell, Sidebar, SessionList, TopBar, ScopePicker, ThemeToggle
    auth/                 AuthPage, AuthHero, AuthForm, RoleSwitch, PasswordInput
    chat/                 ChatView, MessageList, UserMessage, AssistantMessage, Provenance,
                          SourceChip, Markdown, Composer, AttachmentPreview, CopyButton, EmptyState
    drive/                DriveStatusCard
    teacher/              TeacherView, UploadCard, Dropzone, OutlineCard, SubmissionList,
                          SubmissionCard, ValidationReport, ConfidenceMeter, StatusBadge
```

## Theming

Light, dark and "match system" (default). The choice is saved in `localStorage` (`unimind.theme`) and applied by a small script in `index.html` before first paint, so there is no flash.

All colours are CSS variables in `src/index.css` (`:root` and `.dark`), exposed to Tailwind as `bg-canvas`, `bg-surface`, `text-ink`, `text-muted`, `bg-brand`, `bg-mark`, `text-warn` and so on. Change the palette in one place; components never hard-code colours.

## Backend contract this UI expects

| Call | Used for |
|---|---|
| `POST /auth/login/`, `/auth/register/`, `/auth/refresh/`, `GET/PATCH /auth/me/` | Sign in, session, semester |
| `GET /semesters/`, `GET /subjects/` | Scope pickers. Subjects may include `has_outline` |
| `POST /subjects/<id>/outline/` | Save outline (`file` or `topics`) |
| `GET /chats/`, `GET /chats/<id>/messages/`, `POST /chat/ask/` | Chat. The ask response includes `retrieval` (`drive`, `history`, `model`, `limitation`, `attachment`) |
| `POST /files/upload/`, `GET /submissions/`, `POST /submissions/<id>/review/` | Teacher review flow |
| `GET /integrations/google/status/`, `/connect/`, `POST /sync/` | Drive |

Answers whose `retrieval` is `model` or `limitation` are labelled in the UI as not coming from course material.
