"""Stripe billing service for subscription management.

This module handles:
- Customer creation and management
- Subscription creation and updates
- Checkout sessions for upgrades
- Webhook event processing
- Invoice management
"""

from datetime import datetime, timezone
from typing import Optional
import logging

import stripe

from instagrants.config import get_settings
from instagrants.db.client import get_admin_client

logger = logging.getLogger(__name__)


class StripeService:
    """Service for Stripe billing operations."""

    def __init__(self):
        self.settings = get_settings()
        self._client = None

        # Configure Stripe
        if self.settings.stripe_secret_key:
            stripe.api_key = self.settings.stripe_secret_key

    @property
    def client(self):
        """Get Supabase client (lazy initialization)."""
        if self._client is None:
            self._client = get_admin_client()
        return self._client

    @property
    def is_configured(self) -> bool:
        """Check if Stripe is configured."""
        return bool(self.settings.stripe_secret_key)

    # =========================================================================
    # CUSTOMER MANAGEMENT
    # =========================================================================

    async def create_customer(
        self,
        organization_id: str,
        email: str,
        name: str,
        metadata: Optional[dict] = None,
    ) -> Optional[str]:
        """Create a Stripe customer for an organization.

        Returns the Stripe customer ID.
        """
        if not self.is_configured:
            logger.warning("Stripe not configured, skipping customer creation")
            return None

        try:
            customer = stripe.Customer.create(
                email=email,
                name=name,
                metadata={
                    "organization_id": organization_id,
                    **(metadata or {}),
                },
            )

            # Update subscription with customer ID
            self.client.table("organization_subscriptions").update({
                "stripe_customer_id": customer.id,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("organization_id", organization_id).execute()

            return customer.id

        except stripe.StripeError as e:
            logger.error(f"Stripe customer creation failed: {e}")
            return None

    async def get_or_create_customer(
        self,
        organization_id: str,
        email: str,
        name: str,
    ) -> Optional[str]:
        """Get existing Stripe customer or create new one."""
        # Check if customer exists
        sub = self.client.table("organization_subscriptions").select(
            "stripe_customer_id"
        ).eq("organization_id", organization_id).execute()

        if sub.data and sub.data[0].get("stripe_customer_id"):
            return sub.data[0]["stripe_customer_id"]

        return await self.create_customer(organization_id, email, name)

    # =========================================================================
    # CHECKOUT SESSIONS
    # =========================================================================

    async def create_checkout_session(
        self,
        organization_id: str,
        plan_name: str,
        billing_cycle: str = "monthly",
        success_url: str = "",
        cancel_url: str = "",
        customer_email: Optional[str] = None,
    ) -> Optional[dict]:
        """Create a Stripe Checkout session for subscription upgrade.

        Args:
            organization_id: Organization UUID
            plan_name: Plan to subscribe to (essentials, professional)
            billing_cycle: "monthly" or "yearly"
            success_url: URL to redirect on success
            cancel_url: URL to redirect on cancel
            customer_email: Pre-fill email in checkout

        Returns:
            Dict with checkout session URL and ID
        """
        if not self.is_configured:
            logger.warning("Stripe not configured")
            return None

        # Get plan details
        plan = self.client.table("subscription_plans").select("*").eq(
            "name", plan_name
        ).execute()

        if not plan.data:
            raise ValueError(f"Plan not found: {plan_name}")

        plan_data = plan.data[0]

        # Get price ID based on billing cycle
        price_id = (
            plan_data.get("stripe_price_id_yearly")
            if billing_cycle == "yearly"
            else plan_data.get("stripe_price_id_monthly")
        )

        if not price_id:
            raise ValueError(f"No Stripe price configured for {plan_name} ({billing_cycle})")

        # Get or create customer
        sub = self.client.table("organization_subscriptions").select(
            "stripe_customer_id"
        ).eq("organization_id", organization_id).execute()

        customer_id = sub.data[0].get("stripe_customer_id") if sub.data else None

        try:
            session_params = {
                "mode": "subscription",
                "line_items": [{
                    "price": price_id,
                    "quantity": 1,
                }],
                "success_url": success_url or f"{self.settings.next_public_app_url}/settings/billing?success=true",
                "cancel_url": cancel_url or f"{self.settings.next_public_app_url}/settings/billing?canceled=true",
                "metadata": {
                    "organization_id": organization_id,
                    "plan_name": plan_name,
                },
                "subscription_data": {
                    "metadata": {
                        "organization_id": organization_id,
                    },
                },
            }

            if customer_id:
                session_params["customer"] = customer_id
            elif customer_email:
                session_params["customer_email"] = customer_email

            session = stripe.checkout.Session.create(**session_params)

            return {
                "session_id": session.id,
                "url": session.url,
            }

        except stripe.StripeError as e:
            logger.error(f"Checkout session creation failed: {e}")
            raise RuntimeError(f"Failed to create checkout session: {str(e)}")

    async def create_portal_session(
        self,
        organization_id: str,
        return_url: Optional[str] = None,
    ) -> Optional[dict]:
        """Create a Stripe Customer Portal session for managing subscription.

        Allows customers to:
        - View billing history
        - Update payment methods
        - Cancel subscription
        - View invoices
        """
        if not self.is_configured:
            return None

        # Get customer ID
        sub = self.client.table("organization_subscriptions").select(
            "stripe_customer_id"
        ).eq("organization_id", organization_id).execute()

        if not sub.data or not sub.data[0].get("stripe_customer_id"):
            raise ValueError("No Stripe customer found for organization")

        customer_id = sub.data[0]["stripe_customer_id"]

        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=return_url or f"{self.settings.next_public_app_url}/settings/billing",
            )

            return {
                "url": session.url,
            }

        except stripe.StripeError as e:
            logger.error(f"Portal session creation failed: {e}")
            raise RuntimeError(f"Failed to create portal session: {str(e)}")

    # =========================================================================
    # WEBHOOK HANDLING
    # =========================================================================

    async def handle_webhook(self, payload: bytes, signature: str) -> dict:
        """Handle Stripe webhook events.

        Args:
            payload: Raw request body
            signature: Stripe-Signature header

        Returns:
            Dict with event type and handling result
        """
        if not self.is_configured:
            return {"error": "Stripe not configured"}

        try:
            event = stripe.Webhook.construct_event(
                payload,
                signature,
                self.settings.stripe_webhook_secret,
            )
        except stripe.SignatureVerificationError:
            return {"error": "Invalid signature"}
        except ValueError:
            return {"error": "Invalid payload"}

        # Handle event types
        event_type = event["type"]
        data = event["data"]["object"]

        handlers = {
            "checkout.session.completed": self._handle_checkout_completed,
            "customer.subscription.created": self._handle_subscription_created,
            "customer.subscription.updated": self._handle_subscription_updated,
            "customer.subscription.deleted": self._handle_subscription_deleted,
            "invoice.paid": self._handle_invoice_paid,
            "invoice.payment_failed": self._handle_invoice_payment_failed,
        }

        handler = handlers.get(event_type)
        if handler:
            await handler(data)
            return {"event_type": event_type, "handled": True}

        return {"event_type": event_type, "handled": False}

    async def _handle_checkout_completed(self, session: dict):
        """Handle successful checkout session."""
        organization_id = session.get("metadata", {}).get("organization_id")
        subscription_id = session.get("subscription")
        customer_id = session.get("customer")

        if not organization_id:
            logger.error("Checkout completed without organization_id")
            return

        # Update subscription with Stripe IDs
        self.client.table("organization_subscriptions").update({
            "stripe_subscription_id": subscription_id,
            "stripe_customer_id": customer_id,
            "status": "active",
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }).eq("organization_id", organization_id).execute()

    async def _handle_subscription_created(self, subscription: dict):
        """Handle new subscription creation."""
        organization_id = subscription.get("metadata", {}).get("organization_id")
        if not organization_id:
            return

        # Get plan from price
        price_id = subscription["items"]["data"][0]["price"]["id"]
        plan = self.client.table("subscription_plans").select("id, name").or_(
            f"stripe_price_id_monthly.eq.{price_id},stripe_price_id_yearly.eq.{price_id}"
        ).execute()

        if plan.data:
            plan_id = plan.data[0]["id"]

            # Update subscription
            self.client.table("organization_subscriptions").update({
                "plan_id": plan_id,
                "stripe_subscription_id": subscription["id"],
                "status": "active",
                "billing_cycle": "yearly" if "year" in subscription["items"]["data"][0]["price"].get("recurring", {}).get("interval", "") else "monthly",
                "current_period_start": datetime.fromtimestamp(subscription["current_period_start"], tz=timezone.utc).isoformat(),
                "current_period_end": datetime.fromtimestamp(subscription["current_period_end"], tz=timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("organization_id", organization_id).execute()

    async def _handle_subscription_updated(self, subscription: dict):
        """Handle subscription update (plan change, renewal, etc)."""
        stripe_sub_id = subscription["id"]

        # Find subscription by Stripe ID
        sub = self.client.table("organization_subscriptions").select(
            "id, organization_id"
        ).eq("stripe_subscription_id", stripe_sub_id).execute()

        if not sub.data:
            return

        org_id = sub.data[0]["organization_id"]

        # Map Stripe status to our status
        status_map = {
            "active": "active",
            "past_due": "past_due",
            "canceled": "canceled",
            "trialing": "trialing",
            "paused": "paused",
            "unpaid": "past_due",
        }

        # Get plan from price
        price_id = subscription["items"]["data"][0]["price"]["id"]
        plan = self.client.table("subscription_plans").select("id").or_(
            f"stripe_price_id_monthly.eq.{price_id},stripe_price_id_yearly.eq.{price_id}"
        ).execute()

        update_data = {
            "status": status_map.get(subscription["status"], "active"),
            "current_period_start": datetime.fromtimestamp(subscription["current_period_start"], tz=timezone.utc).isoformat(),
            "current_period_end": datetime.fromtimestamp(subscription["current_period_end"], tz=timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

        if plan.data:
            update_data["plan_id"] = plan.data[0]["id"]

        if subscription.get("cancel_at_period_end"):
            update_data["canceled_at"] = datetime.now(timezone.utc).isoformat()

        self.client.table("organization_subscriptions").update(
            update_data
        ).eq("organization_id", org_id).execute()

    async def _handle_subscription_deleted(self, subscription: dict):
        """Handle subscription cancellation."""
        stripe_sub_id = subscription["id"]

        # Find and update subscription
        sub = self.client.table("organization_subscriptions").select(
            "id, organization_id"
        ).eq("stripe_subscription_id", stripe_sub_id).execute()

        if not sub.data:
            return

        # Downgrade to free plan
        free_plan = self.client.table("subscription_plans").select("id").eq(
            "name", "free"
        ).execute()

        if free_plan.data:
            self.client.table("organization_subscriptions").update({
                "plan_id": free_plan.data[0]["id"],
                "status": "active",
                "stripe_subscription_id": None,
                "canceled_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("id", sub.data[0]["id"]).execute()

    async def _handle_invoice_paid(self, invoice: dict):
        """Handle successful invoice payment."""
        customer_id = invoice["customer"]

        # Find organization
        sub = self.client.table("organization_subscriptions").select(
            "id, organization_id"
        ).eq("stripe_customer_id", customer_id).execute()

        if not sub.data:
            return

        org_id = sub.data[0]["organization_id"]

        # Store invoice record
        self.client.table("billing_invoices").insert({
            "organization_id": org_id,
            "subscription_id": sub.data[0]["id"],
            "invoice_number": invoice.get("number"),
            "amount_cents": invoice.get("amount_paid", 0),
            "currency": invoice.get("currency", "usd").upper(),
            "status": "paid",
            "period_start": datetime.fromtimestamp(invoice["period_start"], tz=timezone.utc).date().isoformat() if invoice.get("period_start") else None,
            "period_end": datetime.fromtimestamp(invoice["period_end"], tz=timezone.utc).date().isoformat() if invoice.get("period_end") else None,
            "stripe_invoice_id": invoice["id"],
            "stripe_payment_intent_id": invoice.get("payment_intent"),
            "invoice_pdf_url": invoice.get("invoice_pdf"),
            "paid_at": datetime.now(timezone.utc).isoformat(),
        }).execute()

    async def _handle_invoice_payment_failed(self, invoice: dict):
        """Handle failed invoice payment."""
        customer_id = invoice["customer"]

        # Find and update subscription status
        sub = self.client.table("organization_subscriptions").select(
            "id"
        ).eq("stripe_customer_id", customer_id).execute()

        if sub.data:
            self.client.table("organization_subscriptions").update({
                "status": "past_due",
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("id", sub.data[0]["id"]).execute()

    # =========================================================================
    # SUBSCRIPTION MANAGEMENT
    # =========================================================================

    async def cancel_subscription(
        self,
        organization_id: str,
        at_period_end: bool = True,
    ) -> bool:
        """Cancel a subscription.

        Args:
            organization_id: Organization UUID
            at_period_end: If True, cancel at end of billing period

        Returns:
            Success boolean
        """
        if not self.is_configured:
            return False

        sub = self.client.table("organization_subscriptions").select(
            "stripe_subscription_id"
        ).eq("organization_id", organization_id).execute()

        if not sub.data or not sub.data[0].get("stripe_subscription_id"):
            return False

        try:
            if at_period_end:
                stripe.Subscription.modify(
                    sub.data[0]["stripe_subscription_id"],
                    cancel_at_period_end=True,
                )
            else:
                stripe.Subscription.cancel(sub.data[0]["stripe_subscription_id"])

            return True

        except stripe.StripeError as e:
            logger.error(f"Subscription cancellation failed: {e}")
            return False

    async def resume_subscription(self, organization_id: str) -> bool:
        """Resume a subscription that was set to cancel at period end."""
        if not self.is_configured:
            return False

        sub = self.client.table("organization_subscriptions").select(
            "stripe_subscription_id"
        ).eq("organization_id", organization_id).execute()

        if not sub.data or not sub.data[0].get("stripe_subscription_id"):
            return False

        try:
            stripe.Subscription.modify(
                sub.data[0]["stripe_subscription_id"],
                cancel_at_period_end=False,
            )

            # Clear canceled_at
            self.client.table("organization_subscriptions").update({
                "canceled_at": None,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).eq("organization_id", organization_id).execute()

            return True

        except stripe.StripeError as e:
            logger.error(f"Subscription resume failed: {e}")
            return False


# Global service instance
_stripe_service: Optional[StripeService] = None


def get_stripe_service() -> StripeService:
    """Get the global Stripe service instance."""
    global _stripe_service
    if _stripe_service is None:
        _stripe_service = StripeService()
    return _stripe_service
