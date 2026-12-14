# AI Job Search Assistant — LangChain + Hugging Face

A full-stack starter project based on the features developed in the conversation. The previous Ollama generation path has been replaced by LangChain + Hugging Face hosted inference. Embeddings run locally with Sentence Transformers.

## Stack

- Frontend: React + Vite
- API: FastAPI
- LLM orchestration: LangChain
- Hosted chat model: Hugging Face Inference Endpoint (`Qwen/Qwen2.5-3B-Instruct` by default)
- Local embeddings: `sentence-transformers/all-MiniLM-L6-v2`
- Vector store: ChromaDB
- PDF parsing: PyPDF
- Authentication: JWT + Argon2
- Database: SQLite
- Optional MCP tools: FastMCP

## Requirements

- Windows 10/11 or Linux/macOS
- Python 3.10 or newer (3.11 recommended)
- Node.js 20 or newer
- Hugging Face account and a token with permission to call Inference Providers
- Internet connection for hosted LLM inference and first-time embedding model download

The LLM uses Hugging Face hosted inference; it is not downloaded locally. The embedding model is downloaded and runs locally on CPU. This is a practical choice for an 8 GB RAM machine. Availability of a hosted model depends on Hugging Face provider access and account limits. If the default repo is not served for your account, change `HF_LLM_REPO_ID` to a text-generation model available in your Hugging Face Inference Providers.

## 1. Backend setup (Windows PowerShell)

From the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`:
- Set `HF_TOKEN` to your Hugging Face access token.
- Set `JWT_SECRET_KEY` to a random secret of at least 32 characters.
- Change `ADMIN_PASSWORD` before first run.
- Keep `HF_EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2`.

Start the API:

```powershell
uvicorn backend.main:app --reload
```

Open http://127.0.0.1:8000/docs

The first start creates the SQLite tables and a bootstrap admin from `.env`. The admin is created only if no admin exists yet. If the database was already initialized with a different admin, changing `.env` will not reset that account.

## 2. Frontend setup

Open a second terminal in the project root:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open http://localhost:5173

## 3. Login

Register a normal user from the UI. Admin credentials are configured in `.env`:
- Username: value of `ADMIN_USERNAME`
- Password: value of `ADMIN_PASSWORD`

Login uses OAuth2 form encoding (`username` and `password`) because FastAPI's OAuth2PasswordRequestForm expects form data.

## 4. Features

- Register and login
- AI career chat
- Upload PDF resume
- Ask questions over uploaded documents (RAG)
- List and delete owned documents
- Job description analysis
- Resume/job skill gap analysis
- Interview question generation
- Admin user listing and activation/deactivation
- Optional MCP tools for job analysis, skill comparison, and interview questions

## 5. MCP server (optional)

Install MCP SDK:

```powershell
pip install "mcp[cli]"
```

Run from the project root:

```powershell
python -m mcp_server.server
```

This starts a local MCP stdio server. Do not expose it publicly without authentication and network controls. MCP tool execution in this starter is not an admin-management interface; user management remains protected by FastAPI admin routes.

## 6. Tests

```powershell
pytest -q
```

## API overview

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/chat`
- `POST /api/documents/upload`
- `GET /api/documents`
- `DELETE /api/documents/{document_id}`
- `POST /api/documents/ask`
- `POST /api/jobs/analyze`
- `POST /api/jobs/skill-gap`
- `POST /api/jobs/interview-questions`
- `GET /api/admin/users` (admin)
- `PATCH /api/admin/users/{user_id}/active` (admin)

## Important security and deployment notes

This is a runnable learning-project foundation, not a production-certified service.

- PDF header checking is only preliminary validation. Keep PyPDF updated and consider malware scanning, page-count limits, and parsing timeouts.
- RAG vector queries filter by `owner_id`, and API document operations verify ownership. For a production multi-tenant service, test metadata-filter behavior against your exact Chroma version and add tenant-isolation integration tests.
- Do not log tokens, passwords, or resume contents.
- Add rate limiting, HTTPS, secret rotation, backups, monitoring, and a proper migration system before deployment.
- The basic prompt-injection detector is heuristic and can have false positives/negatives. The primary defense is treating retrieved content as untrusted data.
- Hosted Hugging Face inference may incur usage costs or have rate limits.
- Model/provider APIs and LangChain packages evolve. Pin tested versions for deployment.

## Troubleshooting

**401/403 from Hugging Face:** Verify `HF_TOKEN`, token permissions, provider availability, and model access.

**Model not supported:** Change `HF_LLM_REPO_ID` to a model available through your account's Hugging Face Inference Providers.

**First embedding call is slow:** Sentence Transformers downloads the model on first use. Subsequent calls use the local cache.

**Windows package installation errors:** Use Python 3.11 64-bit and install the latest Microsoft Visual C++ Redistributable if a native dependency requests it.
