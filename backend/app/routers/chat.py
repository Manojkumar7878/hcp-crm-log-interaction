from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from langchain_core.messages import HumanMessage, AIMessage

from app import models, schemas
from app.database import get_db
from app.agent.graph import build_graph

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/", response_model=schemas.ChatResponse)
def chat(payload: schemas.ChatRequest, db: Session = Depends(get_db)):
    # Persist the user's message
    db.add(models.ChatMessage(session_id=payload.session_id, role="user", content=payload.message))
    db.commit()

    # Rebuild recent session history for context
    history = (
        db.query(models.ChatMessage)
        .filter(models.ChatMessage.session_id == payload.session_id)
        .order_by(models.ChatMessage.created_at.asc())
        .all()
    )
    messages = []
    for m in history:
        if m.role == "user":
            messages.append(HumanMessage(content=m.content))
        elif m.role == "assistant":
            messages.append(AIMessage(content=m.content))

    graph = build_graph(db)
    result = graph.invoke({"messages": messages})

    final_message = result["messages"][-1]
    reply_text = final_message.content or "Done."

    tool_calls = []
    for m in result["messages"]:
        if getattr(m, "tool_calls", None):
            tool_calls.extend([{"name": tc["name"], "args": tc["args"]} for tc in m.tool_calls])

    db.add(models.ChatMessage(session_id=payload.session_id, role="assistant", content=reply_text))
    db.commit()

    return schemas.ChatResponse(reply=reply_text, tool_calls=tool_calls)
