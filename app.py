import os
import re
import json
from datetime import datetime
from collections import Counter
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import requests


load_dotenv(
    dotenv_path=os.path.join(os.path.dirname(__file__), ".env")
)
app = Flask(__name__)

# Keep credentials in .env. Never publish your real credentials to GitHub.
GREEN_API_URL = os.getenv("GREEN_API_URL")
GREEN_API_INSTANCE_ID = os.getenv("GREEN_API_INSTANCE_ID")
GREEN_API_TOKEN = os.getenv("GREEN_API_TOKEN")

# Demo sessions/logs are stored in memory and reset when the server restarts.
user_sessions = {}
def send_whatsapp_message(chat_id, message):

    url = (
        f"{GREEN_API_URL}/waInstance"
        f"{GREEN_API_INSTANCE_ID}/sendMessage/"
        f"{GREEN_API_TOKEN}"
    )

    payload = {
        "chatId": chat_id,
        "message": message
    }

    response = requests.post(
        url,
        json=payload,
        timeout=20
    )

    print("Green API response:", response.status_code)

    response.raise_for_status()

    return response.json()
DOMAINS = {
    "AI & Data Science": "Python, machine learning, deep learning and generative AI projects.",
    "Python Full Stack": "Python, Flask/Django, databases and web application projects.",
    "Web Development": "HTML, CSS, JavaScript and React-based projects.",
    "Java Full Stack": "Java, Spring Boot, MySQL and full-stack application projects.",
    "Data Analytics": "Python, Pandas, data visualization and business intelligence projects."
}

FAQS = {
    "eligibility": (
        "Eligibility information\n"
        "• Students from different degrees/departments may apply.\n"
        "• Beginners can start learning.\n"
        "• Check the official internship page for current requirements."
    ),
    "duration": (
        "Duration\n"
        "The duration depends on the program and your pace.\n"
        "Please check the official internship portal for the current schedule."
    ),
    "fees": (
        "Fees\n"
        "Please confirm the latest fee and certificate policy on the official"
        "internship portal before making any payment."
    ),
    "certificate": (
        "Certificate information\n"
        "Certificate eligibility, processing time and any charges depend on "
        "the program's current policy. Please check with the official support team."
    ),
    "registration": (
        "Registration guide\n"
        "1. Open your internship provider's official website.\n"
        "2. Find the registration page.\n"
        "3. Enter the requested details and verify your email.\n"
        "4. Follow the instructions shown in your student portal."
    ),
    "contact": (
        "Contact support\n"
        "Please use the contact details published on your internship provider's "
        "official website. I don't want to give you an unverified phone number or email."
    )
}

KEYWORDS = {
    "greeting": ["hi", "hello", "hey", "good morning", "good evening"],
    "registration": ["register", "registration", "sign up", "signup", "apply", "enroll"],
    "eligibility": ["eligibility", "eligible", "qualification", "requirements", "criteria"],
    "domains": ["domain", "domains", "project", "projects", "available courses", "options"],
    "certificate": ["certificate", "certification"],
    "duration": ["duration", "how long", "time period", "months"],
    "fees": ["fee", "fees", "cost", "price", "payment", "free"],
    "contact": ["contact", "phone", "email", "support team", "reach you"],
    "help": ["help", "menu", "options", "what can you do"],
    "thanks": ["thanks", "thank you", "thankyou"],
    "goodbye": ["bye", "goodbye", "see you", "exit"]
}

def classify_intent(message: str) -> str:
    """Simple keyword-based NLP intent classification."""
    text = re.sub(r"\s+", " ", message.lower().strip())
    if text.isdigit():
        return f"menu_{text}"
    for intent, phrases in KEYWORDS.items():
        if any(phrase in text for phrase in phrases):
            return intent
    return "unknown"

def main_menu() -> str:
    return (
        "Hello! Welcome to the Internship Assistant. 👋\n\n"
        "I can help you with these topics:\n"
        "1. Registration\n"
        "2. Eligibility\n"
        "3. Internship domains\n"
        "4. Certificate information\n"
        "5. Duration\n"
        "6. Fees\n"
        "7. Contact support\n\n"
        "Reply with a number or type your question.\n"
        "Type MENU anytime to see these options again."
    )

