# Render Email Setup Guide

## Environment Variables Required on Render

Set these environment variables in your Render dashboard:

### Required Variables:
1. **EMAIL_USER** - Your Gmail address (e.g., `your-email@gmail.com`)
2. **EMAIL_PASSWORD** - Your Gmail App Password (NOT your regular Gmail password)
3. **GOOGLE_MAPS_API_KEY** - Your Google Maps API key

## Gmail App Password Setup

### Step 1: Enable 2-Step Verification
1. Go to your Google Account settings
2. Navigate to Security
3. Enable 2-Step Verification if not already enabled

### Step 2: Generate App Password
1. In Google Account settings, go to Security
2. Under "2-Step Verification", click "App passwords"
3. Select "Mail" and "Other (custom name)"
4. Enter "Monastery360" as the name
5. Copy the generated 16-character password (e.g., `abcd efgh ijkl mnop`)

### Step 3: Configure Render Environment Variables
1. In your Render dashboard, go to your service
2. Click on "Environment" tab
3. Add these variables:
   - `EMAIL_USER`: your-email@gmail.com
   - `EMAIL_PASSWORD`: fsjj fqqm rlho vynb (your App Password)
   - `GOOGLE_MAPS_API_KEY`: your-google-maps-api-key

**Important**: Never add passwords directly to your code files. Always use environment variables for security.

## Email Configuration Details

The app is configured to use:
- **Primary Method**: Gmail SMTP (Port 587 with TLS)
- **Fallback Method**: Webhook/API services (EmailJS, Formspree, etc.)
- **Security**: TLS enabled for better cloud platform compatibility
- **Authentication**: Username + App Password
- **Timeout Settings**: 15 seconds connection timeout to prevent worker timeouts
- **Async Processing**: Emails sent in background threads to prevent blocking
- **Multiple Fallbacks**: If SMTP fails, tries webhook services

## Troubleshooting

### Common Issues:

1. **"Authentication failed"**
   - Ensure you're using the App Password, not your regular Gmail password
   - Verify 2-Step Verification is enabled

2. **"Connection refused"**
   - Check if port 465 is blocked (unlikely on Render)
   - Verify SMTP settings are correct

3. **"Email not received"**
   - Check spam folder
   - Verify email address is correct
   - Check Render logs for email sending errors

4. **"Worker timeout" or "Connection timeout"**
   - The app now uses async email sending to prevent timeouts
   - Emails are sent in background threads
   - If email service is down, users can still proceed with manual verification

5. **"Network is unreachable" or "SMTP blocked"**
   - Cloud platforms often block SMTP connections
   - The app now tries port 587 with TLS (more compatible)
   - Falls back to webhook services if SMTP fails
   - Consider using EmailJS or Formspree as alternatives

### Debugging Steps:

1. Check Render service logs for email-related errors
2. Verify environment variables are set correctly
3. Test with a simple email first
4. Check Gmail account security settings

## Testing Email Functionality

After deployment, test the email functionality by:
1. Creating a new account
2. Checking if verification email is received
3. Monitoring Render logs for any email errors

## Alternative Email Services

If Gmail doesn't work, consider these alternatives:
- **SendGrid** (recommended for production)
- **Mailgun**
- **Amazon SES**

These services are more reliable for production applications and have better deliverability rates.
