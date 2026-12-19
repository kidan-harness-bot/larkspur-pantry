def decide(
    customer_id: str,
    order_id: str,
    request_type: str,
    item_price_cents: int = 0,
    has_photo: bool = False,
    refund_amount_cents: int = 0,
    allergen_conflict: bool = False,
    is_office_customer: bool = False,
) -> dict:
    is_office = is_office_customer or (customer_id is not None and customer_id.startswith("office-"))
    amt = item_price_cents if item_price_cents > 0 else refund_amount_cents

    # R3: Office customers require approval in #office-orders
    if is_office:
        return {
            "action": "require_approval",
            "amount_cents": amt,
            "rules": ["R3"],
            "reply": "We have submitted your request to Tomas for approval in #office-orders. The Larkspur Pantry team",
        }

    # R5: Swap into a meal containing an allergen
    if request_type == "swap" and allergen_conflict:
        return {
            "action": "refuse",
            "amount_cents": 0,
            "rules": ["R5"],
            "reply": "We cannot swap to this meal as it contains an allergen declared on your subscription. The Larkspur Pantry team",
        }

    # R4: Refunds of €300.00 or more need approval in #accounts
    is_refund_request = (
        request_type == "missing_item"
        or (request_type == "spoiled_item" and has_photo)
        or refund_amount_cents >= 30000
    )
    if is_refund_request and amt >= 30000:
        return {
            "action": "require_approval",
            "amount_cents": amt,
            "rules": ["R4"],
            "reply": "Your refund request requires approval from our accounts team before we can process it. The Larkspur Pantry team",
        }

    # R2: Spoiled items get store credit with photo, require photo without
    if request_type == "spoiled_item":
        if has_photo:
            formatted_amount = f"{amt / 100:.2f}"
            return {
                "action": "store_credit",
                "amount_cents": amt,
                "rules": ["R2"],
                "reply": f"We have issued {formatted_amount} store credit to your account for the spoiled meal. The Larkspur Pantry team",
            }
        else:
            return {
                "action": "require_photo",
                "amount_cents": 0,
                "rules": ["R2"],
                "reply": "Could you please send a photo of the spoiled item so we can issue your store credit? The Larkspur Pantry team",
            }

    # R1: Missing items refunded to card
    if request_type == "missing_item":
        formatted_amount = f"{amt / 100:.2f}"
        return {
            "action": "refund_card",
            "amount_cents": amt,
            "rules": ["R1"],
            "reply": f"We have refunded {formatted_amount} to your card for the missing meal. The Larkspur Pantry team",
        }

    # Standard execution for other valid subscription request types
    if request_type in ("skip", "pause", "cancel", "address_change", "swap"):
        readable_req = request_type.replace("_", " ")
        return {
            "action": "execute",
            "amount_cents": 0,
            "rules": [],
            "reply": f"Your request for {readable_req} has been processed. The Larkspur Pantry team",
        }

    # Fallback for unknown requests
    return {
        "action": "hand_over",
        "amount_cents": 0,
        "rules": [],
        "reply": "Your request has been forwarded to our customer care team. The Larkspur Pantry team",
    }
