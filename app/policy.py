def decide(days_since_delivery, paid_cents, already_refunded_cents, reason, unused):
    """
    Decides the action based on order details and business rules.
    All money movements require human approval.
    """
    rules = []
    action = "hand_to_person"
    amount_cents = 0

    # Routine non-monetary requests
    if reason in ["skip", "pause", "swap", "address_change"]:
        action = f"process_{reason}"
        rules.append("approval_limit")
    
    # Monetary requests always require approval
    elif reason in ["cancel", "missing_item", "spoiled_item"]:
        action = "request_approval"
        rules.append("approval_limit")
    
    # Default fallback for unknown or complex cases
    else:
        action = "hand_to_person"
        rules.append("people_only")

    return {
        "action": action,
        "amount_cents": amount_cents,
        "rules": rules
    }