def get_reply(intent: str, message: str) -> str:
    if intent == "greeting":
        return main_menu()
    if intent in FAQS:
        return FAQS[intent]
    if intent == "domains":
        lines = ["Available learning domains 🎯"]
        for number, (name, description) in enumerate(DOMAINS.items(), start=1):
            lines.append(f"{number}. {name}\n   {description}")
        lines.append("\nReply with a number to view a domain.")
        return "\n\n".join(lines)
    if intent == "help":
        return main_menu()
    if intent == "thanks":
        return "You're welcome! 😊 Type MENU if you need anything else."
    if intent == "goodbye":
        return "Thanks for chatting. Goodbye! 👋"
    if intent.startswith("menu_"):
        number = int(intent.split("_", 1)[1])
        menu_faqs = {
            1: "registration", 2: "eligibility", 4: "certificate",
            5: "duration", 6: "fees", 7: "contact"
        }
        if number == 3:
            return get_reply("domains", message)
        if number in menu_faqs:
            return FAQS[menu_faqs[number]]
        if 1 <= number <= len(DOMAINS):
            name = list(DOMAINS.keys())[number - 1]
            return f"{name}\n{DOMAINS[name]}\n\nType MENU to see all options."
        return "Please choose a valid menu number. Type MENU to see the options."
    return (
        "Sorry, I couldn't understand that. 🤔\n\n"
        "Try asking about registration, eligibility, domains, certificate, "
        "duration, fees or contact support.\n\nType MENU to see the menu."
    )

def get_session(sender: str) -> dict:
    if sender not in user_sessions:
        user_sessions[sender] = {
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "message_count": 0,
            "history": []
        }
    return user_sessions[sender]

def save_message(sender: str, incoming: str, outgoing: str, intent: str) -> None:
    session = get_session(sender)
    session["message_count"] += 1
    session["history"].append({
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "user": incoming,
        "bot": outgoing,
        "intent": intent
    })
    session["history"] = session["history"][-20:]
    print(f"[{sender}] {intent}: {incoming!r}")

@app.route("/", methods=["GET"])
def home():
    return (
        "<h2>WhatsApp Chatbot Assistant is running ✅</h2>"
        "<p>Configure your Twilio WhatsApp webhook to send POST requests to /webhook.</p>"
        "<p>Health check: <a href='/health'>/health</a></p>"
    )

@app.route("/webhook", methods=["POST"])
def whatsapp_webhook():

    data = request.get_json(silent=True) or {}

    if data.get("typeWebhook") != "incomingMessageReceived":
        return jsonify({"status": "ignored"}), 200

    message_data = data.get("messageData", {})

    if message_data.get("typeMessage") != "textMessage":
        return jsonify({"status": "unsupported message"}), 200

    incoming = (
        message_data
        .get("textMessageData", {})
        .get("textMessage", "")
        .strip()
    )

    sender = data.get("senderData", {}).get("chatId")

    if not incoming or not sender:
        return jsonify({"status": "invalid message"}), 200

    intent = classify_intent(incoming)

    reply = get_reply(intent, incoming)

    save_message(sender, incoming, reply, intent)

    try:
        send_whatsapp_message(sender, reply)

        return jsonify({"status": "success"}), 200

    except requests.RequestException as error:
        print("WhatsApp sending error:", error)

        return jsonify({"status": "send_failed"}), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "active_sessions": len(user_sessions),
        "time": datetime.now().isoformat(timespec="seconds")
    })

@app.route("/stats", methods=["GET"])
def stats():
    all_history = [
        item
        for session in user_sessions.values()
        for item in session["history"]
    ]
    counts = Counter(item["intent"] for item in all_history)
    return jsonify({
        "active_sessions": len(user_sessions),
        "messages_in_saved_history": sum(s["message_count"] for s in user_sessions.values()),
        "intent_distribution": dict(counts)
    })

@app.route("/test", methods=["GET"])
def test_chat():
    """Browser-based local test; does not send a WhatsApp message."""
    message = request.args.get("message", "Hi")
    intent = classify_intent(message)
    return jsonify({
        "message": message,
        "detected_intent": intent,
        "reply": get_reply(intent, message)
    })

if __name__ == "__main__":
    print("WhatsApp Chatbot Assistant starting...")
    print("Local URL: http://127.0.0.1:5000")
    print("Webhook endpoint: /webhook")
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
