"""
Supabase client singleton.
"""
from typing import Optional
from supabase import create_client, Client
from app.core.config import settings


class SupabaseClient:
    """Singleton class for Supabase client."""

    _instance: Optional[Client] = None

    @classmethod
    def get_client(cls) -> Client:
        """
        Get or create Supabase client instance.

        Returns:
            Client: Supabase client instance
        """
        if cls._instance is None:
            cls._instance = create_client(
                supabase_url=settings.SUPABASE_URL,
                supabase_key=settings.SUPABASE_KEY
            )
        return cls._instance

    @classmethod
    def get_admin_client(cls) -> Client:
        """
        Get Supabase client with service role key for admin operations.

        Returns:
            Client: Supabase admin client instance
        """
        return create_client(
            supabase_url=settings.SUPABASE_URL,
            supabase_key=settings.SUPABASE_SERVICE_ROLE_KEY
        )


# Convenience function to get client
def get_supabase() -> Client:
    """Get Supabase client instance."""
    return SupabaseClient.get_client()


def get_supabase_admin() -> Client:
    """Get Supabase admin client instance."""
    return SupabaseClient.get_admin_client()
