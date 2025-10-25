#!/usr/bin/env python3
import os
import sys
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def test_smtp_directly():
    """Test SMTP connection directly without Flask"""
    print("Testing SMTP connection directly...")
    
    # Email configuration
    smtp_server = 'smtp.gmail.com'
    smtp_port = 587
    username = 'itihaasdairy@gmail.com'
    password = 'opuo ywpj izjy qnxf'
    
    # Test email
    to_email = 'karthikjanardhan5@student.sfit.ac.in'
    verification_code = '123456'
    
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = 'Test - Monastery360 Verification Code'
        msg['From'] = username
        msg['To'] = to_email
        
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
        
        from email.mime.text import MIMEText
        html_part = MIMEText(html_content, 'html')
        msg.attach(html_part)
        
        # Connect to server and send email
        print(f"Connecting to {smtp_server}:{smtp_port}...")
        with smtplib.SMTP(smtp_server, smtp_port, timeout=30) as server:
            print("Starting TLS...")
            server.starttls()
            print("Logging in...")
            server.login(username, password)
            print("Sending email...")
            server.send_message(msg)
            print(f"Email sent successfully to {to_email}")
            return True
            
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        return False

if __name__ == "__main__":
    test_smtp_directly()
