"""Reusable business actions and sample ecommerce data."""

import json
import re
import uuid
from pathlib import Path
from typing import Any, Optional

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_FAQ_PATH = _PROJECT_ROOT / "data" / "faq_dataset.json"

# Sample order store (order_id -> status info)
_ORDERS: dict[str, dict[str, str]] = {
    "1001": {
        "status": "shipped",
        "detail": "Your order 1001 is currently shipped and expected to arrive in 2 days.",
    },
    "1002": {
        "status": "processing",
        "detail": "Your order 1002 is processing and is expected to dispatch tomorrow.",
    },
    "1003": {
        "status": "delivered",
        "detail": "Your order 1003 has been delivered. Thank you for shopping with us.",
    },
    "1004": {
        "status": "cancelled",
        "detail": "Your order 1004 has been cancelled.",
    },
}


def _load_faq() -> list[dict[str, Any]]:
    if not _FAQ_PATH.exists():
        return []
    with open(_FAQ_PATH, encoding="utf-8") as f:
        return json.load(f)


def extract_order_id(message: str) -> Optional[str]:
    """Extract a known sample order id (1001–1004) from free text."""
    for oid in _ORDERS:
        if re.search(rf"\b{re.escape(oid)}\b", message):
            return oid
    return None


def get_order_status(order_id: str) -> str:
    if order_id not in _ORDERS:
        return (
            f"I could not find order {order_id} in our system. "
            "Please check the order number or contact support."
        )
    return _ORDERS[order_id]["detail"]


def get_refund_policy() -> str:
    for item in _load_faq():
        if item.get("category") == "refund_policy":
            return item.get("answer", _default_refund_text())
    return _default_refund_text()


def _default_refund_text() -> str:
    return (
        "We offer refunds within 30 days of delivery for unused items in original packaging. "
        "Processing takes 5–7 business days after we receive your return."
    )


def create_return_request() -> str:
    return (
        "I have started a return request for you. You will receive an email with a prepaid "
        "return label and instructions within 24 hours."
    )


def cancel_order(order_id: str) -> str:
    if order_id not in _ORDERS:
        return (
            f"I could not find order {order_id} to cancel. "
            "Double-check your order number or ask a human agent for help."
        )
    if _ORDERS[order_id]["status"] == "cancelled":
        return f"Order {order_id} is already cancelled."
    if _ORDERS[order_id]["status"] == "delivered":
        return (
            f"Order {order_id} is already delivered. "
            "You may still be able to return it under our return policy instead of cancelling."
        )
    if _ORDERS[order_id]["status"] == "shipped":
        return (
            f"Order {order_id} has already shipped. "
            "Please refuse delivery or use the return process once it arrives."
        )
    return f"Order {order_id} has been cancelled successfully. You will receive a confirmation email shortly."


def get_delivery_time() -> str:
    for item in _load_faq():
        if item.get("category") == "delivery_time":
            return item.get("answer", _default_delivery_text())
    return _default_delivery_text()


def _default_delivery_text() -> str:
    return (
        "Standard delivery is 3–5 business days after dispatch. Express options (1–2 days) are available at checkout."
    )


def handle_payment_issue() -> str:
    for item in _load_faq():
        if item.get("category") == "payment_issues":
            return item.get("answer", _default_payment_text())
    return _default_payment_text()


def _default_payment_text() -> str:
    return (
        "If your payment failed, check your card details, billing address, and available balance. "
        "Try another payment method or contact your bank. If it still fails, we can escalate to billing support."
    )


def get_product_info_answer() -> str:
    for item in _load_faq():
        if item.get("category") == "product_information":
            return item.get("answer", _default_product_text())
    return _default_product_text()


def _default_product_text() -> str:
    return (
        "Product pages list materials, sizes, care instructions, and warranty. "
        "Tell me a product name or SKU if you need something more specific."
    )


def create_escalation_ticket(message: str, intent: Optional[str] = None) -> str:
    """Create a synthetic ticket id for human follow-up."""
    suffix = uuid.uuid4().hex[:8].upper()
    return f"TICKET-{suffix}"
