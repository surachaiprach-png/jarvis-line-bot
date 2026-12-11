from flask import Flask,request,abort
from linebot import LineBotApi,WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent,TextMessage,TextSendMessage
import os
from dotenv import load_dotenv
load_dotenv()
app=Flask(__name__)
LINE_CHANNEL_SECRET=os.getenv('LINE_CHANNEL_SECRET')
LINE_CHANNEL_ACCESS_TOKEN=os.getenv('LINE_CHANNEL_ACCESS_TOKEN')
line_bot_api=LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler=WebhookHandler(LINE_CHANNEL_SECRET)
@app.route('/',methods=['GET'])
def hello():return 'OK'
@app.route('/webhook',methods=['POST'])
def webhook():
 signature=request.headers.get('X-Line-Signature')
 body=request.get_data(as_text=True)
 try:handler.handle(body,signature)
 except InvalidSignatureError:abort(400)
 return 'OK'
@handler.add(MessageEvent,message=TextMessage)
def handle_message(event):
 text=event.message.text.strip()
 reply='Hello'
 line_bot_api.reply_message(event.reply_token,TextSendMessage(text=reply))
if __name__=='__main__':
 app.run(host='0.0.0.0',port=int(os.getenv('PORT',3000)),debug=False)
