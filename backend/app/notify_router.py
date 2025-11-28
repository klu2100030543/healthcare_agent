"""REST endpoints for outbound notifications."""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.notifications import send_whatsapp_message

router = APIRouter()


class WhatsAppRequest(BaseModel):
    """Request model for sending WhatsApp message."""
    phone: str = Field(..., description="Recipient phone number (will be auto-formatted)")
    message: str = Field(..., description="Message body text")


class WhatsAppResponse(BaseModel):
    """Response model for WhatsApp message send."""
    sid: str
    status: str
    to: str
    timestamp: str
    delivered: bool


@router.post("/whatsapp", response_model=WhatsAppResponse)
async def send_whatsapp_notification(request: WhatsAppRequest):
    """
    Send outbound WhatsApp message via Twilio REST API.
    
    External Services:
        - Twilio REST API: Sends WhatsApp message via client.messages.create()
    
    Configuration Validation:
        - Validates TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_FROM
        - Raises ValueError with clear message if any are missing
        
    Phone Number Processing:
        - Auto-formats phone number with "whatsapp:" prefix using format_whatsapp_number()
        - Normalizes phone number to E.164 format first
        - Handles Indian numbers (10 digits starting with 9 -> +91)
        - Handles US numbers (10 digits -> +1)
    
    Side Effects:
        - Logs message SID for tracking
        - Calls Twilio REST API synchronously (via asyncio.to_thread)
    
    Args:
        request: WhatsAppRequest with:
            - phone: str (recipient phone number, will be auto-formatted)
            - message: str (message body text)
        
    Returns:
        WhatsAppResponse with:
        - sid: Twilio message SID (e.g., "SMxxxxxxxxxxxx")
        - status: Message status (e.g., "queued", "sent", "delivered")
        - to: Formatted recipient number (e.g., "whatsapp:+919800000001")
        - timestamp: ISO timestamp when message was sent
        - delivered: bool (True if status in ["delivered","sent","read"])
        
    Raises:
        HTTPException 400: If Twilio configuration is missing
            Detail: Clear error message indicating which env var is missing
        HTTPException 500: If message sending fails
            Detail: "Failed to send WhatsApp message: <error>"
    """
    try:
        result = await send_whatsapp_message(
            to=request.phone,
            body=request.message
        )
        
        return WhatsAppResponse(
            sid=result["sid"],
            status=result["status"],
            to=result["to"],
            timestamp=result["timestamp"],
            delivered=result["delivered"]
        )
        
    except ValueError as e:
        # Configuration error
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        # Send error
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send WhatsApp message: {str(e)}"
        )

