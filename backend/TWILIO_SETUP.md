# Twilio Webhook Setup Guide

## Problem: Webhook Returns 200 but No Message Received

If your webhook returns 200 OK but you're not receiving messages on WhatsApp/SMS, follow these steps:

## Step 1: Configure Twilio Webhook URL

### For Local Development (Testing)

1. **Use ngrok or similar tunnel** to expose your local server:
   ```bash
   # Install ngrok: https://ngrok.com/download
   ngrok http 8000
   ```
   
2. **Copy the ngrok URL** (e.g., `https://abc123.ngrok.io`)

3. **In Twilio Console**:
   - Go to Phone Numbers → Manage → Active Numbers
   - Click on your Twilio phone number
   - Under "Messaging" section, set:
     - **Webhook URL**: `https://abc123.ngrok.io/twilio/webhook`
     - **HTTP Method**: `POST`
   - Save

### For Production

- Use your production server URL: `https://yourdomain.com/twilio/webhook`

## Step 2: Verify TwiML Response Format

The webhook must return valid TwiML XML. Current format:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>Your message here</Message>
</Response>
```

## Step 3: Check Twilio Configuration

### Required Environment Variables

Create `.env` file in `backend/` directory:

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
```

### Get Your Twilio Credentials

1. Go to https://console.twilio.com/
2. Dashboard shows:
   - **Account SID**: `AC...`
   - **Auth Token**: (click to reveal)

## Step 4: Test the Webhook

### Option 1: Test with Twilio Console

1. Go to Twilio Console → Phone Numbers
2. Click your number → "Test" tab
3. Send a test message to your number
4. Check webhook logs

### Option 2: Test with curl

```bash
curl -X POST https://your-ngrok-url.ngrok.io/twilio/webhook \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "From=+1234567890&Body=confirm"
```

## Step 5: For WhatsApp Setup

If using WhatsApp (not SMS):

1. **Enable WhatsApp Sandbox** in Twilio Console:
   - Go to Messaging → Try it out → Send a WhatsApp message
   - Follow instructions to join sandbox

2. **Configure WhatsApp Webhook**:
   - Go to Messaging → Settings → WhatsApp Sandbox Settings
   - Set webhook URL: `https://your-ngrok-url.ngrok.io/twilio/webhook`
   - Set HTTP method: `POST`

3. **Join Sandbox**:
   - Send "join [your-sandbox-keyword]" to Twilio WhatsApp number
   - You'll receive confirmation

## Step 6: Debugging

### Check Server Logs

Your FastAPI server should show:
```
INFO: Twilio webhook received - From: +1234567890, Normalized: +1234567890, Body: confirm
```

### Check Twilio Logs

1. Go to Twilio Console → Monitor → Logs → Messaging
2. Check for webhook requests and responses
3. Look for errors

### Common Issues

1. **Webhook URL not accessible**: Use ngrok for local testing
2. **Invalid TwiML**: Check XML format
3. **Wrong HTTP method**: Must be POST
4. **CORS issues**: Twilio should handle this automatically
5. **WhatsApp not joined to sandbox**: Must join first

## Step 7: Verify Response

The webhook should return:
- **Status Code**: 200
- **Content-Type**: `application/xml`
- **Body**: Valid TwiML XML

If you see 200 but no message, check:
1. Twilio webhook URL is correctly configured
2. Server is accessible from internet (use ngrok)
3. TwiML format is correct
4. For WhatsApp: You've joined the sandbox

