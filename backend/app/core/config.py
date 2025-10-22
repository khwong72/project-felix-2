"""
Application configuration using Pydantic Settings.
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Anthropic API
    ANTHROPIC_API_KEY: str = Field(..., description="Anthropic API key for Claude")

    # Supabase
    SUPABASE_URL: str = Field(..., description="Supabase project URL")
    SUPABASE_KEY: str = Field(..., description="Supabase anon/public key")
    SUPABASE_SERVICE_ROLE_KEY: str = Field(..., description="Supabase service role key")

    # OpenAI
    OPENAI_API_KEY: str = Field(..., description="OpenAI API key for embeddings")

    # Perplexity API (for research)
    PERPLEXITY_API_KEY: str = Field(..., description="Perplexity API key for web research")
    PERPLEXITY_MODEL: str = Field(default="sonar", description="Perplexity model to use")
    PERPLEXITY_MAX_TOKENS: int = Field(default=2000, description="Max tokens for Perplexity responses")

    # Apollo API (for company enrichment and executive search)
    APOLLO_API_KEY: str = Field(..., description="Apollo.io API key for company enrichment")

    # Apify API (for LinkedIn post scraping)
    APIFY_API_TOKEN: str = Field(..., description="Apify API token for LinkedIn scraping")

    # Application Settings
    ENVIRONMENT: str = Field(default="development", description="Environment: development, staging, production")
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")

    # API Configuration
    API_V1_PREFIX: str = Field(default="/api", description="API route prefix")
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173", "http://localhost:5174", "http://localhost:5176"],
        description="Allowed CORS origins"
    )

    # Cost tracking
    TARGET_COST_PER_POST: float = Field(default=0.05, description="Target cost per post generation in USD")

    # Claude model configuration
    CLAUDE_MODEL: str = Field(default="claude-sonnet-4-20250514", description="Claude model to use")
    CLAUDE_MAX_TOKENS: int = Field(default=2000, description="Default max tokens for Claude responses")

    # OpenAI embeddings
    OPENAI_EMBEDDING_MODEL: str = Field(default="text-embedding-ada-002", description="OpenAI embedding model")
    EMBEDDING_DIMENSIONS: int = Field(default=1536, description="Embedding vector dimensions")

    # Content generation settings
    MIN_WORD_COUNT: int = Field(default=200, description="Minimum word count for generated posts")
    MAX_WORD_COUNT: int = Field(default=300, description="Maximum word count for generated posts")
    MIN_BURSTINESS_SCORE: float = Field(default=8.0, description="Minimum burstiness score")
    MIN_CONFIDENCE_SCORE: float = Field(default=0.7, description="Minimum confidence score to accept content")
    MAX_GENERATION_ITERATIONS: int = Field(default=3, description="Maximum self-evaluation iterations")

    # Forbidden words and characters
    FORBIDDEN_WORDS: List[str] = Field(
        default=["delve", "tapestry", "leverage", "synergy", "robust", "utilize", "whilst"],
        description="AI marker words to avoid"
    )
    FORBIDDEN_CHARS: List[str] = Field(
        default=["—"],  # M-dash
        description="Forbidden characters"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


# Global settings instance
settings = Settings()
