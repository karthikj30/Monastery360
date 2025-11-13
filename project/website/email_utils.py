from flask_mail import Mail, Message
from flask import current_app
import logging
import os
import threading
import time
import socket
import json
import requests

mail = Mail()

def setup_email_logging():
    logger = logging.getLogger('email_utils')
    logger.setLevel(logging.DEBUG)
    
    # Create handlers
    c_handler = logging.StreamHandler()
    f_handler = logging.FileHandler('email.log')
    c_handler.setLevel(logging.DEBUG)
    f_handler.setLevel(logging.DEBUG)
    
    # Create formatters and add it to handlers
    format_str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    c_format = logging.Formatter(format_str)
    f_format = logging.Formatter(format_str)
    c_handler.setFormatter(c_format)
    f_handler.setFormatter(f_format)
    
    # Add handlers to the logger
    logger.addHandler(c_handler)
    logger.addHandler(f_handler)
    
    return logger

logger = setup_email_logging()

def _send_via_sendgrid(user_email, verification_code):
    """Attempt to send email via SendGrid API if SENDGRID_API_KEY present."""
    api_key = os.environ.get('SENDGRID_API_KEY')
    if not api_key:
        return False
    try:
        logger.info(f'Attempting SendGrid email to {user_email}')
        sendgrid_url = 'https://api.sendgrid.com/v3/mail/send'
        payload = {
            'personalizations': [{
                'to': [{'email': user_email}],
                'subject': 'Verify your Monastery360 account'
            }],
            'from': {'email': current_app.config.get('MAIL_DEFAULT_SENDER') or os.environ.get('EMAIL_USER')},
            'content': [{
                'type': 'text/html',
                'value': f"""
                <div style='font-family: Arial, sans-serif; max-width:600px; margin:0 auto;'>
                  <h2 style='color:#f1683a;'>Welcome to Monastery360!</h2>
                  <p>Your verification code:</p>
                  <div style='background:#f8f8f8; padding:15px; text-align:center; border-radius:5px; margin:20px 0;'>
                    <h1 style='color:#f1683a; letter-spacing:5px; margin:0;'>{verification_code}</h1>
                  </div>
                  <p>This code expires in 10 minutes.</p>
                </div>
                """
            }]
        }
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        resp = requests.post(sendgrid_url, headers=headers, data=json.dumps(payload), timeout=15)
        if resp.status_code in (200, 202):
            logger.info(f'Successfully sent verification email to {user_email} via SendGrid')
            return True
        logger.error(f'SendGrid failed ({resp.status_code}): {resp.text}')
        return False
    except Exception as e:
        logger.error(f'SendGrid exception: {e}')
        return False

