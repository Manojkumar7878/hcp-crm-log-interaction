"""
LangGraph / LangChain tools used by the HCP sales agent.

Five tools are implemented:
  1. log_interaction        - create a new HCP interaction record (with LLM-assisted
                               summarization + entity extraction from free text).
  2. edit_interaction        - modify fields on an existing interaction.
  3. search_hcp_history      - retrieve past interactions for a given HCP, useful for
                               context before/after a visit.
  4. recommend_materials     - suggest which brochures/samples to bring based on the
                               HCP's specialty and past interaction sentiment.
  5. schedule_follow_up      - create/attach a follow-up action + reminder to an
                               interaction.
"""
import json
from typing import List, Optional

from langchain_core.tools import tool
from sqlalchemy.orm import Session

from app import models
from app.agent.llm import get_llm

# Static demo catalogue, would be a DB table / DAM integration in production.
MATERIAL_CATALOGUE = {
    "cardiology": ["CardioX Efficacy Deck", "CardioX Dosage Card"],
    "oncology": ["OncoCare Trial Results Brochure", "OncoCare Patient Guide"],
    "general": ["Company Overview Deck", "General Formulary Sheet"],
}


def _extraction_prompt(raw_note: str) -> str:
    return f"""You are a life-sciences CRM assistant. Extract structured fields
from the field rep's note below. Return ONLY valid JSON (no markdown fences)
with keys: topics_discussed, sentiment (positive|neutral|negative),
outcomes, follow_up_actions, materials_shared (array of strings),
samples_distributed (array of strings).

Note: \"\"\"{raw_note}\"\"\"
"""


def make_tools(db: Session):
    """Factory that binds tools to a request-scoped DB session."""

    @tool
    def log_interaction(hcp_name: str, raw_note: str, interaction_type: str = "Meeting") -> str:
        """Log a new HCP interaction from a free-text note. Uses the LLM to
        summarize the note and extract topics, sentiment, outcomes,
        follow-up actions, and materials/samples mentioned. Creates the HCP
        record if it doesn't already exist."""
        hcp = db.query(models.HCP).filter(models.HCP.name.ilike(hcp_name)).first()
        if not hcp:
            hcp = models.HCP(name=hcp_name)
            db.add(hcp)
            db.commit()
            db.refresh(hcp)

        llm = get_llm()
        extraction = llm.invoke(_extraction_prompt(raw_note))
        try:
            data = json.loads(extraction.content)
        except Exception:
            data = {
                "topics_discussed": raw_note,
                "sentiment": "neutral",
                "outcomes": "",
                "follow_up_actions": "",
                "materials_shared": [],
                "samples_distributed": [],
            }

        interaction = models.Interaction(
            hcp_id=hcp.id,
            interaction_type=interaction_type,
            topics_discussed=data.get("topics_discussed"),
            sentiment=data.get("sentiment", "neutral"),
            outcomes=data.get("outcomes"),
            follow_up_actions=data.get("follow_up_actions"),
            materials_shared=data.get("materials_shared", []),
            samples_distributed=data.get("samples_distributed", []),
            raw_note=raw_note,
            created_via="chat",
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "status": "logged",
            "interaction_id": interaction.id,
            "hcp": hcp.name,
            "summary": data,
        })

    @tool
    def edit_interaction(interaction_id: str, updates_json: str) -> str:
        """Edit an existing interaction. `updates_json` should be a JSON object
        with any of: topics_discussed, sentiment, outcomes, follow_up_actions,
        materials_shared, samples_distributed, interaction_type."""
        interaction = db.query(models.Interaction).filter(
            models.Interaction.id == interaction_id
        ).first()
        if not interaction:
            return json.dumps({"status": "error", "message": "Interaction not found"})

        try:
            updates = json.loads(updates_json)
        except Exception:
            return json.dumps({"status": "error", "message": "updates_json must be valid JSON"})

        for field, value in updates.items():
            if hasattr(interaction, field):
                setattr(interaction, field, value)

        db.commit()
        db.refresh(interaction)
        return json.dumps({"status": "updated", "interaction_id": interaction.id})

    @tool
    def search_hcp_history(hcp_name: str, limit: int = 5) -> str:
        """Retrieve the most recent past interactions logged for a given HCP,
        useful for prepping before a visit or answering 'what did we last
        discuss with Dr. X'."""
        hcp = db.query(models.HCP).filter(models.HCP.name.ilike(hcp_name)).first()
        if not hcp:
            return json.dumps({"status": "not_found", "hcp_name": hcp_name})

        interactions = (
            db.query(models.Interaction)
            .filter(models.Interaction.hcp_id == hcp.id)
            .order_by(models.Interaction.date.desc())
            .limit(limit)
            .all()
        )
        return json.dumps({
            "hcp": hcp.name,
            "interactions": [
                {
                    "id": i.id,
                    "date": str(i.date),
                    "topics_discussed": i.topics_discussed,
                    "sentiment": i.sentiment,
                    "outcomes": i.outcomes,
                }
                for i in interactions
            ],
        })

    @tool
    def recommend_materials(specialty: str, sentiment: Optional[str] = "neutral") -> str:
        """Recommend which brochures/samples a rep should bring to a visit,
        based on the HCP's specialty and the sentiment from the last
        interaction."""
        key = specialty.lower().strip() if specialty else "general"
        materials = MATERIAL_CATALOGUE.get(key, MATERIAL_CATALOGUE["general"])
        note = ""
        if sentiment == "negative":
            note = "Prior sentiment was negative - lead with clinical efficacy data, not promotional material."
        return json.dumps({"specialty": key, "recommended_materials": materials, "note": note})

    @tool
    def schedule_follow_up(interaction_id: str, follow_up_note: str, due_in_days: int = 7) -> str:
        """Attach/schedule a follow-up action to an existing interaction,
        e.g. 'send updated dosage chart' due in N days."""
        interaction = db.query(models.Interaction).filter(
            models.Interaction.id == interaction_id
        ).first()
        if not interaction:
            return json.dumps({"status": "error", "message": "Interaction not found"})

        existing = interaction.follow_up_actions or ""
        interaction.follow_up_actions = (
            f"{existing}\n- [{due_in_days}d] {follow_up_note}".strip()
        )
        db.commit()
        return json.dumps({"status": "scheduled", "interaction_id": interaction.id, "due_in_days": due_in_days})

    return [
        log_interaction,
        edit_interaction,
        search_hcp_history,
        recommend_materials,
        schedule_follow_up,
    ]
