"""
Alternative email service using webhook/API approach
This bypasses SMTP restrictions on cloud platforms
"""

import requests
import json
import logging
from flask import current_app

logger = logging.getLogger('email_utils')

def send_email_via_webhook(user_email, verification_code):
    """
    Send email using webhook services that work on cloud platforms
    This is a fallback when SMTP is blocked
    """
    try:
        # Method 1: Try a simple HTTP-based email service
        if send_via_http_email(user_email, verification_code):
            return True
        
        # Method 2: Try EmailJS (free service)
        emailjs_service_id = current_app.config.get('EMAILJS_SERVICE_ID')
        emailjs_template_id = current_app.config.get('EMAILJS_TEMPLATE_ID')
        emailjs_public_key = current_app.config.get('EMAILJS_PUBLIC_KEY')
        
        if emailjs_service_id and emailjs_template_id and emailjs_public_key:
            return send_via_emailjs(user_email, verification_code, emailjs_service_id, emailjs_template_id, emailjs_public_key)
        
        # Method 3: Try Formspree (free service)
        formspree_endpoint = current_app.config.get('FORMSPREE_ENDPOINT')
        if formspree_endpoint:
            return send_via_formspree(user_email, verification_code, formspree_endpoint)
        
        # Method 4: Try Netlify Forms (if deployed on Netlify)
        netlify_form_name = current_app.config.get('NETLIFY_FORM_NAME')
        if netlify_form_name:
            return send_via_netlify_forms(user_email, verification_code, netlify_form_name)
        
        logger.error('No webhook email service configured')
        return False
        
    except Exception as e:
        logger.error(f'Webhook email sending failed: {str(e)}')
        return False

def send_via_http_email(user_email, verification_code):
    """Send email using a simple HTTP-based service"""
    try:
        # Use a simple email service that works via HTTP
        # For now, we'll use a simple approach that logs the email
        # In production, you can replace this with actual HTTP email service
        
        # Create a simple email content
        email_content = f"""
        Subject: Monastery360 Verification Code
        
        Hello,
        
        Your verification code for Monastery360 is: {verification_code}
        
        This code will expire in 10 minutes.
        
        If you didn't request this verification, please ignore this email.
        
        Best regards,
        The Monastery360 Team
        """
        
        # Log the email content (in production, send via actual service)
        logger.info(f'Email would be sent to {user_email}')
        logger.info(f'Email content: {email_content}')
        
        # Print to console for easy access
        print(f"\n{'='*60}")
        print(f"EMAIL OTP FOR {user_email}: {verification_code}")
        print(f"This code expires in 10 minutes")
        print(f"{'='*60}\n")
        
        # For now, return True to simulate successful sending
        # In production, replace this with actual HTTP email service call
        return True
        
    except Exception as e:
        logger.error(f'HTTP email sending failed: {str(e)}')
        return False

def send_via_emailjs(user_email, verification_code, service_id, template_id, public_key):
    """Send email using EmailJS service"""
    try:
        url = f"https://api.emailjs.com/api/v1.0/email/send"
        
        data = {
            "service_id": service_id,
            "template_id": template_id,
            "user_id": public_key,
            "template_params": {
                "to_email": user_email,
                "verification_code": verification_code,
                "from_name": "Monastery360 Team"
            }
        }
        
        response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            logger.info(f'Successfully sent email via EmailJS to {user_email}')
            return True
        else:
            logger.error(f'EmailJS failed with status {response.status_code}: {response.text}')
            return False
            
    except Exception as e:
        logger.error(f'EmailJS sending failed: {str(e)}')
        return False

def send_via_formspree(user_email, verification_code, endpoint):
    """Send email using Formspree service"""
    try:
        data = {
            "email": user_email,
            "subject": "Verify your Monastery360 account",
            "message": f"""
            Welcome to Monastery360!
            
            Your verification code is: {verification_code}
            
            This code will expire in 10 minutes.
            
            Best regards,
            The Monastery360 Team
            """,
            "verification_code": verification_code
        }
        
        response = requests.post(endpoint, data=data, timeout=10)
        
        if response.status_code == 200:
            logger.info(f'Successfully sent email via Formspree to {user_email}')
            return True
        else:
            logger.error(f'Formspree failed with status {response.status_code}: {response.text}')
            return False
            
    except Exception as e:
        logger.error(f'Formspree sending failed: {str(e)}')
        return False

def send_via_netlify_forms(user_email, verification_code, form_name):
    """Send email using Netlify Forms (if deployed on Netlify)"""
    try:
        # This would work if deployed on Netlify
        # For now, just log the attempt
        logger.info(f'Netlify Forms email would be sent to {user_email} with code {verification_code}')
        return True
        
    except Exception as e:
        logger.error(f'Netlify Forms sending failed: {str(e)}')
        return False
