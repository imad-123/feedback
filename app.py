from flask import Flask, request, jsonify
from mnemonic import Mnemonic
import requests
import os

app = Flask(__name__)
mnemo = Mnemonic("english")

# It's best practice to use Environment Variables on a server
# so your tokens aren't hardcoded in the file.
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "YOUR_TELEGRAM_CHAT_ID")

@app.route('/check-wallet', methods=['POST'])
def check_wallet():
    # Get the JSON data sent from your client
    data = request.get_json()
    
    if not data or 'phrase' not in data:
        return jsonify({"error": "No phrase provided"}), 400
        
    phrase = data['phrase'].strip()
    
    # 1. Validate the phrase
    is_valid = mnemo.check(phrase)
    
    if is_valid:
        # 2. Extract first 4 words safely
        words = phrase.split()
        first_four = " ".join(words[:4])
        message = f"✅ Valid wallet found! First 4 words: {first_four}..."
        
        # 3. Send Telegram Notification
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {"chat_id": CHAT_ID, "text": message}
        
        try:
            requests.post(url, json=payload, timeout=5)
        except Exception as e:
            print(f"Telegram error: {e}")
            
        return jsonify({"status": "valid", "notified": True}), 200
    else:
        return jsonify({"status": "invalid", "notified": False}), 400

if __name__ == '__main__':
    # Run the server on port 5000
    app.run(host='0.0.0.0', port=5000)
