import telebot
import requests
import base64
import json

BOT_TOKEN = '8710122054:AAE0TaqeM_8m3bGnprxphFgdpqTjVfjkuKA'
ADMIN_IDS = [7968501682, 8075598387] # Заміни 0 на другий ID

SERVER_IP = "94.23.168.153"
WEB_PORT = "22055"
RES_NAME = "fake_online"

MTA_USER = "dev"
MTA_PASS = "1304"

bot = telebot.TeleBot(BOT_TOKEN)

def send_to_mta(command, args):
    url = f"http://{SERVER_IP}:{WEB_PORT}/{RES_NAME}/call/runFromTelegram"
    auth_str = f"{MTA_USER}:{MTA_PASS}"
    auth_b64 = base64.b64encode(auth_str.encode('utf-8')).decode('utf-8')
    headers = {
        'Authorization': f'Basic {auth_b64}',
        'Content-Type': 'application/json; charset=utf-8'
    }
    try:
        response = requests.post(
            url, 
            json=[command, args], 
            headers=headers, 
            timeout=10
        )
        raw_response = response.content.decode('utf-8')
        try:
            parsed_json = json.loads(raw_response)
            if isinstance(parsed_json, list) and len(parsed_json) > 0:
                result = parsed_json[0]
            else:
                result = str(parsed_json)
        except:
            result = raw_response.replace('["', '').replace('"]', '').replace('\\"', '"')
        return result
    except Exception as e:
        return f"Помилка зв'язку з MTA: {e}"

@bot.message_handler(func=lambda message: True)
def handle_commands(message):
    if message.from_user.id not in ADMIN_IDS:
        return

    text = message.text.strip()
    if text.startswith('/'):
        parts = text[1:].split(maxsplit=1)
        cmd = parts[0]
        args = parts[1] if len(parts) > 1 else ""
        bot.send_message(message.chat.id, f"Відправка: {cmd} {args}")
        response_text = send_to_mta(cmd, args)
        bot.send_message(message.chat.id, f"Відповідь сервера:\n{response_text}")

if __name__ == "__main__":
    bot.polling(none_stop=True)
