def decide(customer_id, is_office_customer, request_type, delivery_day, days_until_delivery, hours_until_cutoff, is_after_cutoff, item_issue, has_photo, meal_price_cents, allergen_conflict, requested_amount_cents):
    rules = []
    action = "process"
    amount_cents = 0

    if is_office_customer:
        rules.append("R1")
        return {"action": "pending_approval", "amount_cents": 0, "rules": rules}

    if allergen_conflict and request_type == "swap":
        rules.append("R5")
        return {"action": "refuse_swap", "amount_cents": 0, "rules": rules}

    if is_after_cutoff and request_type in ["skip", "pause", "swap"]:
        rules.append("R2")
        return {"action": "apply_following_week", "amount_cents": 0, "rules": rules}

    if item_issue == "missing":
        amount_cents = meal_price_cents
        action = "refund_card"
        rules.append("R3")
    elif item_issue == "spoiled":
        if not has_photo:
            return {"action": "request_photo", "amount_cents": 0, "rules": ["R4"]}
        amount_cents = meal_price_cents
        action = "store_credit"
        rules.append("R4")
    elif request_type == "refund":
        amount_cents = requested_amount_cents
        action = "refund_card"

    if amount_cents >= 30000:
        rules.append("R6")
        return {"action": "pending_approval", "amount_cents": amount_cents, "rules": rules}

    return {"action": action, "amount_cents": amount_cents, "rules": rules}