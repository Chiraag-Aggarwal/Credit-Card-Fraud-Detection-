"""Pure conversions at the database/API and model/API boundaries.

Keep these helpers independent of requests and storage so every transaction
endpoint uses the same public shape and rejects malformed model responses.
"""

from datetime import timezone
import math


def serialize_transaction(item: dict) -> dict:
    """Expose only contract fields; internal features and account IDs stay private."""
    return {
        "id": str(item.get("_id", item.get("id"))),
        "createdAt": (
            item["createdAt"]
            .astimezone(timezone.utc)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z")
        ),
        "displayAmount": float(item["displayAmount"]),
        "currency": item["currency"],
        "source": item["source"],
        "fraudProbability": item.get("fraudProbability"),
        "riskLabel": item.get("riskLabel", "UNSCORED"),
        "isFlagged": bool(item.get("isFlagged", False)),
        "scoringStatus": item.get("scoringStatus", "pending_review"),
        "scoringReason": item.get("scoringReason"),
        "paymentMode": item.get("paymentMode"),
        "modelVersion": item.get("modelVersion", ""),
        "reviewDecision": item.get("reviewDecision"),
        "stripePaymentIntentId": item.get("stripePaymentIntentId"),
        "razorpayPaymentId": item.get("razorpayPaymentId"),
    }


def validate_prediction(result: dict) -> dict:
    """Reject invalid scores before they become saved or displayed predictions."""
    if not isinstance(result, dict):
        raise RuntimeError("The ML service returned an invalid score.")
    probability = result.get("fraud_probability")
    threshold = result.get("threshold")
    if (
        # bool is a subclass of int, but True/False are not valid numeric scores.
        type(probability) not in (int, float)
        or not math.isfinite(probability)
        or not 0 <= probability <= 1
        or result.get("risk_label") not in {"LOW", "MEDIUM", "HIGH"}
        or not isinstance(result.get("is_fraud"), bool)
        or type(threshold) not in (int, float)
        or not math.isfinite(threshold)
        or not 0 <= threshold <= 1
        or not isinstance(result.get("model_version"), str)
    ):
        raise RuntimeError("The ML service returned an invalid score.")
    return result