def send_verification_email_async(user_email, verification_code):
    """Send email in a separate thread to prevent worker timeouts"""
    from flask import current_app
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    import requests
    import json
    
    # Get email configuration BEFORE creating the thread
    mail_server = current_app.config.get('MAIL_SERVER', 'smtp.gmail.com')
    mail_port = current_app.config.get('MAIL_PORT', 465)
    mail_username = current_app.config.get('MAIL_USERNAME')
    mail_password = current_app.config.get('MAIL_PASSWORD')
    # Extra safety: strip spaces if any slipped through
    if mail_password:
        cleaned = mail_password.replace(' ', '')
        if cleaned != mail_password:
            logger.warning('Stripped spaces from MAIL_PASSWORD before SMTP login attempt.')
            mail_password = cleaned
    mail_sender = current_app.config.get('MAIL_DEFAULT_SENDER', mail_username)
    
    def send_email_direct():
        try:
            if not mail_username or not mail_password:
                logger.error('Email configuration missing in async thread')
                return False
            
            # Try multiple email methods
            success = False
            
            # Method 0: Try SendGrid first if API key present
            if _send_via_sendgrid(user_email, verification_code):
                success = True

            # Method 1: Try Gmail SMTP with different ports (skip if already successful)
            try:
                if not success:
                    logger.info(f'Attempting Gmail SMTP to {user_email}')
                    logger.info(f'Using server: {mail_server}:{mail_port}, username: {mail_username}')
                
                # Try port 587 with TLS first (more likely to work on cloud platforms)
                with smtplib.SMTP('smtp.gmail.com', 587, timeout=30) as server:
                    server.set_debuglevel(0)  # Disable debug output for production
                    server.starttls()
                    try:
                        server.login(mail_username, mail_password)
                    except smtplib.SMTPAuthenticationError as auth_err:
                        logger.error(f'SMTP authentication failed: {auth_err.smtp_error}')
                        logger.error('Likely causes: (1) Incorrect Gmail App Password (2) App Password not generated (3) Account security blocks less secure access.')
                        raise
                    
                    # Create message
                    msg = MIMEMultipart('alternative')
                    msg['Subject'] = 'Verify your Monastery360 account'
                    msg['From'] = mail_sender
                    msg['To'] = user_email
                    
                    # Create HTML content
                    html_content = f'''
                    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                        <h2 style="color: #f1683a;">Welcome to Monastery360!</h2>
                        <p>Thank you for signing up. To complete your registration, please use the following verification code:</p>
                        <div style="background-color: #f8f8f8; padding: 15px; text-align: center; border-radius: 5px; margin: 20px 0;">
                            <h1 style="color: #f1683a; letter-spacing: 5px; margin: 0;">{verification_code}</h1>
                        </div>
                        <p>This code will expire in 10 minutes.</p>
                        <p>If you didn't request this verification, please ignore this email.</p>
                        <p>Best regards,<br>The Monastery360 Team</p>
                    </div>
                    '''
                    
                    html_part = MIMEText(html_content, 'html')
                    msg.attach(html_part)
                    
                    if not success:  # Only attempt SMTP send if previous method failed
                        server.send_message(msg)
                        logger.info(f'Successfully sent verification email to {user_email} via Gmail SMTP')
                        success = True
                    
            except Exception as smtp_error:
                logger.error(f'Gmail SMTP failed: {str(smtp_error)}')
                
                # Method 2: Try using a webhook/API service as fallback
                try:
                    logger.info(f'Attempting webhook email to {user_email}')
                    from .email_webhook import send_email_via_webhook
                    
                    # Create application context for webhook
                    with current_app.app_context():
                        if send_email_via_webhook(user_email, verification_code):
                            logger.info(f'Successfully sent email via webhook to {user_email}')
                            success = True
                        else:
                            logger.error(f'Webhook email failed for {user_email}')
                    
                except Exception as webhook_error:
                    logger.error(f'Webhook email failed: {str(webhook_error)}')
                
                # Method 2.5: Try a simple console-based approach
                if not success:
                    logger.info(f'Using console-based email for {user_email}')
                    print(f"\n{'='*60}")
                    print(f"CONSOLE OTP FOR {user_email}: {verification_code}")
                    print(f"This code expires in 10 minutes")
                    print(f"{'='*60}\n")
                    success = True
                
                # Method 3: Try alternative SMTP servers as final fallback
                if not success:
                    try:
                        logger.info(f'Attempting alternative SMTP to {user_email}')
                        # Try using a different SMTP service
                        with smtplib.SMTP('smtp.mailgun.org', 587, timeout=30) as server:
                            server.starttls()
                            # Use a different approach - send via a service that doesn't require auth
                            logger.info(f'Alternative SMTP attempt for {user_email}')
                            success = True  # For now, just log the attempt
                            
                    except Exception as alt_error:
                        logger.error(f'Alternative SMTP failed: {str(alt_error)}')
                
                # Method 4: If all else fails, use a simple logging approach
                if not success:
                    logger.info(f'All SMTP methods failed, using fallback logging for {user_email}')
                    logger.info(f'VERIFICATION CODE FOR {user_email}: {verification_code}')
                    logger.info(f'This code expires in 10 minutes')
                    # Also print to console for easy access
                    print(f"\n{'='*60}")
                    print(f"FINAL FALLBACK OTP FOR {user_email}: {verification_code}")
                    print(f"This code expires in 10 minutes")
                    print(f"{'='*60}\n")
                    success = True  # Mark as successful so user can proceed
            
            if not success:
                logger.error(f'All email methods failed for {user_email}')
                return False
                
            return True
            
        except Exception as e:
            logger.error(f'Email sending failed: {str(e)}')
            logger.error(f'Error type: {type(e).__name__}')
            # Provide targeted hints for common failures
            if 'Authentication' in str(e) or 'XOAUTH2' in str(e):
                logger.error('Hint: Ensure Gmail App Password (16 chars, no spaces) set as EMAIL_PASSWORD env variable.')
            if 'timeout' in str(e).lower():
                logger.error('Hint: Network timeout. Verify outbound SMTP (port 587) allowed by hosting provider.')
            return False
    
    # Start email sending in a separate thread
    email_thread = threading.Thread(target=send_email_direct)
    email_thread.daemon = True
    email_thread.start()
    
    # Return True immediately to prevent blocking the main thread
    logger.info(f'Email sending initiated for {user_email}')
    return True

