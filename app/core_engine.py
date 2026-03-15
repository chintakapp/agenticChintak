import json
from typing import TypedDict, List, Dict, Optional
from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field
from app.emotion_engine import detect_emotion

from app.llm import call_llm
from app.prompt_builder import build_system_prompt
import app.memory_engine as memory_engine


# =====================================================
# STATE
# =====================================================

class ProvaState(TypedDict):
    user_message: str
    memory_context: str
    history: List[Dict[str, str]]
    dynamic_block: str
    system_base: str
    relationship_layer: str
    emotion_analysis: Dict
    generated_reply: str
    retry_count: int


# =====================================================
# OUTPUT SCHEMA
# =====================================================

class ProvaResponseSchema(BaseModel):
    action: str = Field(description="italic physical action")
    emotion: str = Field(description="core emotion")
    dialogue: str = Field(description="spoken dialogue")


# =====================================================
# NODE 1 : MEMORY RETRIEVAL
# =====================================================

def retrieve_memory_node(state: ProvaState):

    return {
        "memory_context": state.get("memory_context", "")
    }


# =====================================================
# NODE 2 : EMOTION ANALYSIS
# =====================================================

def analyze_emotion_node(state: ProvaState):

    emotion = detect_emotion(state["user_message"])

    parsed = {
        "emotion": emotion,
        "action": "*looks at you softly*"
    }

    return {"emotion_analysis": parsed}


# =====================================================
# NODE 3 : GENERATE REPLY
# =====================================================

def generate_reply_node(state: ProvaState):

    emotion_action = state["emotion_analysis"].get(
        "action",
        "*looks at you softly*"
    )

    system_prompt = build_system_prompt(
        system_base=state.get("system_base", ""),
        relationship_layer=state.get("relationship_layer", ""),
        memory_context=state.get("memory_context", ""),
        dynamic_block=state.get("dynamic_block", ""),
        emotion_action=emotion_action
    )

    messages = [
        {"role": "system", "content": system_prompt}
    ]

    if state.get("history"):
        trimmed = state["history"][-8:]
        messages.extend(trimmed)

    messages.append({
        "role": "user",
        "content": state["user_message"]
    })

    emotion = state["emotion_analysis"].get("emotion", "calm").lower()

    if emotion in ["sad", "serious", "stressed", "pensive"]:
        temp = 0.9
    elif emotion in ["flirty", "playful", "happy"]:
        temp = 1.1
    else:
        temp = 1.0
   

    response = call_llm(
        messages,
        temperature=temp,
        json_mode=True
    )

    return {"generated_reply": response}


# =====================================================
# NODE 4 : GUARDRAIL
# =====================================================

def guardrail_node(state: ProvaState):

    reply = state["generated_reply"].lower()

    leakage = [
        "ai model",
        "as an ai",
        "how can i help"
    ]

    if any(x in reply for x in leakage):

        state["retry_count"] += 1

        if state["retry_count"] >= 2:

            fallback = {
                "action": state["emotion_analysis"].get(
                    "action",
                    "*looks thoughtful*"
                ),
                "emotion": state["emotion_analysis"].get(
                    "emotion",
                    "calm"
                ),
                "dialogue": "Rudu... ek minute chinta kortesi."
            }

            state["generated_reply"] = json.dumps(fallback)

    return state


# =====================================================
# ROUTER
# =====================================================

def route_guardrail(state: ProvaState):

    reply = state["generated_reply"].lower()

    leakage = [
        "ai model",
        "as an ai",
        "how can i help"
    ]

    needs_retry = any(x in reply for x in leakage)

    if needs_retry and state["retry_count"] < 2:
        return "retry"

    return "done"


# =====================================================
# GRAPH
# =====================================================

workflow = StateGraph(ProvaState)

workflow.add_node("retrieve_memory", retrieve_memory_node)
workflow.add_node("analyze_emotion", analyze_emotion_node)
workflow.add_node("generate_reply", generate_reply_node)
workflow.add_node("guardrail", guardrail_node)

workflow.set_entry_point("retrieve_memory")

workflow.add_edge("retrieve_memory", "analyze_emotion")
workflow.add_edge("analyze_emotion", "generate_reply")
workflow.add_edge("generate_reply", "guardrail")

workflow.add_conditional_edges(
    "guardrail",
    route_guardrail,
    {
        "retry": "generate_reply",
        "done": END
    }
)

prova_brain = workflow.compile()


# =====================================================
# MAIN ENTRY
# =====================================================

def generate_reply(
    user_message: str,
    memory_context: str = "",
    history: Optional[List] = None,
    dynamic_block: str = "",
    system_base: str = "",
    relationship_layer: str = ""
):

    initial_state = {
        "user_message": user_message,
        "memory_context": memory_context,
        "history": history or [],
        "dynamic_block": dynamic_block,
        "system_base": system_base,
        "relationship_layer": relationship_layer,
        "emotion_analysis": {},
        "generated_reply": "",
        "retry_count": 0
    }

    final_state = prova_brain.invoke(initial_state)

    return final_state["generated_reply"]