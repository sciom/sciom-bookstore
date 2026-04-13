import stripe
from paypalrestsdk import Payment
import paypalrestsdk
from ..config import settings
from typing import Dict, Any, Optional

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY

# Initialize PayPal
paypalrestsdk.configure({
    "mode": settings.PAYPAL_MODE,
    "client_id": settings.PAYPAL_CLIENT_ID,
    "client_secret": settings.PAYPAL_CLIENT_SECRET
})


class PaymentService:
    
    @staticmethod
    async def create_bank_transfer_payment(order_number: str, amount: float, currency: str = "EUR") -> Dict[str, Any]:
        """Create bank transfer payment instructions."""
        # Generate payment reference using order number
        payment_reference = f"SCIOM-{order_number}"
        
        return {
            "success": True,
            "payment_method": "bank_transfer",
            "payment_reference": payment_reference,
            "bank_details": {
                "account_name": "SCIOM d.o.o.",
                "iban": "HR0000000000000000000",  # TODO: Replace with actual SCIOM company IBAN
                "swift_bic": "XXXXXXXXX",  # TODO: Replace with actual SWIFT/BIC code
                "bank_name": "[Bank Name]",  # TODO: Replace with actual bank name
                "amount": amount,
                "currency": currency,
                "reference": payment_reference,
                "processing_time": "1-3 business days after payment received"
            }
        }
    
    @staticmethod
    async def create_stripe_payment_intent(amount: float, currency: str = "eur") -> Dict[str, Any]:
        """Create a Stripe payment intent."""
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(amount * 100),  # Convert to cents
                currency=currency.lower(),
                payment_method_types=["card", "sepa_debit"],
            )
            return {
                "success": True,
                "client_secret": intent.client_secret,
                "payment_id": intent.id
            }
        except stripe.error.StripeError as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    async def confirm_stripe_payment(payment_intent_id: str) -> Dict[str, Any]:
        """Confirm a Stripe payment."""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            return {
                "success": True,
                "status": intent.status,
                "amount": intent.amount / 100,
                "currency": intent.currency
            }
        except stripe.error.StripeError as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    async def create_paypal_payment(amount: float, currency: str = "EUR", 
                                   return_url: str = "", cancel_url: str = "") -> Dict[str, Any]:
        """Create a PayPal payment."""
        payment = Payment({
            "intent": "sale",
            "payer": {
                "payment_method": "paypal"
            },
            "redirect_urls": {
                "return_url": return_url,
                "cancel_url": cancel_url
            },
            "transactions": [{
                "amount": {
                    "total": str(amount),
                    "currency": currency
                },
                "description": "Book purchase from SciomBooks.ai"
            }]
        })
        
        if payment.create():
            approval_url = next(link.href for link in payment.links if link.rel == "approval_url")
            return {
                "success": True,
                "payment_id": payment.id,
                "approval_url": approval_url
            }
        else:
            return {
                "success": False,
                "error": payment.error
            }
    
    @staticmethod
    async def execute_paypal_payment(payment_id: str, payer_id: str) -> Dict[str, Any]:
        """Execute a PayPal payment after approval."""
        payment = Payment.find(payment_id)
        
        if payment.execute({"payer_id": payer_id}):
            return {
                "success": True,
                "status": payment.state,
                "payment_id": payment.id
            }
        else:
            return {
                "success": False,
                "error": payment.error
            }
    
    @staticmethod
    async def refund_stripe_payment(payment_intent_id: str, amount: Optional[float] = None) -> Dict[str, Any]:
        """Refund a Stripe payment."""
        try:
            refund_params = {"payment_intent": payment_intent_id}
            if amount:
                refund_params["amount"] = int(amount * 100)
            
            refund = stripe.Refund.create(**refund_params)
            return {
                "success": True,
                "refund_id": refund.id,
                "status": refund.status
            }
        except stripe.error.StripeError as e:
            return {
                "success": False,
                "error": str(e)
            }
