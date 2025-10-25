#!/usr/bin/env python3
import os
import sys

# Set environment variables
os.environ['EMAIL_USER'] = 'itihaasdairy@gmail.com'
os.environ['EMAIL_PASSWORD'] = 'opuo ywpj izjy qnxf'

# Add project to path
sys.path.append('project')

from website import create_app
from website.email_utils import send_verification_email

def test_email():
    app = create_app()
    
    with app.app_context():
        print("Testing email configuration...")
        print(f"MAIL_SERVER: {app.config.get('MAIL_SERVER')}")
        print(f"MAIL_PORT: {app.config.get('MAIL_PORT')}")
        print(f"MAIL_USERNAME: {app.config.get('MAIL_USERNAME')}")
        print(f"MAIL_PASSWORD: {'Set' if app.config.get('MAIL_PASSWORD') else 'Not Set'}")
        print(f"MAIL_USE_TLS: {app.config.get('MAIL_USE_TLS')}")
        print(f"MAIL_USE_SSL: {app.config.get('MAIL_USE_SSL')}")
        
        print("\nTesting email sending...")
        test_email = "karthikjanardhan5@student.sfit.ac.in"
        test_code = "123456"
        
        try:
            result = send_verification_email(test_email, test_code)
            print(f"Email sending result: {result}")
        except Exception as e:
            print(f"Error sending email: {str(e)}")

if __name__ == "__main__":
    test_email()
