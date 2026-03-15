from app.database import supabase
from app.embedding_engine import generate_embedding


# ==========================================
# MEMORY SAVE
# ==========================================

def save_memory(user_id: str, content: str):

    if not content or not content.strip():
        return

    try:

        vector = generate_embedding(content)

        data = {
            "user_id": user_id,
            "content": content,
            "embedding": vector
        }

        supabase.table("memories").insert(data).execute()

    except Exception as e:
        print("Memory Save Error:", e)


# ==========================================
# VECTOR SEARCH
# ==========================================

def retrieve_relevant_context(user_message: str, top_k: int = 5):

    if not user_message or not user_message.strip():
        return ""

    try:

        query_embedding = generate_embedding(user_message)

        response = supabase.rpc(
            "match_memories",
            {
                "query_embedding": query_embedding,
                "match_count": top_k
            }
        ).execute()

        if not response.data:
            return ""
    

        return "\n".join([row["content"] for row in response.data])

    except Exception as e:
        print("Vector Search Error:", e)
        return ""


# ==========================================
# MOOD LOG
# ==========================================

def log_user_mood(user_id: str, mood: str, score: int):

    try:

        data = {
            "user_id": user_id,
            "mood": mood,
            "score": score
        }

        supabase.table("mood_logs").insert(data).execute()

    except Exception as e:
        print("Mood Log Error:", e)


# ==========================================
# CHAT HISTORY
# ==========================================

def load_chat_history(user_id):

    from app.database import supabase

    res = (
        supabase.table("messages")
        .select("text, sender")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(8)
        .execute()
    )

    history = []

    for m in reversed(res.data):
        history.append({
            "role": m["sender"],
            "content": m["text"]
        })

    return history

# ==========================================
# CHARACTER CONFIG
# ==========================================

def save_character_config(user_id: str, char_name: str, description: str):

    try:

        supabase.table("character_configs").update(
            {"is_active": False}
        ).eq("user_id", user_id).execute()

        supabase.table("character_configs").insert(
            {
                "user_id": user_id,
                "char_name": char_name,
                "description": description,
                "is_active": True
            }
        ).execute()

    except Exception as e:
        print("Character Save Error:", e)


def get_active_character_config(user_id: str):

    try:

        response = (
            supabase.table("character_configs")
            .select("description, system_base, relationship_layer")
            .eq("user_id", user_id)
            .eq("is_active", True)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    except Exception as e:
        print("Character Fetch Error:", e)
        return None


def save_chat(user_id, character_id, session_id, role, content):

    from app.database import supabase

    supabase.table("conversations").insert({
        "user_id": user_id,
        "character_id": character_id,
        "session_id": session_id,
        "role": role,
        "content": content
    }).execute()


def load_recent_history(user_id, session_id):

    res = (
        supabase.table("conversations")
        .select("role,content")
        .eq("user_id", user_id)
        .eq("session_id", session_id)
        .order("created_at", desc=True)
        .limit(8)
        .execute()
    )

def get_session(session_id: str):

    response = (
        supabase.table("conversations")
        .select("user_id, character_name")
        .eq("session_id", session_id)
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]