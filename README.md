# WhatsApp Chatbot Assistant

A beginner-friendly WhatsApp chatbot backend built with Python, Flask, Twilio and
keyword-based NLP intent classification.

## Features
- Receives WhatsApp messages through a Twilio webhook
- Recognizes common intents (greeting, registration, eligibility, domains, etc.)
- Replies with a menu and FAQ responses
- Keeps a short in-memory conversation history
- Provides `/health`, `/stats` and `/test` endpoints

## 1. Create and activate a virtual environment (Windows PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

## 2. Install packages
```powershell
pip install -r requirements.txt
```

## 3. Configure Twilio
1. Create/sign in to a Twilio account and open the WhatsApp Sandbox.
2. Follow Twilio's displayed instructions to join the sandbox from your WhatsApp.
3. Copy `.env.example` to a new file named `.env`.
4. Add your Account SID and Auth Token to `.env`. Keep `.env` private.

## 4. Run the Flask app
```powershell
python app.py
```
Open `http://127.0.0.1:5000/health` to check the server.

## 5. Test before connecting WhatsApp
Open:
`http://127.0.0.1:5000/test?message=Hi`

Try:
- `How do I register?`
- `Am I eligible?`
- `Show domains`
- `Is there a fee?`
- `MENU`

## 6. Connect the Twilio webhook
1. Start a tunnel to port 5000 using ngrok: `ngrok http 5000`
2. Copy the HTTPS forwarding address shown by ngrok.
3. In the Twilio WhatsApp Sandbox settings, set the incoming-message webhook to:
   `https://YOUR-NGROK-DOMAIN/webhook`
4. Select HTTP method `POST` and save.
5. Send a WhatsApp message to your joined Twilio Sandbox number.

## Important notes
- The `/webhook` endpoint must be reachable from the public internet for Twilio to call it.
- This sample uses in-memory sessions. They reset when the app restarts; use a database
  or Redis for production.
- Add Twilio request-signature validation before deploying publicly.
- Do not commit `.env` or share your Auth Token.
- Update the FAQ text with information verified by your own internship provider.
- This is keyword-based intent recognition, not a large language model.
