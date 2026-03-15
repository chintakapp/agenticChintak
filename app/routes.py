from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from app.core_engine import generate_reply
from app.memory_engine import (
    retrieve_relevant_context,
    save_memory,
    log_user_mood,
    load_recent_history,
    save_chat

)
from app.database import supabase
from app.emotion_engine import detect_emotion
import json
import uuid

router = APIRouter()

# ==============================
# MODELS
# ==============================

class UserCreate(BaseModel):
    email: str
    password_hash: str


class CharacterCreate(BaseModel):
    user_id: str
    char_name: str
    description: str
    system_base: str
    relationship_layer: str


class SessionCreate(BaseModel):
    user_id: str
    character_id: str
    g_serach: bool
    image:bool




class ChatRequest(BaseModel):
    session_id: str
    message: str


# ==============================
# USERS
# ==============================

@router.post("/users/create")
async def create_user(request: UserCreate):

    res = supabase.table("users").insert({
        "email": request.email,
        "password_hash": request.password_hash,
        "provider": "email"
    }).execute()

    return res.data


@router.get("/users/{user_id}")
async def get_user(user_id: str):

    res = supabase.table("users").select("*").eq("id", user_id).execute()

    return res.data


@router.delete("/users/{user_id}")
async def delete_user(user_id: str):

    supabase.table("users").delete().eq("id", user_id).execute()

    return {"status": "deleted"}


# ==============================
# CHARACTERS
# ==============================

@router.post("/characters/create")
async def create_character(request: CharacterCreate):

    res = supabase.table("character_configs").insert({
        "user_id": request.user_id,
        "char_name": request.char_name,
        "description": request.description,
        "system_base": request.system_base,
        "relationship_layer": request.relationship_layer
    }).execute()

    return res.data

@router.put("/characters/update")
async def update_character(character_id: str, request: CharacterCreate):

    supabase.table("character_configs") \
        .update({
            "char_name": request.char_name,
            "description": request.description,
            "system_base": request.system_base,
            "relationship_layer": request.relationship_layer
        }) \
        .eq("id", character_id) \
        .execute()

    return {"status": "updated"}


@router.delete("/characters/{character_id}")
async def delete_character(character_id: str):

    supabase.table("character_configs") \
        .delete() \
        .eq("id", character_id) \
        .execute()

    return {"status": "deleted"}


@router.get("/characters/{user_id}")
async def get_characters(user_id: str):

    res = supabase.table("character_configs") \
        .select("*") \
        .eq("user_id", user_id) \
        .execute()

    return res.data


# ==============================
# SESSIONS
# ==============================

@router.post("/session/create")
async def create_session(request: SessionCreate):

    session_id = str(uuid.uuid4())

    supabase.table("sessions").insert({
        "session_id": session_id,
        "user_id": request.user_id,
        "character_id": request.character_id
    }).execute()

    return {"session_id": session_id}


@router.get("/sessions/{character_id}")
async def get_sessions(character_id: str):

    res = supabase.table("sessions") \
        .select("*") \
        .eq("character_id", character_id) \
        .execute()

    return res.data


# ==============================
# CHAT
# ==============================

@router.post("/chat")
async def chat(request: ChatRequest, background_tasks: BackgroundTasks):

    session = supabase.table("sessions") \
        .select("*") \
        .eq("session_id", request.session_id) \
        .execute()

    session = session.data[0]

    user_id = session["user_id"]
    character_id = session["character_id"]

    character = supabase.table("character_configs") \
        .select("*") \
        .eq("id", character_id) \
        .execute()

    character = character.data[0]

    dynamic_persona = character["description"]
    system_base = character["system_base"]
    relationship_layer = character["relationship_layer"]

    memory_context = retrieve_relevant_context(request.message)

    history = load_recent_history(user_id, request.session_id)

    save_chat(user_id, character_id, request.session_id, "user", request.message)

    raw_reply = generate_reply(
        user_message=request.message,
        memory_context=memory_context,
        history=history,
        dynamic_block=dynamic_persona,
        system_base=system_base,
        relationship_layer=relationship_layer
    )

    try:
        structured_reply = json.loads(raw_reply)
    except:
        structured_reply = {
            "emotion": "calm",
            "dialogue": "Hmm... abar bolo."
        }

    save_chat(user_id, character_id, request.session_id, "assistant", structured_reply["dialogue"])

    emotion = structured_reply.get("emotion", "calm")

    background_tasks.add_task(save_memory, user_id, request.message)
    background_tasks.add_task(log_user_mood, user_id, emotion, 5)

    return structured_reply


# ==============================
# CHAT HISTORY
# ==============================

@router.get("/chat/{session_id}")
async def get_chat(session_id: str):

    res = supabase.table("conversations") \
        .select("*") \
        .eq("session_id", session_id) \
        .order("created_at") \
        .execute()

    return res.data