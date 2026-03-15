from supabase import create_client
from app.config import settings

# Supabase Client (global singleton)
supabase = create_client(
    settings.SUPABASE_URL,
    settings.SUPABASE_KEY
)