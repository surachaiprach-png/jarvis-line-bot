from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
import os
from dotenv import load_dotenv
import json
import requests
from datetime import datetime

load_dotenv()

app = Flask(__name__)

LINE_CHANNEL_SECRET = os.getenv('LINE_CHANNEL_SECRET')
LINE_CHANNEL_ACCESS_TOKEN = os.getenv('LINE_CHANNEL_ACCESS_TOKEN')
OPENBOT_API = os.getenv('OPENBOT_API', 'http://localhost:3001')

line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

CANDIDATES_FILE = 'candidates.json'

def load_candidates():
        if os.path.exists(CANDIDATES_FILE):
                    with open(CANDIDATES_FILE, 'r', encoding='utf-8') as f:
                                    return json.load(f)
                            return {}

    def save_candidates(data):
            with open(CANDIDATES_FILE, 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)

        def call_openbot(action, data):
                try:
                            response = requests.post(f'{OPENBOT_API}/recruit', json={'action': action, 'data': data}, timeout=5)
                            return response.json() if response.status_code == 200 else None
                        except:
        return None

@app.route('/', methods=['GET'])
def hello():
        return 'LINE Bot JARVIS is running ✓'

@app.route('/webhook', methods=['POST'])
def webhook():
        signature = request.headers.get('X-Line-Signature')
        body = request.get_data(as_text=True)

    try:
                handler.handle(body, signature)
except InvalidSignatureError:
            abort(400)

    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
        text = event.message.text.strip()
        user_id = event.source.user_id

    if text.startswith('/ค้นหา'):
                criteria = text
