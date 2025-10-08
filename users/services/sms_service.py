# users/services/sms_service.py
import random
from django.conf import settings
from django.utils import timezone
from twilio.rest import Client
import logging

logger = logging.getLogger(__name__)

class SMSService:
    def __init__(self):
        self.client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    
    def send_verification_code(self, phone_number):
        """Send SMS verification code"""
        try:
            # Generate 6-digit code
            code = ''.join([str(random.randint(0, 9)) for _ in range(6)])
            
            # In production, you would send actual SMS
            # For demo, we'll just log it
            message = f"您的验证码是: {code}，有效期10分钟"
            
            # Uncomment for actual SMS sending
            # self.client.messages.create(
            #     body=message,
            #     from_=settings.TWILIO_PHONE_NUMBER,
            #     to=phone_number
            # )
            
            logger.info(f"DEMO SMS to {phone_number}: {message}")
            
            return {
                'success': True,
                'code': code,
                'message': '验证码发送成功'
            }
            
        except Exception as e:
            logger.error(f"SMS sending failed: {e}")
            return {
                'success': False,
                'error': '短信发送失败，请稍后重试'
            }
    
    def verify_code(self, user, code):
        """Verify SMS code"""
        if not user.verification_code or not user.code_sent_at:
            return False
        
        # Check if code is expired (10 minutes)
        if (timezone.now() - user.code_sent_at).total_seconds() > 600:
            return False
        
        # Check if code matches
        if user.verification_code == code:
            user.phone_verified = True
            user.verification_code = None
            user.code_sent_at = None
            user.save()
            return True
        
        return False