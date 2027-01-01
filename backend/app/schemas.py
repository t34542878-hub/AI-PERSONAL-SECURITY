from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


# --- Auth ---
class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    full_name: str = Field(..., min_length=2, max_length=120)
    password: str = Field(..., min_length=8, max_length=128)
    preferred_language: str = Field(default="ta", max_length=16)


class LoginRequest(BaseModel):
    email: str
    password: str
    device_name: str = Field(default="Web Browser", max_length=160)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    preferred_language: Optional[str] = Field(default=None, max_length=16)
    theme: Optional[str] = Field(default=None, max_length=16)


class PasswordRecoveryRequest(BaseModel):
    email: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    preferred_language: str
    theme: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class SessionResponse(BaseModel):
    id: int
    device_name: str
    created_at: datetime
    expires_at: datetime
    revoked: bool

    model_config = {"from_attributes": True}


# --- AI Brain ---
class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str = Field(..., min_length=1, max_length=8000)
    model_id: str = Field(default="gemini-2.5-flash", max_length=80)


# --- Scanner ---
class ScanRequest(BaseModel):
    scan_type: str = Field(..., pattern="^(url|email|message|payment|subscription|qr)$")
    content: str = Field(..., min_length=1, max_length=20000)


class ScanResponse(BaseModel):
    id: int
    scan_type: str
    target_preview: str
    risk_level: str
    confidence: str
    summary: str
    evidence: List[str]
    recommendations: List[str]
    reputation_checked: bool
    created_at: datetime


# --- Intent Shield ---
class IntentActionCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    user_intent: str = Field(..., min_length=3, max_length=2000)
    target_resource: str = Field(..., min_length=2, max_length=255)
    data_accessed: str = Field(..., min_length=2, max_length=1000)
    expected_changes: str = Field(..., min_length=2, max_length=1000)


class IntentDecisionRequest(BaseModel):
    decision: str = Field(..., pattern="^(approve|cancel)$")


# --- Agents ---
class AgentRunRequest(BaseModel):
    agent_id: str = Field(..., min_length=2, max_length=60)
    goal: str = Field(..., min_length=3, max_length=2000)


# --- Memory ---
class MemoryCreate(BaseModel):
    category: str = Field(default="preference", max_length=60)
    title: str = Field(..., min_length=2, max_length=160)
    content: str = Field(..., min_length=2, max_length=5000)
    allow_ai_access: bool = True


class MemoryUpdate(BaseModel):
    category: Optional[str] = Field(default=None, max_length=60)
    title: Optional[str] = Field(default=None, min_length=2, max_length=160)
    content: Optional[str] = Field(default=None, min_length=2, max_length=5000)
    allow_ai_access: Optional[bool] = None


# --- Automations ---
class AutomationCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=160)
    trigger_type: str = Field(..., pattern="^(schedule|file_upload|scan_alert|manual)$")
    trigger_config: str = Field(default="", max_length=255)
    action_description: str = Field(..., min_length=3, max_length=2000)
