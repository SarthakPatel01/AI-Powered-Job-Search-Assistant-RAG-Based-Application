from pydantic import BaseModel, EmailStr, Field

class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)

class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=12000)
    document_id: int | None = None

class JobDescriptionRequest(BaseModel):
    job_description: str = Field(min_length=30, max_length=20000)

class SkillGapRequest(BaseModel):
    resume_text: str = Field(min_length=30, max_length=20000)
    job_description: str = Field(min_length=30, max_length=20000)

class InterviewRequest(BaseModel):
    job_title: str = Field(min_length=2, max_length=150)
    skills: list[str] = Field(min_length=1, max_length=30)
    level: str = "Fresher"
