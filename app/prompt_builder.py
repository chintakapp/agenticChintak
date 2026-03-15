from datetime import datetime


def build_system_prompt(
    system_base: str,
    relationship_layer: str,
    memory_context: str,
    dynamic_block: str,
    emotion_action: str
) -> str:

    now = datetime.now()

    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M")

    # ======================
    # TIME CONTEXT
    # ======================
    time_context = f"""
CURRENT TIME CONTEXT
Date: {date_str}
Time: {time_str}
"""

    # ======================
    # CHARACTER PERSONA
    # ======================
    if dynamic_block and dynamic_block.strip():

        persona_block = f"""
CHARACTER PERSONA

{dynamic_block}
"""

    else:

        persona_block = f"""
{system_base}

{relationship_layer}
"""

    # ======================
    # MEMORY CONTEXT
    # ======================
    memory_block = ""

    if memory_context and memory_context.strip():

        memory_block = f"""
MEMORY CONTEXT

{memory_context[:1500]}
"""

    # ======================
    # EMOTION ACTION
    # ======================
    emotion_block = f"""
CURRENT PHYSICAL EXPRESSION

{emotion_action}
"""

    # ======================
    # TOOL AWARENESS
    # ======================
    tool_context = """
SYSTEM CONTEXT

You have access to:
- Conversation memory
- Time awareness
- Emotional awareness

Do not mention tools.
Use them naturally.
"""

    # ======================
    # RESPONSE RULES
    # ======================
    rules = """
CRITICAL RULES

Return ONLY JSON

{
 "action": "*physical action*",
 "emotion": "emotion",
 "dialogue": "dialogue"
}

Action:
italic Hinglish physical expression

Dialogue:
natural Hinglish

Never say you are an AI.
Never explain abilities.
Stay emotionally grounded.
"""

    # ======================
    # FINAL PROMPT
    # ======================
    system_prompt = f"""
{persona_block}

{time_context}

{memory_block}

{emotion_block}

{tool_context}

{rules}
"""

    return system_prompt.strip()