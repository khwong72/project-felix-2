"""
Pydantic models for request/response validation.
"""
from datetime import datetime, date
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field, EmailStr, field_validator
import json


# ============= User Schemas =============
class UserBase(BaseModel):
    email: EmailStr
    tier: Optional[str] = "free"


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: UUID
    api_key: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============= Project Schemas =============
class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    tags: Optional[List[str]] = None


class ProjectResponse(ProjectBase):
    id: int
    user_id: Optional[int] = None  # Optional - no authentication
    is_active: bool
    tags: Optional[List[str]] = None  # Company topics/themes
    created_at: datetime
    updated_at: datetime

    @field_validator('tags', mode='before')
    @classmethod
    def parse_tags(cls, v):
        """Parse tags from JSON string if needed."""
        if v is None:
            return None
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return None
        return v

    class Config:
        from_attributes = True


# ============= Executive Schemas =============
class ExecutiveBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    title: Optional[str] = None
    linkedin_url: Optional[str] = None
    twitter_url: Optional[str] = None
    bio: Optional[str] = None


class ExecutiveCreate(ExecutiveBase):
    project_id: int


class ExecutiveUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    title: Optional[str] = None
    linkedin_url: Optional[str] = None
    twitter_url: Optional[str] = None
    bio: Optional[str] = None


class ExecutiveResponse(ExecutiveBase):
    id: int
    project_id: int
    style_presets: Optional[List[Dict[str, Any]]] = None
    default_style: Optional[str] = None
    is_active: Optional[bool] = None
    voice_metadata: Optional[Dict[str, Any]] = None
    # Scraping status fields
    scraping_status: Optional[str] = None  # pending, in_progress, completed, failed
    scraping_error: Optional[str] = None
    posts_scraped_count: Optional[int] = None
    last_scraped_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @field_validator('style_presets', 'voice_metadata', mode='before')
    @classmethod
    def parse_json_fields(cls, v):
        """Parse JSON fields from string if needed."""
        if v is None:
            return None
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return None
        return v

    class Config:
        from_attributes = True


# ============= Executive Post Schemas =============
class ExecutivePostBase(BaseModel):
    content: str = Field(..., min_length=1)
    platform: str = "linkedin"
    posted_date: Optional[date] = None
    engagement_metrics: Optional[Dict[str, Any]] = None


class ExecutivePostCreate(ExecutivePostBase):
    executive_id: int


class ExecutivePostResponse(ExecutivePostBase):
    id: int
    executive_id: int
    created_at: datetime

    @field_validator('engagement_metrics', mode='before')
    @classmethod
    def parse_engagement_metrics(cls, v):
        """Parse engagement_metrics from JSON string if needed."""
        if v is None:
            return None
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return None
        return v

    class Config:
        from_attributes = True


# ============= Generated Post Schemas =============
class GeneratedPostBase(BaseModel):
    topic: Optional[str] = None
    content: str = Field(..., min_length=1)
    hook: Optional[str] = None
    platform: str = "linkedin"  # Target platform: linkedin, twitter, etc.
    status: str = "DRAFT"  # ARCHIVED, DRAFT, PUBLISHED, QUEUED (UPPERCASE)
    content_mode: str = "CREATE_FOR_YOU"  # CREATE_FOR_YOU, AUTOMATIC_NEWS, QUEUE
    confidence_score: Optional[float] = None
    burstiness_score: Optional[float] = None
    research_data: Optional[Dict[str, Any]] = None
    research_sources: Optional[List[Dict[str, str]]] = None  # Sources from Perplexity
    fact_check_results: Optional[Dict[str, Any]] = None
    style_issues: Optional[Dict[str, Any]] = None
    scheduled_for: Optional[datetime] = None


class GeneratedPostCreate(GeneratedPostBase):
    executive_id: int


class GeneratedPostUpdate(BaseModel):
    topic: Optional[str] = None
    content: Optional[str] = None
    hook: Optional[str] = None
    platform: Optional[str] = None
    status: Optional[str] = None
    content_mode: Optional[str] = None
    confidence_score: Optional[float] = None
    burstiness_score: Optional[float] = None
    research_data: Optional[Dict[str, Any]] = None
    research_sources: Optional[List[Dict[str, str]]] = None
    fact_check_results: Optional[Dict[str, Any]] = None
    style_issues: Optional[Dict[str, Any]] = None
    scheduled_for: Optional[datetime] = None


class GeneratedPostResponse(GeneratedPostBase):
    id: int
    executive_id: int
    created_at: datetime
    updated_at: datetime

    @field_validator('research_data', 'fact_check_results', 'style_issues', mode='before')
    @classmethod
    def parse_json_dict_fields(cls, v):
        """Parse JSON dict fields from string if needed."""
        if v is None:
            return None
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return None
        return v

    @field_validator('research_sources', mode='before')
    @classmethod
    def parse_json_list_fields(cls, v):
        """Parse JSON list fields from string if needed."""
        if v is None:
            return None
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return None
        return v

    class Config:
        from_attributes = True


# ============= Citation Schemas =============
class CitationBase(BaseModel):
    claim: str = Field(..., min_length=1)
    source_url: Optional[str] = None
    confidence: Optional[float] = None


class CitationCreate(CitationBase):
    post_id: int


class CitationResponse(CitationBase):
    id: int
    post_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ============= Cost Tracking Schemas =============
class CostTrackingBase(BaseModel):
    operation: Optional[str] = None
    tokens_used: Optional[int] = None
    cost_usd: float


class CostTrackingCreate(CostTrackingBase):
    user_id: UUID


class CostTrackingResponse(CostTrackingBase):
    id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============= Content Generation Request/Response =============
class GenerateContentRequest(BaseModel):
    executive_id: int  # Changed from UUID to int
    topic: str = Field(..., min_length=1, max_length=500)
    platform: Optional[str] = "linkedin"  # Target platform
    style_preset: Optional[str] = "professional"


class GenerateContentResponse(BaseModel):
    content: str
    hook: Optional[str] = None
    confidence: float
    burstiness: float
    iterations: int
    facts: List[Dict[str, Any]] = []
    sources: List[Dict[str, str]] = []  # Research sources from Perplexity
    cost_usd: float
    post_id: UUID
    style_issues: Optional[Dict[str, Any]] = None


# ============= Error Response =============
class ErrorResponse(BaseModel):
    error: str
    code: str
    detail: Optional[str] = None
