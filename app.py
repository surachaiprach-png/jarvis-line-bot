from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
from dotenv import load_dotenv
import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.request

load_dotenv()

app = Flask(__name__)

line_bot_api = LineBotApi(os.getenv('LINE_CHANNEL_ACCESS_TOKEN'))
handler = WebhookHandler(os.getenv('LINE_CHANNEL_SECRET'))

OWNER_ID = os.getenv('OWNER_LINE_USER_ID', '').strip()
OPENBOT_URL = os.getenv('OPENBOT_WEBHOOK_URL', '').strip()
OPENBOT_SECRET = os.getenv('OPENBOT_WEBHOOK_SECRET', '').strip()

COMMANDS = {'/ค้นหา': 'search', '/โพสต์': 'post', '/ติดตาม': 'track'}

HELP = (
    'คำสั่งของ JARVIS\n'
    '/ค้นหา <เกณฑ์> - ค้นหาผู้สมัคร\n'
    '/โพสต์ <ตำแหน่ง> - ร่างประกาศรับสมัคร\n'
    '/ติดตาม <ชื่อ> - บันทึกผู้สมัครไว้ติดตาม\n'
    '/myid - ดูรหัส LINE ของคุณ\n'
    '/ช่วย - ดูคำสั่ง'
)


def send_to_recruit2(command, detail, user_id, message_id):
    body = json.dumps(
        {'type': 'line.command', 'data': {'command': command, 'text': detail, 'userId': user_id}},
        ensure_ascii=False,
    ).encode('utf-8')
    timestamp = str(int(time.time()))
    delivery_id = 'line-' + message_id
    signed = (timestamp + '.' + delivery_id + '.').encode('utf-8') + body
    signature = hmac.new(OPENBOT_SECRET.encode('utf-8'), signed, hashlib.sha256).hexdigest()
    req = urllib.request.Request(OPENBOT_URL, data=body, method='POST', headers={
        'Content-Type': 'application/json',
        'User-Agent': 'jarvis-line-bot',
        'x-openbot-timestamp': timestamp,
        'x-openbot-delivery-id': delivery_id,
        'x-openbot-signature': 'sha256=' + signature,
    })
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.status
    except urllib.error.HTTPError as error:
        app.logger.warning('Recruit2 returned %s', error.code)
        return error.code
    except Exception as error:
        app.logger.warning('Recruit2 unreachable: %s', error)
        return None


def build_reply(text, user_id, message_id):
    if text == '/ช่วย':
        return HELP
    if text == '/myid':
        return 'รหัส LINE ของคุณ:\n' + user_id

    parts = text.split(maxsplit=1)
    first = parts[0] if parts else ''
    if first not in COMMANDS:
        return 'สวัสดีครับ พิมพ์ /ช่วย เพื่อดูคำสั่ง'
    if not OWNER_ID or user_id != OWNER_ID:
        return 'คำสั่งนี้ใช้ได้เฉพาะผู้ดูแลบอท'
    if len(parts) < 2:
        return 'กรุณาพิมพ์รายละเอียดต่อท้าย เช่น ' + first + ' พนักงานร้าน'
    if not OPENBOT_URL or not OPENBOT_SECRET:
        return 'ยังไม่ได้เชื่อมกับ Recruit2'

    status = send_to_recruit2(COMMANDS[first], parts[1].strip(), user_id, message_id)
    if status in (200, 202):
        return 'ส่งงานให้ Recruit2 แล้ว จะแจ้งผลกลับที่แชทนี้'
    if status == 503:
        return 'คอมที่รัน Recruit2 ปิดอยู่หรือไม่ว่าง ลองส่งใหม่ภายหลัง'
    return 'ส่งงานให้ Recruit2 ไม่สำเร็จ'


@app.route('/', methods=['GET'])
def hello():
    return 'LINE Bot JARVIS is running'


@app.route('/webhook', methods=['POST'])
def webhook():
    signature = request.headers.get('X-Line-Signature', '')
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'


@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    reply = build_reply(event.message.text.strip(), event.source.user_id, event.message.id)
    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 3000)), debug=False)
