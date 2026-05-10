"""FastAPI application: customer support chatbot API."""

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import database as db
from agent import CustomerSupportAgent, create_manual_escalation
from schemas import (
    AskRequest,
    AskResponse,
    EscalationRequest,
    EscalationResponse,
    HealthResponse,
)

agent = CustomerSupportAgent()


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="Customer Support Agent", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="customer_support_chatbot")


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest) -> AskResponse:
    try:
        reply = agent.handle_message(body.message)
        return AskResponse(
            response=reply.response,
            intent=reply.intent,
            confidence=reply.confidence,
            escalated=reply.escalated,
            ticket_id=reply.ticket_id,
        )
    except Exception as exc:  # pragma: no cover - defensive
        raise HTTPException(status_code=500, detail="Something went wrong. Please try again.") from exc


@app.post("/escalate", response_model=EscalationResponse)
def escalate(body: EscalationRequest) -> EscalationResponse:
    try:
        ticket_id = create_manual_escalation(body.message, body.intent)
        return EscalationResponse(ticket_id=ticket_id)
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail="Could not create escalation ticket.") from exc


@app.get("/logs")
def logs() -> dict[str, Any]:
    try:
        rows = db.get_all_logs()
        return {"count": len(rows), "logs": rows}
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail="Could not read logs.") from exc
