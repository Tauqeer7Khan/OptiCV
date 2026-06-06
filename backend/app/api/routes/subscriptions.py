from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel

router = APIRouter()

class SubscriptionCheckout(BaseModel):
    user_id: str
    plan_tier: str # 'pro', 'premium'

@router.post("/create-checkout-session")
async def create_checkout_session(request: SubscriptionCheckout):
    """
    Creates a Stripe Checkout session URL for the user to upgrade.
    """
    # In production: stripe.checkout.Session.create(...)
    mock_url = f"https://checkout.stripe.com/pay/cs_mock_{request.plan_tier}"
    return {"url": mock_url}

@router.post("/webhook")
async def stripe_webhook(request: Request):
    """
    Receives Stripe Webhook events (e.g., checkout.session.completed, invoice.paid)
    Updates the 'subscriptions' table and invalidates Redis cache for user tier.
    """
    payload = await request.body()
    # In production: event = stripe.Webhook.construct_event(payload, sig_header, STRIPE_WEBHOOK_SECRET)
    
    return {"status": "success"}

@router.get("/status/{user_id}")
async def get_subscription_status(user_id: str):
    """
    Returns the current subscription tier of the user. Used by frontend feature flags.
    """
    # Fetch from Postgres -> Redis cache
    return {
        "user_id": user_id,
        "plan_tier": "pro",
        "limits": {
            "resumes_remaining": 8,
            "analyses_remaining": "unlimited"
        }
    }