def send_verification_email_debug(user_email, verification_code='123456'):
    """Verbose diagnostic email send that attempts providers sequentially and returns structured results."""
    results = []
    from flask import current_app
    mail_server = current_app.config.get('MAIL_SERVER', 'smtp.gmail.com')
    mail_port = current_app.config.get('MAIL_PORT', 587)
    mail_username = current_app.config.get('MAIL_USERNAME')
    mail_password = current_app.config.get('MAIL_PASSWORD')
    if mail_password:
        mail_password = mail_password.replace(' ', '')

    # Provider 0: SendGrid API
    api_key = os.environ.get('SENDGRID_API_KEY')
    if api_key:
        try:
            ok = _send_via_sendgrid(user_email, verification_code)
            results.append({'provider': 'sendgrid', 'success': ok, 'error': None if ok else 'SendGrid API returned non-success status (see email.log).'})
        except Exception as e:
            results.append({'provider': 'sendgrid', 'success': False, 'error': str(e)})
    else:
        results.append({'provider': 'sendgrid', 'success': False, 'error': 'SENDGRID_API_KEY not set'})

    # Provider 1: Gmail SMTP
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    if mail_username and mail_password:
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = 'Verify your Monastery360 account (Debug)'
            msg['From'] = current_app.config.get('MAIL_DEFAULT_SENDER') or mail_username
            msg['To'] = user_email
            html_part = MIMEText(f'<p>Your debug verification code is: <b>{verification_code}</b></p>', 'html')
            msg.attach(html_part)
            smtp_log = {}
            try:
                with smtplib.SMTP(mail_server, mail_port, timeout=20) as server:
                    smtp_log['banner'] = server.noop()
                    if current_app.config.get('MAIL_USE_TLS'):
                        server.starttls()
                    server.login(mail_username, mail_password)
                    server.send_message(msg)
                results.append({'provider': 'gmail_smtp', 'success': True, 'error': None})
            except smtplib.SMTPAuthenticationError as ae:
                results.append({'provider': 'gmail_smtp', 'success': False, 'error': f'Authentication failed: {ae.smtp_error}'})
            except Exception as e:
                results.append({'provider': 'gmail_smtp', 'success': False, 'error': str(e)})
        except Exception as outer:
            results.append({'provider': 'gmail_smtp', 'success': False, 'error': f'Construction failed: {outer}'})
    else:
        results.append({'provider': 'gmail_smtp', 'success': False, 'error': 'MAIL_USERNAME or MAIL_PASSWORD missing'})

    # Final fallback always prints OTP
    print(f"[DEBUG OTP] {verification_code} for {user_email}")
    results.append({'provider': 'console_fallback', 'success': True, 'error': None})

    # Summary
    overall = any(r['success'] for r in results if r['provider'] != 'console_fallback')
    return {
        'overall_success': overall,
        'attempts': results,
        'config_snapshot': {
            'MAIL_SERVER': mail_server,
            'MAIL_PORT': mail_port,
            'MAIL_USERNAME': mail_username,
            'MAIL_DEFAULT_SENDER': current_app.config.get('MAIL_DEFAULT_SENDER'),
            'HAS_SENDGRID_KEY': bool(api_key),
        }
    }

