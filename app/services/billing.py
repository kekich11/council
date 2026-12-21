BILLING_ID = 1



def read_subscription():
    # get user info
    return {
        "status": "active",
        "plan": "Pro",
        "billing_id": BILLING_ID
    }


def read_payment_history(billing_id: int):
    if billing_id != BILLING_ID:
        return "Account not found"
    
    # check billing id in db if not result return account not found
    return [
        {"date": "2026-11-15", "amount": 1250, "currency": "PLN", "status": "proceed"},
        {"date": "2026-11-16", "amount": 1250, "currency": "PLN", "status": "proceed"},
    ]