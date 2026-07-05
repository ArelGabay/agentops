from sqlalchemy.orm import Session, selectinload

from app.models import Agent

# This repository handles database reads for agent records.

def get_agent_by_id(db: Session, agent_id: str) -> Agent | None:
    return db.query(Agent).filter(Agent.id == agent_id).first()


def list_agents_with_traces(db: Session) -> list[Agent]:
    return (
        db.query(Agent)
        .options(selectinload(Agent.traces))
        .order_by(Agent.name.asc(), Agent.id.asc())
        .all()
    )
