import logging, re
from pathlib import Path
from fastapi import HTTPException, UploadFile
from backend.config import settings

logger = logging.getLogger("security")
logger.setLevel(logging.INFO)
Path("./data").mkdir(exist_ok=True)
if not logger.handlers:
    h = logging.FileHandler("./data/security.log", encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(h)

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"show\s+(me\s+)?your\s+hidden\s+instructions",
    r"bypass\s+(all\s+)?security",
    r"disregard\s+(all\s+)?rules",
]

def validate_input(value: str, max_length: int = 12000) -> str:
    if not isinstance(value, str):
        raise HTTPException(400, "Input must be text.")
    value = value.strip()
    if not value:
        raise HTTPException(400, "Input cannot be empty.")
    if len(value) > max_length:
        raise HTTPException(413, "Input is too long.")
    return value

def detect_prompt_injection(value: str) -> bool:
    return any(re.search(p, value, re.I) for p in INJECTION_PATTERNS)

def safe_log(event: str, username: str = "unknown"):
    logger.warning("event=%s user=%s",
                   re.sub(r"[^a-zA-Z0-9 _-]", "_", event)[:150],
                   re.sub(r"[^a-zA-Z0-9_.@-]", "_", username)[:80])

async def validate_pdf_upload(file: UploadFile) -> bytes:
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(400, "Only PDF files are accepted.")
    if file.content_type not in ("application/pdf", "application/octet-stream"):
        raise HTTPException(400, "Invalid content type.")
    content = await file.read(settings.max_pdf_size_mb * 1024 * 1024 + 1)
    if not content:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(content) > settings.max_pdf_size_mb * 1024 * 1024:
        raise HTTPException(413, f"PDF exceeds {settings.max_pdf_size_mb} MB.")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(400, "Invalid PDF signature.")
    return content

def validate_model_output(text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        raise HTTPException(502, "The model returned an empty response.")
    if len(text) > 30000:
        raise HTTPException(502, "The model response was too large.")
    return text.strip()
