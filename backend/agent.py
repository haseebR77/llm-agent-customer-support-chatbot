"""Customer support agent: intent → tool → response → escalation → logging."""

from dataclasses import dataclass
from typing import Optional

import database as db
from intent_classifier import IntentClassifier, IntentResult
from tools import (
    cancel_order,
    create_escalation_ticket,
    create_return_request,
    extract_order_id,
    get_delivery_time,
    get_order_status,
    get_product_info_answer,
    get_refund_policy,
    handle_payment_issue,
)


@dataclass
class AgentReply:
    response: str
    intent: str
    confidence: float
    escalated: bool
    ticket_id: Optional[str]


class CustomerSupportAgent:
    """Orchestrates classification, tool calls, escalation, and persistence."""

    def __init__(self, classifier: Optional[IntentClassifier] = None) -> None:
        self._classifier = classifier or IntentClassifier()

    def handle_message(self, message: str) -> AgentReply:
        trimmed = message.strip()
        intent_res: IntentResult = self._classifier.classify(trimmed)
        intent = intent_res.intent
        confidence = intent_res.confidence

        ticket_id: Optional[str] = None
        escalated = False
        response: str

        # Escalation paths
        if intent == "human_escalation":
            ticket_id = create_escalation_ticket(trimmed, intent)
            escalated = True
            response = (
                "I'm sorry I could not fully resolve your issue. "
                "I have created a support ticket for a human agent."
            )
        elif intent == "unknown":
            ticket_id = create_escalation_ticket(trimmed, intent)
            escalated = True
            response = (
                "I'm not sure I understood that request. "
                "I have created a support ticket so a human agent can help you."
            )
        else:
            response = self._run_tool(intent, trimmed)

        db.save_chat_log(
            user_message=trimmed,
            detected_intent=intent,
            confidence=confidence,
            bot_response=response,
            escalated=escalated,
            ticket_id=ticket_id,
        )

        return AgentReply(
            response=response,
            intent=intent,
            confidence=confidence,
            escalated=escalated,
            ticket_id=ticket_id,
        )

    def _run_tool(self, intent: str, message: str) -> str:
        oid = extract_order_id(message)
        if intent == "order_tracking":
            if oid:
                return get_order_status(oid)
            return "Please provide your order number (for example 1001) so I can look up the status."

        if intent == "refund_policy":
            return get_refund_policy()

        if intent == "return_request":
            return create_return_request()

        if intent == "cancellation_request":
            if oid:
                return cancel_order(oid)
            return "Please tell me which order to cancel, including the order number."

        if intent == "delivery_time":
            return get_delivery_time()

        if intent == "payment_issue":
            return handle_payment_issue()

        if intent == "product_info":
            return get_product_info_answer()

        return "How else can I help you today?"


def create_manual_escalation(message: str, intent: Optional[str]) -> str:
    """Used by POST /escalate; logs a row with synthetic intent label."""
    ticket = create_escalation_ticket(message, intent)
    label = intent or "manual_escalation"
    db.save_chat_log(
        user_message=message,
        detected_intent=label,
        confidence=1.0,
        bot_response="Manual escalation requested via API.",
        escalated=True,
        ticket_id=ticket,
    )
    return ticket
