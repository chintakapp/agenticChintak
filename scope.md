# 🧠 Chintak AI: Core Architecture & Tasks

## 🚀 Phase 1: LangGraph Refactoring (The Cognitive Brain)
- [ ] **Define State Management (`core_engine.py`):** Create `ProvaState` (TypedDict) with keys: `user_message`, `memory_context`, `history`, `emotional_state` (dict), `generated_reply`, and `retry_count`.
- [ ] **Create Graph Nodes:**
  - [ ] `retrieve_memory_node`: Fetch data from Supabase pgvector.
  - [ ] `analyze_emotion_node`: **[NEW]** Explicitly evaluate the user's current sentiment and generate a specific physical action/micro-expression response. Output this as a structured JSON object.
  - [ ] `generate_reply_node`: Merge `SYSTEM_BASE`, `memory_context`, and the output from `analyze_emotion_node` to call the Groq LLM.
  - [ ] `guardrail_node`: Check for "AI/Assistant" leakage and trigger a retry loop if needed.
- [ ] **Compile the Graph:** Replace the old sequential `generate_reply` function with the compiled LangGraph workflow.

## 🎭 Phase 2: Persona & Prompt Engineering (The Vibe)
- [ ] **Hinglish Action Prompt:** Inject the dynamic roleplay rule into the `dynamic_block` (e.g., ensuring the response format always adheres to `{"action": "*Ek lambi saans lekar...*", "dialogue": "Haan toh..."}`).
- [ ] **Dual Engine Setup:** Separate the logic. The "Main Prova Brain" uses deep relational context, while "Roleplay Characters" focus more on immediate script/actions.

## 🗄️ Phase 3: Database & Emotional Memory (Supabase)
- [ ] **Wire Vector Search:** Connect `app.memory_engine.retrieve_relevant_context` to the new LangGraph memory node.
- [ ] **State Updates:** Write logic to update `mood_logs` and `relationship_state` tables after evaluating the user's sentiment in a session (using the data from `analyze_emotion_node`).

## ⚡ Phase 4: API & Streaming (FastAPI)
- [ ] **Structured Response:** Modify the endpoint to return the response as a clear JSON payload containing both `action` (the emotional cue) and `dialogue` (the actual text).
- [ ] **Streaming Support (Optional for now):** Upgrade the POST `/chat` endpoint in `routes.py` to stream responses using Server-Sent Events (SSE). *Note: Streaming structured JSON containing both actions and dialogue will require careful chunk parsing on the React side.*
- [ ] **Frontend Handshake:** Ensure React handles the explicit `action` and `dialogue` properties correctly.