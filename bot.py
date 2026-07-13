import asyncio, os, json, random, time, logging
from pyrogram import Client, filters
from pyrogram.enums import ChatAction
import aiohttp

logging.getLogger("pyrogram").setLevel(logging.ERROR)

API_ID = 37927018
API_HASH = "040dd6ca2c7e27ffc36e96b90d502251"
GROQ_KEY = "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"

# Удаляем старую сессию при запуске
if os.path.exists("my_account.session"):
    os.remove("my_account.session")

app = Client("my_account", api_id=API_ID, api_hash=API_HASH)

STYLES_FILE = "styles.json"

def load_styles():
    if os.path.exists(STYLES_FILE):
        with open(STYLES_FILE) as f:
            return json.load(f)
    return {}

def save_styles(styles):
    with open(STYLES_FILE, "w") as f:
        json.dump(styles, f, indent=2)

# ==================== ПАЦАНСКИЕ ОТВЕТЫ ====================
WORDS = [
    "сука", "бля", "пидор", "нахуй", "ебать", "заебал", "пиздец", "гондон",
    "лох", "чмо", "мудак", "хуйло", "шлюха", "пидр", "овца", "козёл",
    "иди нахуй", "пошёл нахуй", "соси хуй", "отсоси", "завали ебало",
    "здарова, братан", "как жизнь, кент?", "чё там, пацан?",
    "нормально, а ты чё?", "всё пучком", "жиза, братан",
    "красава", "топ", "имба", "бомба", "огонь", "труба", "хайп", "флекс",
]

# ==================== АНАЛИЗ ПЕРЕПИСКИ (ИСПРАВЛЕННЫЙ) ====================
async def analyze_style(client, user_id):
    try:
        me = await client.get_me()
        messages = []
        
        # Получаем сообщения без limit (по умолчанию 100)
        msgs = await client.get_messages(user_id)
        for msg in msgs:
            if msg and msg.text:
                if msg.from_user and msg.from_user.id == me.id:
                    messages.append(f"Я: {msg.text}")
                else:
                    messages.append(f"Он: {msg.text}")
        
        if len(messages) < 5:
            return None
        
        styles = load_styles()
        styles[str(user_id)] = messages[-30:]
        save_styles(styles)
        print(f"✅ Проанализировано {len(messages)} сообщений")
        return messages[-20:]
    except Exception as e:
        print(f"❌ Ошибка анализа: {e}")
        return None

def get_style(user_id):
    styles = load_styles()
    return styles.get(str(user_id), [])

# ==================== НЕЙРОНКА ====================
async def get_ai_reply(message, history):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROQ_KEY}",
        "Content-Type": "application/json"
    }
    
    history_text = ""
    if history:
        history_text = "Вот твои сообщения с этим человеком. Отвечай так же:\n" + "\n".join(history[-15:])
    
    data = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": f"""Ты пацан с района. Отвечай коротко, дерзко, без воды.
            Используй мат, сленг, короткие фразы.
            Не задавай вопросы про погоду, не будь вежливым.
            Не объясняй, не задавай лишних вопросов.
            Отвечай как друган, с которым общаешься каждый день.
            {history_text}"""},
            {"role": "user", "content": message}
        ],
        "temperature": 0.9,
        "max_tokens": 60
    }
    
    try:
        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, headers=headers, json=data) as response:
                if response.status == 200:
                    result = await response.json()
                    return result["choices"][0]["message"]["content"].strip()
                return None
    except Exception as e:
        print(f"❌ Нейронка: {e}")
        return None

# ==================== ОБРАБОТЧИК ====================
@app.on_message(filters.private & filters.text)
async def handle_message(client, msg):
    if msg.outgoing:
        return

    user_id = msg.from_user.id
    text = msg.text.strip()
    
    print(f"📩 [{user_id}]: {text}")

    history = get_style(user_id)
    if not history:
        print("🔍 Анализирую переписку...")
        history = await analyze_style(client, user_id)

    try:
        await client.send_chat_action(user_id, ChatAction.TYPING)
    except:
        pass

    reply = await get_ai_reply(text, history)

    if not reply or len(reply) > 100:
        reply = random.choice(WORDS)
        print("💡 Запасной ответ")
    else:
        print(f"🧠 {reply}")

    await asyncio.sleep(random.uniform(0.3, 1.0))
    await msg.reply(reply)
    print(f"✅ Отправлено")

# ==================== ЗАПУСК ====================
if __name__ == "__main__":
    print("=" * 50)
    print("🤖 ПАЦАНСКИЙ БОТ ЗАПУЩЕН!")
    print("📌 Анализирует переписку и отвечает коротко и дерзко")
    print("=" * 50)
    app.run()
