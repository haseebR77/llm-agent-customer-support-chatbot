"""Lightweight keyword and rule-based intent detection with confidence scores."""

import re
from dataclasses import dataclass
from typing import Optional

from tools import extract_order_id


@dataclass
class IntentResult:
    intent: str
    confidence: float


class IntentClassifier:
    """
    Scores each intent using keyword groups and a few simple rules.
    Higher overlap with strong phrases yields higher confidence (capped below 1.0).
    """

    # Phrases are checked as substrings in lowercased text.
    _KEYWORDS: dict[str, list[str]] = {
        "human_escalation": [
            "talk to a human",
            "human agent",
            "real person",
            "speak to someone",
            "customer service representative",
            "live agent",
            "talk to someone",
            "human support",
            "not a bot",
            "not solving my problem",
            "this is not solving",
            "still not working",
            "need a real person",
        ],
        "order_tracking": [
            "where is my order",
            "track my order",
            "order status",
            "shipping status",
            "has my order shipped",
            "when will my package",
            "track order",
            "order number",
            "wheres my order",
            "where's my order",
        ],
        "refund_policy": [
            "refund policy",
            "get a refund",
            "money back",
            "refund eligibility",
            "how do refunds work",
            "full refund",
        ],
        "return_request": [
            "return my",
            "want to return",
            "start a return",
            "return label",
            "send it back",
            "return an item",
            "return the product",
            "exchange my",
        ],
        "cancellation_request": [
            "cancel my order",
            "cancel order",
            "cancellation",
            "void my order",
            "stop my order",
        ],
        "delivery_time": [
            "how long does delivery",
            "delivery time",
            "shipping time",
            "when will it arrive",
            "how many days",
            "estimated delivery",
            "how soon will",
        ],
        "payment_issue": [
            "payment failed",
            "card declined",
            "charge failed",
            "payment error",
            "cannot pay",
            "billing issue",
            "transaction failed",
        ],
        "product_info": [
            "product details",
            "tell me about the product",
            "is this product",
            "material",
            "dimensions",
            "warranty on",
            "sku",
            "size chart",
        ],
    }

    def classify(self, message: str) -> IntentResult:
        text = message.lower().strip()
        if not text:
            return IntentResult("unknown", 0.2)

        scores: dict[str, float] = {}

        for intent, phrases in self._KEYWORDS.items():
            hits = sum(1 for p in phrases if p in text)
            if hits:
                # Base + incremental confidence per extra keyword hit
                scores[intent] = min(0.96, 0.62 + 0.12 * hits)

        # Strong cues: explicit human request words (short list)
        if re.search(r"\b(human|agent|representative|manager)\b", text) and re.search(
            r"\b(talk|speak|connect)\b", text
        ):
            scores["human_escalation"] = max(scores.get("human_escalation", 0), 0.9)

        oid = extract_order_id(message)
        # Cancellation with an order id should win over generic order tracking
        if oid and "cancel" in text:
            scores["cancellation_request"] = max(scores.get("cancellation_request", 0), 0.96)
        elif oid and re.search(
            r"\b(order|track|package|shipment|shipping|delivered|where)\b", text
        ):
            scores["order_tracking"] = max(scores.get("order_tracking", 0), 0.91)

        if not scores:
            return IntentResult("unknown", 0.35)

        best_intent = max(scores, key=scores.get)
        return IntentResult(best_intent, round(scores[best_intent], 2))
