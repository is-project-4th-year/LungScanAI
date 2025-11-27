"""
SMS Service for sending text message reminders to patients
Uses Twilio API for SMS delivery
"""

import logging
from typing import Optional, Dict, List
from app.core.config import settings

logger = logging.getLogger(__name__)

# Try to import Twilio, but allow fallback for development
try:
    from twilio.rest import Client
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False
    logger.warning("Twilio not installed. SMS functionality will be disabled. Install with: pip install twilio")


class SMSService:
    """Service for sending SMS reminders to patients"""
    
    def __init__(self):
        self.client = None
        self.enabled = False
        
        # Check if Twilio credentials are configured
        if TWILIO_AVAILABLE:
            account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
            auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
            self.phone_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)
            
            if account_sid and auth_token:
                try:
                    self.client = Client(account_sid, auth_token)
                    self.enabled = True
                    logger.info("✅ SMS Service initialized with Twilio")
                except Exception as e:
                    logger.warning(f"⚠️ Failed to initialize Twilio client: {e}")
                    self.enabled = False
            else:
                logger.warning("⚠️ Twilio credentials not configured. SMS disabled.")
        else:
            logger.warning("⚠️ Twilio library not available. SMS disabled.")
    
    def send_sms(
        self,
        to_phone: str,
        message: str,
        patient_name: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Send SMS to a phone number
        
        Args:
            to_phone: Recipient phone number (E.164 format, e.g., +1234567890)
            message: Message content
            patient_name: Optional patient name for logging
        
        Returns:
            Dictionary with status and details
        """
        if not self.enabled:
            return {
                "success": False,
                "error": "SMS service not configured. Please set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER environment variables.",
                "simulated": True
            }
        
        if not to_phone:
            return {
                "success": False,
                "error": "Phone number is required"
            }
        
        # Normalize phone number (ensure it starts with +)
        if not to_phone.startswith('+'):
            # Try to add country code if missing (default to +1 for US/Canada)
            to_phone = f"+1{to_phone.replace('-', '').replace(' ', '').replace('(', '').replace(')', '')}"
        
        try:
            # Send SMS via Twilio
            message_obj = self.client.messages.create(
                body=message,
                from_=self.phone_number,
                to=to_phone
            )
            
            logger.info(
                f"✅ SMS sent successfully to {patient_name or 'patient'} ({to_phone}): "
                f"SID={message_obj.sid}, Status={message_obj.status}"
            )
            
            return {
                "success": True,
                "message_sid": message_obj.sid,
                "status": message_obj.status,
                "to": to_phone,
                "from": self.phone_number,
                "error": None
            }
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ Failed to send SMS to {to_phone}: {error_msg}", exc_info=True)
            return {
                "success": False,
                "error": error_msg,
                "to": to_phone
            }
    
    def send_reminder(
        self,
        to_phone: str,
        patient_name: str,
        reminder_type: str = "routine_screening",
        hospital_name: str = "LungScan AI Medical Center",
        contact_phone: Optional[str] = None,
        last_screening_date: Optional[str] = None,
        months_until_next: int = 6
    ) -> Dict[str, any]:
        """
        Send a formatted reminder SMS
        
        Args:
            to_phone: Patient phone number
            patient_name: Patient name
            reminder_type: Type of reminder (routine_screening, high_risk_followup, etc.)
            hospital_name: Name of the hospital/clinic
            contact_phone: Contact phone for appointments
            last_screening_date: Date of last screening
            months_until_next: Months until next recommended screening
        
        Returns:
            Dictionary with status and details
        """
        # Build message based on reminder type
        if reminder_type == "routine_screening":
            message = (
                f"Hi {patient_name}, this is {hospital_name}.\n\n"
                f"Your recent lung screening was normal, but due to your risk factors, "
                f"we recommend a follow-up screening in {months_until_next} months.\n\n"
                f"Please schedule an appointment: {contact_phone or 'Contact your healthcare provider'}\n\n"
                f"Thank you for prioritizing your health."
            )
        elif reminder_type == "high_risk_followup":
            last_screen = f" on {last_screening_date}" if last_screening_date else ""
            message = (
                f"Hi {patient_name}, this is {hospital_name}.\n\n"
                f"As a high-risk patient, routine screening is important for early detection. "
                f"Your last screening was{last_screen}.\n\n"
                f"Please schedule your next appointment: {contact_phone or 'Contact your healthcare provider'}\n\n"
                f"Early detection saves lives."
            )
        else:
            # Generic reminder
            message = (
                f"Hi {patient_name}, this is {hospital_name}.\n\n"
                f"Please schedule your routine lung screening appointment.\n\n"
                f"Contact: {contact_phone or 'Contact your healthcare provider'}\n\n"
                f"Thank you."
            )
        
        return self.send_sms(to_phone, message, patient_name)
    
    def is_configured(self) -> bool:
        """Check if SMS service is properly configured"""
        return self.enabled


# Global instance
_sms_service: Optional[SMSService] = None

def get_sms_service() -> SMSService:
    """Get or create SMS service instance"""
    global _sms_service
    if _sms_service is None:
        _sms_service = SMSService()
    return _sms_service

