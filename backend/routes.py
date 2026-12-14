import hashlib, os, uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import User, Document
from backend.schemas import (RegisterRequest, TokenResponse, ChatRequest, AskRequest,
    JobDescriptionRequest, SkillGapRequest, InterviewRequest)
from backend.auth import (hash_password, verify_password, create_access_token,
    get_current_user, get_current_admin)
from backend.security import validate_input, detect_prompt_injection, validate_pdf_upload, safe_log
from backend.config import settings
from backend.services import chat, analyze_job, compare_skills, interview_questions
from backend.rag_service import process_pdf, ask_documents, delete_document_vectors

router = APIRouter(prefix="/api")

@router.post("/auth/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter((User.username == payload.username) | (User.email == payload.email)).first():
        raise HTTPException(409, "Username or email already exists.")
    user = User(username=payload.username, email=payload.email,
                hashed_password=hash_password(payload.password), role="user")
    db.add(user); db.commit(); db.refresh(user)
    return {"message": "Registration successful."}

@router.post("/auth/login", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password) or not user.is_active:
        raise HTTPException(401, "Incorrect username or password.")
    return {"access_token": create_access_token(user), "token_type": "bearer"}

@router.get("/auth/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "username": user.username, "email": user.email, "role": user.role}

@router.post("/chat")
def chat_endpoint(payload: ChatRequest, user: User = Depends(get_current_user)):
    message = validate_input(payload.message)
    if detect_prompt_injection(message):
        safe_log("Potential prompt injection blocked", user.username)
        raise HTTPException(400, "Potentially unsafe instructions detected.")
    return {"response": chat(message)}

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...), user: User = Depends(get_current_user),
                         db: Session = Depends(get_db)):
    content = await validate_pdf_upload(file)
    digest = hashlib.sha256(content).hexdigest()
    existing = db.query(Document).filter_by(owner_id=user.id, sha256=digest).first()
    if existing:
        return {"document_id": existing.id, "filename": existing.filename,
                "chunks": 0, "message": "This document was already uploaded."}
    doc = Document(owner_id=user.id, filename=Path(file.filename).name,
                   stored_name=f"{uuid.uuid4().hex}.pdf", sha256=digest)
    db.add(doc); db.commit(); db.refresh(doc)
    destination = Path(settings.upload_dir) / doc.stored_name
    destination.write_bytes(content)
    try:
        count = process_pdf(str(destination), user.id, doc.id)
    except Exception as exc:
        db.delete(doc); db.commit()
        destination.unlink(missing_ok=True)
        raise HTTPException(422, f"Could not process PDF: {str(exc)[:250]}")
    return {"document_id": doc.id, "filename": doc.filename, "chunks": count}

@router.get("/documents")
def list_documents(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs = db.query(Document).filter_by(owner_id=user.id).order_by(Document.created_at.desc()).all()
    return [{"id": d.id, "filename": d.filename, "created_at": d.created_at.isoformat()} for d in docs]

@router.delete("/documents/{document_id}")
def delete_document(document_id: int, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    doc = db.query(Document).filter_by(id=document_id, owner_id=user.id).first()
    if not doc:
        raise HTTPException(404, "Document not found.")
    delete_document_vectors(user.id, doc.id)
    (Path(settings.upload_dir) / doc.stored_name).unlink(missing_ok=True)
    db.delete(doc); db.commit()
    return {"message": "Document deleted."}

@router.post("/documents/ask")
def ask_endpoint(payload: AskRequest, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    question = validate_input(payload.question)
    if detect_prompt_injection(question):
        safe_log("Potential RAG prompt injection blocked", user.username)
        raise HTTPException(400, "Potentially unsafe instructions detected.")
    if payload.document_id is not None:
        owned = db.query(Document).filter_by(id=payload.document_id, owner_id=user.id).first()
        if not owned:
            raise HTTPException(404, "Document not found.")
    return ask_documents(question, user.id, payload.document_id)

@router.post("/jobs/analyze")
def job_analyze(payload: JobDescriptionRequest, user: User = Depends(get_current_user)):
    return {"analysis": analyze_job(validate_input(payload.job_description, 20000))}

@router.post("/jobs/skill-gap")
def skill_gap(payload: SkillGapRequest, user: User = Depends(get_current_user)):
    return {"analysis": compare_skills(validate_input(payload.resume_text, 20000),
                                       validate_input(payload.job_description, 20000))}

@router.post("/jobs/interview-questions")
def questions(payload: InterviewRequest, user: User = Depends(get_current_user)):
    return {"questions": interview_questions(payload.job_title, payload.skills, payload.level)}

@router.get("/admin/users")
def admin_users(admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id).all()
    return [{"id": u.id, "username": u.username, "email": u.email,
             "role": u.role, "is_active": u.is_active} for u in users]

@router.patch("/admin/users/{user_id}/active")
def set_user_active(user_id: int, active: bool = Form(...),
                    admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    target = db.query(User).filter_by(id=user_id).first()
    if not target:
        raise HTTPException(404, "User not found.")
    if target.id == admin.id and not active:
        raise HTTPException(400, "You cannot deactivate your own account.")
    target.is_active = active; db.commit()
    return {"message": "User status updated."}
