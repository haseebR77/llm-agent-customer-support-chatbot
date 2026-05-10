"""Pydantic request and response models for the customer support API."""

from typing import Optional

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message to the chatbot")


class AskResponse(BaseModel):
    response: str
    intent: str
    confidence: float
    escalated: bool
    ticket_id: Optional[str] = None


class EscalationRequest(BaseModel):
    message: str = Field(..., min_length=1)
    intent: Optional[str] = None


class EscalationResponse(BaseModel):
    ticket_id: str
    message: str = "Escalation ticket created successfully."


class HealthResponse(BaseModel):
    status: str
    service: str