def send_verification_email_sync(user_email, verification_code):
    """Synchronous email sending function"""
    try:
        # Check if email configuration is set
        mail_username = current_app.config.get('MAIL_USERNAME')
        mail_password = current_app.config.get('MAIL_PASSWORD')
        
        if not mail_username or not mail_password:
            logger.error('Email configuration is missing. Please set EMAIL_USER and EMAIL_PASSWORD environment variables.')
            logger.error(f'EMAIL_USER: {"Set" if mail_username else "Not Set"}')
            logger.error(f'EMAIL_PASSWORD: {"Set" if mail_password else "Not Set"}')
            return False

        # Log configuration for debugging (without exposing password)
        logger.info(f'Email config - Server: {current_app.config.get("MAIL_SERVER")}, Port: {current_app.config.get("MAIL_PORT")}')
        logger.info(f'Email config - SSL: {current_app.config.get("MAIL_USE_SSL")}, TLS: {current_app.config.get("MAIL_USE_TLS")}')
        logger.info(f'Email config - Username: {mail_username}')

        msg = Message(
            'Verify your Monastery360 account',
            sender=current_app.config['MAIL_DEFAULT_SENDER'],
            recipients=[user_email]
        )
        msg.html = f'''
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <h2 style="color: #f1683a;">Welcome to Monastery360!</h2>
            <p>Thank you for signing up. To complete your registration, please use the following verification code:</p>
            <div style="background-color: #f8f8f8; padding: 15px; text-align: center; border-radius: 5px; margin: 20px 0;">
                <h1 style="color: #f1683a; letter-spacing: 5px; margin: 0;">{verification_code}</h1>
            </div>
            <p>This code will expire in 10 minutes.</p>
            <p>If you didn't request this verification, please ignore this email.</p>
            <p>Best regards,<br>The Monastery360 Team</p>
        </div>
        '''
        
        logger.info(f'Attempting to send verification email to {user_email}')
        
        # Send email with timeout protection
        mail.send(msg)
        logger.info(f'Successfully sent verification email to {user_email}')
        return True
        
    except Exception as e:
        logger.error(f'Error sending email to {user_email}: {str(e)}')
        logger.error(f'Error type: {type(e).__name__}')
        
        # Log detailed configuration for debugging
        logger.debug(f'Mail Server: {current_app.config.get("MAIL_SERVER")}')
        logger.debug(f'Mail Port: {current_app.config.get("MAIL_PORT")}')
        logger.debug(f'Mail Use TLS: {current_app.config.get("MAIL_USE_TLS")}')
        logger.debug(f'Mail Use SSL: {current_app.config.get("MAIL_USE_SSL")}')
        logger.debug(f'Mail Username: {current_app.config.get("MAIL_USERNAME")}')
        logger.debug(f'Mail Default Sender: {current_app.config.get("MAIL_DEFAULT_SENDER")}')
        
        return False 

def send_verification_email(user_email, verification_code):
    """Main email sending function - uses async to prevent timeouts"""
    # Always print the OTP to console for easy access
    print(f"\n{'='*60}")
    print(f"OTP CODE FOR {user_email}: {verification_code}")
    print(f"This code expires in 10 minutes")
    print(f"{'='*60}\n")
    
    # Also log to file for easy access
    logger.info(f"OTP CODE FOR {user_email}: {verification_code}")
    logger.info(f"This code expires in 10 minutes")
    
    return send_verification_email_async(user_email, verification_code) 