from urllib.parse import quote
import json
import os
import random
import threading
import time
import telebot
from telebot import types

TOKEN = "9076655464:AAFajceXoweP0B0xWbmqo4lL4o5AgkLv71s"
BOT_USERNAME = "archa_new_bot"
BASE_WEB_APP_URL = "https://sherozbeknormatov777-create.github.io/archa-app/"
DATA_FILE = "users_data.json"

bot = telebot.TeleBot(TOKEN, threaded=True, num_threads=4)
file_lock = threading.Lock()

QUESTIONS = [
    ("✨ 1/10 • Yangi yil kechasini eng zo‘r qanday o‘tkazasan?", ["🎉 Do‘stlar davrasida", "🏠 Uyda shinam muhitda", "✈️ Sayohatda / tashqarida"]),
    ("🎁 2/10 • Seningcha, eng zo‘r Yangi yil sovg‘asi qaysi?", ["🕵️‍♂️ Kutilmagan sirli sovg‘a", "⚡ Foydali gadjet / narsa", "🏔 Unutilmas sayohat"]),
    ("❄️ 3/10 • Qish faslining qaysi jihati yuragingga yaqin?", ["☃️ Qorli manzara va sovuq havo", "☕️ Issiq choy va chiroqlar", "🎆 Bayramona shovqin-kayfiyat"]),
    ("🍊 4/10 • Yangi yil dasturxonida sening sevimli narsang?", ["🍫 Shirinlik va mandarinlar", "🍲 Issiq ovqat va salatlar", "🍵 Issiq ichimlik / kofe"]),
    ("🚀 5/10 • 2027-yilda nimani kuchli portlatmoqchisan?", ["📚 O‘qish / karyera va o‘sish", "💪 Sog‘lik va o‘z ustida ishlash", "🔥 Yangi loyiha va sarguzasht"]),
    ("🕛 6/10 • Soat 00:00 bong urganda birinchi nima qilasan?", ["🌟 Kuchli tilak niyat qilaman", "❤️ Yaqinlarni tabriklayman", "🥳 Bayramni qizg‘in nishonlayman"]),
    ("🎶 7/10 • Yangi yil kayfiyatini nima birdan ko‘taradi?", ["🎧 Zo‘r musiqa va ritm", "💡 Chiroqlar va yaltiroq bezaklar", "😂 Do‘stlar bilan hazil-huzul"]),
    ("⏳ 8/10 • Agar vaqt mashinasi bo‘lsa, qayerga ucharding?", ["📸 Eng baxtli o‘tmish kuniga", "🔮 2027-yil kelajakka", "❄️ Shu onning o‘zi zo‘r"]),
    ("🎨 9/10 • Qaysi rang 2027-yil archaning bosh rangi bo‘lsin?", ["🎄 Zumrad yashil / Oltin", "🌌 Tungi ko‘k / Kumush", "❤️ Yorqin qizil / Binafsha"]),
    ("💌 10/10 • Yangi yil tilagini qanday qoldirgan bo‘larding?", ["🏺 Kapsulaga sir qilib", "✍️ Samimiy dil so‘zi bilan", "😜 Hazil va quvnoq satr bilan"]),
]

MYSTERY_GIFTS = [
    {"id": "crystal2027", "code": "CRYSTAL-2027", "title": "🔮 Sirli Muz Kristali", "secret": "2027-yilda kutilmagan joydan senga omadli imkoniyat keladi — tayyor tur!"},
    {"id": "santakey", "code": "SANTA-KEY", "title": "🗝 Qorboboning Maxfiy Kaliti", "secret": "Sen ko‘zlagan katta maqsadga olib boruvchi eshik shu yil ochiladi!"},
    {"id": "goldenstar", "code": "GOLDEN-STAR", "title": "🌟 Oltin Archa Yulduzi", "secret": "Har harakating va g‘oyang 2027-yilda o‘z mevasini beradi!"},
    {"id": "capsulex", "code": "CAPSULE-X", "title": "⏳ 2027 Maxfiy Kapsulasi", "secret": "Yil o‘rtasida senga juda yoqimli va kutilmagan yangilik keladi — sir saqla!"},
]

TEASER_TEMPLATES = [
    "👀❄️ *To‘xta, bu nima bo‘ldi?!*\nSenga atab *2027-yilgi sirli archa va yopiq kapsula* tayyorlab qo‘yishibdi...\nIchida nima borligini faqat kirgan odam ko‘ra oladi 👀🎁\n\n👉 Kirib ko‘r: {link}",
    "🎄🤫 *Senga kichik bir sir bor...*\nKimdir 2027-yil uchun o‘ziga xos *archa* yasadi va ichiga *sirli sovg‘a* yashirdi.\nPastdagi havola orqali kirib tekshir 👇🔥\n\n{link}",
    "🎁⚡ *Kutilmagan 2027 taklifi!*\nSenga maxfiy sovg‘a kapsulasi va shaxsiy archa yuborildi.\nKir va o‘z ulushingni ol! ❄️✨\n\n{link}",
]

REMINDER_MESSAGES = [
    "❄️ *Archangdagi bezaklar seni sog‘inib qoldi!*\nDo‘stlaring natijani yangilab ketmasidan, kirib o‘z rekordingni tekshir-chi 😉",
    "🎯 *10 ta savolda kim zo‘rroq?*\nHozir kirib natijangni yangila va bellashuvda oldinga chiq! 🎄",
    "🎁 *Yangi yil kapsulasi va bezaklar kutib turibdi!*\nBir daqiqaga kirib archangni yana bitta yangi bezak bilan boyit ✨",
]


def default_user(uid, name="Do'stim"):
    now = int(time.time())
    return {
        "uid": int(uid),
        "name": name,
        "answers": {},
        "quiz_correct": 0,
        "best_score": 0,
        "rival_name": "",
        "rival_score": 0,
        "rival_owner_id": None,
        "tree_ready": False,
        "toys": 3,
        "wishes": 2,
        "gift": None,
        "gift_opened": False,
        "teaser_idx": 0,
        "guests": [],
        "last_active_ts": now,
        "last_reminder_ts": now,
        "reminders_enabled": True,
    }


def load_users():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
            return {int(k): v for k, v in raw.items()}
    except Exception:
        return {}


def save_users():
    with file_lock:
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(users, f, ensure_ascii=False, indent=2)
        except Exception:
            pass


users = load_users()


def get_u(uid, name=None):
    uid = int(uid)
    now = int(time.time())
    if uid not in users:
        users[uid] = default_user(uid, name or "Do'stim")
        save_users()
    else:
        u = users[uid]
        u.setdefault("best_score", 0)
        u.setdefault("rival_name", "")
        u.setdefault("rival_score", 0)
        u.setdefault("rival_owner_id", None)
        u.setdefault("quiz_correct", 0)
        u.setdefault("guests", [])
        u.setdefault("last_active_ts", now)
        u.setdefault("last_reminder_ts", now)
        u.setdefault("reminders_enabled", True)
        if name and name != "Do'stim":
            u["name"] = name
        u["last_active_ts"] = now
    return users[uid]


def build_web_app_url(viewer_id, owner_id=None):
    target_id = int(owner_id) if owner_id else int(viewer_id)
    u = get_u(target_id)
    viewer = get_u(viewer_id)

    gift_id = u["gift"]["id"] if u.get("gift") else "none"
    opened = "1" if u.get("gift_opened") else "0"
    guests_str = ",".join(u["guests"][-10:])

    params = (
        f"?uid={target_id}"
        f"&viewer={viewer_id}"
        f"&owner_name={quote(u['name'])}"
        f"&viewer_name={quote(viewer['name'])}"
        f"&toys={u['toys']}"
        f"&wishes={u['wishes']}"
        f"&best_score={u['best_score']}"
        f"&rival_name={quote(u['rival_name'])}"
        f"&rival_score={u['rival_score']}"
        f"&gift={quote(gift_id)}"
        f"&opened={opened}"
        f"&guests={quote(guests_str)}"
    )
    return BASE_WEB_APP_URL + params


def main_kb(uid):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(
        types.KeyboardButton(
            text="🎄 Mening Archamni Ochish",
            web_app=types.WebAppInfo(build_web_app_url(uid)),
        )
    )
    kb.row(
        types.KeyboardButton(text="✨ Yangi archa yaratish"),
        types.KeyboardButton(text="⚔️ Bellashuv holati"),
    )
    kb.row(
        types.KeyboardButton(text="🎁 Yangi yil sovg'asi"),
        types.KeyboardButton(text="🔗 Ulashish matni"),
    )
    return kb


def question_kb(q_idx):
    _, opts = QUESTIONS[q_idx]
    ikb = types.InlineKeyboardMarkup()
    for i, opt in enumerate(opts):
        ikb.add(types.InlineKeyboardButton(text=opt, callback_data=f"ans:{q_idx}:{i}"))
    return ikb


def send_question(chat_id, uid, q_idx):
    q_text, _ = QUESTIONS[q_idx]
    bot.send_message(
        chat_id,
        f"🎄 *Shaxsiy Archa Yaratish*\n\n*{q_text}*\nO‘zingga yoqqan variantni tanla 👇",
        parse_mode="Markdown",
        reply_markup=question_kb(q_idx),
    )


def get_share_payload(uid):
    u = get_u(uid)
    share_link = f"https://t.me/{BOT_USERNAME}?start=tree_{uid}"
    template = TEASER_TEMPLATES[u["teaser_idx"] % len(TEASER_TEMPLATES)]
    teaser_text = template.format(link=share_link)
    return share_link, teaser_text


def send_duel_status(chat_id, uid):
    u = get_u(uid)
    rival_line = (
        f"🆚 Raqibing: *{u['rival_name']}* — *{u['rival_score']}/10*"
        if u.get("rival_name")
        else "🆚 Hali raqib natijasi yo‘q — havolani do‘stingga yubor!"
    )
    bot.send_message(
        chat_id,
        f"⚔️ *Natijani Yangilash Bellashuvi*\n\n"
        f"🏆 Sening eng yaxshi natijang: *{u['best_score']}/10*\n"
        f"{rival_line}\n"
        f"🎄 Archangdagi bezaklar: *{u['toys']} ta*",
        parse_mode="Markdown",
        reply_markup=main_kb(uid),
    )


@bot.message_handler(commands=["start"])
def start(message):
    uid = message.from_user.id
    name = message.from_user.first_name or "Do'stim"
    viewer = get_u(uid, name)

    parts = message.text.split()
    if len(parts) > 1 and parts[1].startswith("tree_"):
        try:
            owner_id = int(parts[1].replace("tree_", ""))
            if owner_id != uid and owner_id in users:
                owner = get_u(owner_id)
                if name not in owner["guests"]:
                    owner["guests"].append(name)
                    owner["toys"] += 1
                    try:
                        bot.send_message(
                            owner_id,
                            f"🎉 *Yangi mehmon!* Do‘sting *{name}* sening archangga kirdi va +1 bezak qo‘shdi! 🎄",
                            parse_mode="Markdown",
                        )
                    except Exception:
                        pass

                viewer["rival_name"] = owner["name"]
                viewer["rival_owner_id"] = owner_id
                save_users()

                ikb = types.InlineKeyboardMarkup()
                ikb.add(
                    types.InlineKeyboardButton(
                        text=f"🎄 {owner['name']}ning Archasini Ochish",
                        web_app=types.WebAppInfo(build_web_app_url(uid, owner_id)),
                    )
                )
                bot.send_message(
                    message.chat.id,
                    f"👀⚔️ *Salom, {name}!*\n\nSen do‘sting *{owner['name']}* yuborgan 2027 archasiga kirding!\n"
                    f"Uning eng yaxshi natijasi: *{owner['best_score']}/10*.\n"
                    "Pastdan archasini ko‘r yoki *«✨ Yangi archa yaratish»* ni bosib o‘z natijangni ko‘rsat 👇",
                    parse_mode="Markdown",
                    reply_markup=ikb,
                )
                bot.send_message(message.chat.id, "👇 Asosiy menyu:", reply_markup=main_kb(uid))
                return
        except ValueError:
            pass

    save_users()
    bot.send_message(
        message.chat.id,
        f"❄️ *Salom, {name}!* 2027-yil archa olamiga xush kelibsiz!\n\n"
        "• ✨ *Yangi archa yaratish* — 10 ta savolga javob berib natija yangilash\n"
        "• ⚔️ *Bellashuv holati* — sening va do‘stingning natijalarini solishtirish\n"
        "• 🎁 *Yangi yil sovg'asi* — sirli kapsula\n"
        "• 🔗 *Ulashish matni* — do‘stni archaga chorlash",
        parse_mode="Markdown",
        reply_markup=main_kb(uid),
    )


@bot.message_handler(func=lambda m: isinstance(m.text, str))
def router(message):
    uid = message.from_user.id
    name = message.from_user.first_name or "Do'stim"
    u = get_u(uid, name)
    txt = message.text.strip()

    if "Yangi archa yaratish" in txt:
        u["answers"] = {}
        u["quiz_correct"] = 0
        u["tree_ready"] = False
        save_users()
        bot.send_message(
            message.chat.id,
            "✨❄️ *Bellashuv va archa yaratish boshlandi!* 🎄✨\n\n"
            "10 ta savolga variant tanla — oxirida natijang hisoblanadi va rekording yangilanadi! 👇",
            parse_mode="Markdown",
            reply_markup=main_kb(uid),
        )
        send_question(message.chat.id, uid, 0)
        return

    if "Bellashuv holati" in txt:
        save_users()
        send_duel_status(message.chat.id, uid)
        return

    if "Yangi yil sovg" in txt:
        gift = random.choice(MYSTERY_GIFTS)
        u["gift"] = gift
        u["gift_opened"] = False
        u["wishes"] += 1
        save_users()

        ikb = types.InlineKeyboardMarkup()
        ikb.add(types.InlineKeyboardButton(text="🔓 Sirli Sovg‘ani Ochish", callback_data="open_gift"))
        ikb.add(
            types.InlineKeyboardButton(
                text="🎄 Web Ichida Ham Ko‘rish",
                web_app=types.WebAppInfo(build_web_app_url(uid)),
            )
        )

        bot.send_message(
            message.chat.id,
            "🎁✨ *SIRLI YANGI YIL SOVG‘ASI KELDI!* ✨🎁\n\n"
            "Kapsula ichida seni nima kutayotgani hozircha *maxfiy*...\n"
            f"🔑 Kapsula kodi: `{gift['code']}`\n\n"
            "Pastdan *«🔓 Sirli Sovg‘ani Ochish»* ni bos yoki *Web ichida* birga och 👇",
            parse_mode="Markdown",
            reply_markup=ikb,
        )
        return

    if "Ulashish matni" in txt:
        share_link, teaser_text = get_share_payload(uid)
        holat = "✅ 10/10 savol tugallangan" if u["tree_ready"] else "⏳ Hali 10 ta savol tugallanmagan"
        save_users()

        ikb = types.InlineKeyboardMarkup()
        ikb.add(
            types.InlineKeyboardButton(
                text="📤 Do‘stga Yuborish",
                switch_inline_query=teaser_text,
            )
        )
        ikb.add(
            types.InlineKeyboardButton(
                text="🔄 Boshqa Matn",
                callback_data="rotate_teaser",
            )
        )

        bot.send_message(
            message.chat.id,
            f"🎄 *Do‘stni Archaga Chorlash* ({holat})\n\n"
            f"{teaser_text}\n\n"
            f"🔗 Havola: {share_link}",
            parse_mode="Markdown",
            reply_markup=ikb,
        )
        return

    save_users()
    bot.send_message(message.chat.id, "🎄 Pastdagi tugmalardan foydalaning:", reply_markup=main_kb(uid))


@bot.callback_query_handler(func=lambda c: True)
def callbacks(call):
    uid = call.from_user.id
    name = call.from_user.first_name or "Do'stim"
    u = get_u(uid, name)
    data = call.data or ""

    if data == "rotate_teaser":
        u["teaser_idx"] += 1
        save_users()
        share_link, teaser_text = get_share_payload(uid)

        ikb = types.InlineKeyboardMarkup()
        ikb.add(
            types.InlineKeyboardButton(
                text="📤 Do‘stga Yuborish",
                switch_inline_query=teaser_text,
            )
        )
        ikb.add(
            types.InlineKeyboardButton(
                text="🔄 Boshqa Matn",
                callback_data="rotate_teaser",
            )
        )

        bot.answer_callback_query(call.id, "✨ Yangi matn!")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"🎄 *Do‘stni Archaga Chorlash*\n\n"
                 f"{teaser_text}\n\n"
                 f"🔗 Havola: {share_link}",
            parse_mode="Markdown",
            reply_markup=ikb,
        )
        return

    if data == "open_gift":
        gift = u.get("gift")
        if not gift:
            bot.answer_callback_query(call.id, "Avval «🎁 Yangi yil sovg'asi» tugmasini bosing!", show_alert=True)
            return

        u["gift_opened"] = True
        u["toys"] += 1
        save_users()

        ikb = types.InlineKeyboardMarkup()
        ikb.add(
            types.InlineKeyboardButton(
                text="🎄 Web Ichida Sovg‘a Bilan Ochish",
                web_app=types.WebAppInfo(build_web_app_url(uid)),
            )
        )

        bot.answer_callback_query(call.id, "🎉 Sirli sovg‘a ochildi!")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"🎊🎁 *SIRLI SOVG‘A OCHILDI!* 🎁🎊\n\n"
                 f"Senga tushdi: *{gift['title']}*\n"
                 f"Kod: `{gift['code']}`\n\n"
                 f"💌 *Maxfiy xabar:*\n_{gift['secret']}_\n\n"
                 f"✨ Archangga yana *+1 bezak* qo‘shildi!",
            parse_mode="Markdown",
            reply_markup=ikb,
        )
        return

    if data.startswith("ans:"):
        _, q_str, opt_str = data.split(":")
        q_idx = int(q_str)
        opt_idx = int(opt_str)

        q_text, opts = QUESTIONS[q_idx]
        chosen_opt = opts[opt_idx]
        u["answers"][q_idx] = chosen_opt
        if opt_idx == 0:
            u["quiz_correct"] += 1
        u["toys"] += 1
        save_users()

        bot.answer_callback_query(call.id, f"Tanlandi: {chosen_opt}")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"✅ *{q_text}*\n👉 *{chosen_opt}*  _(+1 bezak)_",
            parse_mode="Markdown",
        )

        if q_idx + 1 < len(QUESTIONS):
            send_question(call.message.chat.id, uid, q_idx + 1)
        else:
            final_score = u["quiz_correct"]
            improved = final_score > u["best_score"]
            if improved:
                u["best_score"] = final_score
            u["tree_ready"] = True

            owner_id = u.get("rival_owner_id")
            if owner_id and owner_id in users and owner_id != uid:
                owner = get_u(owner_id)
                owner["rival_name"] = name
                owner["rival_score"] = max(owner.get("rival_score", 0), final_score)
                try:
                    bot.send_message(
                        owner_id,
                        f"⚔️ *Bellashuv yangilandi!* *{name}* 10 ta savoldan *{final_score}/10* natija ko‘rsatdi!\n"
                        f"Sening eng yaxshi natijang: *{owner['best_score']}/10*. Qani, natijangni yangilab ko‘r-chi! 🔥",
                        parse_mode="Markdown",
                    )
                except Exception:
                    pass

            save_users()
            share_link, teaser_text = get_share_payload(uid)
            rekord_matn = "🔥 *YANGI SHAXSIY REKORD!* " if improved else ""

            ikb = types.InlineKeyboardMarkup()
            ikb.add(
                types.InlineKeyboardButton(
                    text="📤 Do‘stga Yuborish",
                    switch_inline_query=teaser_text,
                )
            )
            ikb.add(
                types.InlineKeyboardButton(
                    text="🎄 Shaxsiy Archamni Web’da Ochish",
                    web_app=types.WebAppInfo(build_web_app_url(uid)),
                )
            )

            bot.send_message(
                call.message.chat.id,
                f"🎄✨ *10 ta savol yakunlandi!* ✨🎄\n\n"
                f"{rekord_matn}Joriy natija: *{final_score}/10* | Eng yaxshi natija: *{u['best_score']}/10*\n\n"
                f"{teaser_text}\n\n"
                f"Havola: {share_link}",
                parse_mode="Markdown",
                reply_markup=ikb,
            )


def reminder_worker():
    idle_seconds = 12 * 3600
    cooldown_seconds = 24 * 3600
    while True:
        time.sleep(1800)
        now = int(time.time())
        snapshot = list(users.items())
        for uid, u in snapshot:
            if not u.get("reminders_enabled", True):
                continue
            last_active = u.get("last_active_ts", now)
            last_rem = u.get("last_reminder_ts", now)
            if (now - last_active) >= idle_seconds and (now - last_rem) >= cooldown_seconds:
                msg = random.choice(REMINDER_MESSAGES)
                try:
                    bot.send_message(uid, msg, parse_mode="Markdown", reply_markup=main_kb(uid))
                    u["last_reminder_ts"] = now
                    save_users()
                except Exception:
                    pass


threading.Thread(target=reminder_worker, daemon=True).start()
print("Yakuniy Archa bot ishga tushdi...")
bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)from urllib.parse import quote
import json
import os
import random
import threading
import time
import telebot
from telebot import types

TOKEN = "9076655464:AAFajceXoweP0B0xWbmqo4lL4o5AgkLv71s"
BOT_USERNAME = "archa_new_bot"
BASE_WEB_APP_URL = "https://sherozbeknormatov777-create.github.io/archa-app/"
DATA_FILE = "users_data.json"

bot = telebot.TeleBot(TOKEN, threaded=True, num_threads=4)
file_lock = threading.Lock()

QUESTIONS = [
    ("✨ 1/10 • Yangi yil kechasini eng zo‘r qanday o‘tkazasan?", ["🎉 Do‘stlar davrasida", "🏠 Uyda shinam muhitda", "✈️ Sayohatda / tashqarida"]),
    ("🎁 2/10 • Seningcha, eng zo‘r Yangi yil sovg‘asi qaysi?", ["🕵️‍♂️ Kutilmagan sirli sovg‘a", "⚡ Foydali gadjet / narsa", "🏔 Unutilmas sayohat"]),
    ("❄️ 3/10 • Qish faslining qaysi jihati yuragingga yaqin?", ["☃️ Qorli manzara va sovuq havo", "☕️ Issiq choy va chiroqlar", "🎆 Bayramona shovqin-kayfiyat"]),
    ("🍊 4/10 • Yangi yil dasturxonida sening sevimli narsang?", ["🍫 Shirinlik va mandarinlar", "🍲 Issiq ovqat va salatlar", "🍵 Issiq ichimlik / kofe"]),
    ("🚀 5/10 • 2027-yilda nimani kuchli portlatmoqchisan?", ["📚 O‘qish / karyera va o‘sish", "💪 Sog‘lik va o‘z ustida ishlash", "🔥 Yangi loyiha va sarguzasht"]),
    ("🕛 6/10 • Soat 00:00 bong urganda birinchi nima qilasan?", ["🌟 Kuchli tilak niyat qilaman", "❤️ Yaqinlarni tabriklayman", "🥳 Bayramni qizg‘in nishonlayman"]),
    ("🎶 7/10 • Yangi yil kayfiyatini nima birdan ko‘taradi?", ["🎧 Zo‘r musiqa va ritm", "💡 Chiroqlar va yaltiroq bezaklar", "😂 Do‘stlar bilan hazil-huzul"]),
    ("⏳ 8/10 • Agar vaqt mashinasi bo‘lsa, qayerga ucharding?", ["📸 Eng baxtli o‘tmish kuniga", "🔮 2027-yil kelajakka", "❄️ Shu onning o‘zi zo‘r"]),
    ("🎨 9/10 • Qaysi rang 2027-yil archaning bosh rangi bo‘lsin?", ["🎄 Zumrad yashil / Oltin", "🌌 Tungi ko‘k / Kumush", "❤️ Yorqin qizil / Binafsha"]),
    ("💌 10/10 • Yangi yil tilagini qanday qoldirgan bo‘larding?", ["🏺 Kapsulaga sir qilib", "✍️ Samimiy dil so‘zi bilan", "😜 Hazil va quvnoq satr bilan"]),
]

MYSTERY_GIFTS = [
    {"id": "crystal2027", "code": "CRYSTAL-2027", "title": "🔮 Sirli Muz Kristali", "secret": "2027-yilda kutilmagan joydan senga omadli imkoniyat keladi — tayyor tur!"},
    {"id": "santakey", "code": "SANTA-KEY", "title": "🗝 Qorboboning Maxfiy Kaliti", "secret": "Sen ko‘zlagan katta maqsadga olib boruvchi eshik shu yil ochiladi!"},
    {"id": "goldenstar", "code": "GOLDEN-STAR", "title": "🌟 Oltin Archa Yulduzi", "secret": "Har harakating va g‘oyang 2027-yilda o‘z mevasini beradi!"},
    {"id": "capsulex", "code": "CAPSULE-X", "title": "⏳ 2027 Maxfiy Kapsulasi", "secret": "Yil o‘rtasida senga juda yoqimli va kutilmagan yangilik keladi — sir saqla!"},
]

TEASER_TEMPLATES = [
    "👀❄️ *To‘xta, bu nima bo‘ldi?!*\nSenga atab *2027-yilgi sirli archa va yopiq kapsula* tayyorlab qo‘yishibdi...\nIchida nima borligini faqat kirgan odam ko‘ra oladi 👀🎁\n\n👉 Kirib ko‘r: {link}",
    "🎄🤫 *Senga kichik bir sir bor...*\nKimdir 2027-yil uchun o‘ziga xos *archa* yasadi va ichiga *sirli sovg‘a* yashirdi.\nPastdagi havola orqali kirib tekshir 👇🔥\n\n{link}",
    "🎁⚡ *Kutilmagan 2027 taklifi!*\nSenga maxfiy sovg‘a kapsulasi va shaxsiy archa yuborildi.\nKir va o‘z ulushingni ol! ❄️✨\n\n{link}",
]

REMINDER_MESSAGES = [
    "❄️ *Archangdagi bezaklar seni sog‘inib qoldi!*\nDo‘stlaring natijani yangilab ketmasidan, kirib o‘z rekordingni tekshir-chi 😉",
    "🎯 *10 ta savolda kim zo‘rroq?*\nHozir kirib natijangni yangila va bellashuvda oldinga chiq! 🎄",
    "🎁 *Yangi yil kapsulasi va bezaklar kutib turibdi!*\nBir daqiqaga kirib archangni yana bitta yangi bezak bilan boyit ✨",
]


def default_user(uid, name="Do'stim"):
    now = int(time.time())
    return {
        "uid": int(uid),
        "name": name,
        "answers": {},
        "quiz_correct": 0,
        "best_score": 0,
        "rival_name": "",
        "rival_score": 0,
        "rival_owner_id": None,
        "tree_ready": False,
        "toys": 3,
        "wishes": 2,
        "gift": None,
        "gift_opened": False,
        "teaser_idx": 0,
        "guests": [],
        "last_active_ts": now,
        "last_reminder_ts": now,
        "reminders_enabled": True,
    }


def load_users():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
            return {int(k): v for k, v in raw.items()}
    except Exception:
        return {}


def save_users():
    with file_lock:
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(users, f, ensure_ascii=False, indent=2)
        except Exception:
            pass


users = load_users()


def get_u(uid, name=None):
    uid = int(uid)
    now = int(time.time())
    if uid not in users:
        users[uid] = default_user(uid, name or "Do'stim")
        save_users()
    else:
        u = users[uid]
        u.setdefault("best_score", 0)
        u.setdefault("rival_name", "")
        u.setdefault("rival_score", 0)
        u.setdefault("rival_owner_id", None)
        u.setdefault("quiz_correct", 0)
        u.setdefault("guests", [])
        u.setdefault("last_active_ts", now)
        u.setdefault("last_reminder_ts", now)
        u.setdefault("reminders_enabled", True)
        if name and name != "Do'stim":
            u["name"] = name
        u["last_active_ts"] = now
    return users[uid]


def build_web_app_url(viewer_id, owner_id=None):
    target_id = int(owner_id) if owner_id else int(viewer_id)
    u = get_u(target_id)
    viewer = get_u(viewer_id)

    gift_id = u["gift"]["id"] if u.get("gift") else "none"
    opened = "1" if u.get("gift_opened") else "0"
    guests_str = ",".join(u["guests"][-10:])

    params = (
        f"?uid={target_id}"
        f"&viewer={viewer_id}"
        f"&owner_name={quote(u['name'])}"
        f"&viewer_name={quote(viewer['name'])}"
        f"&toys={u['toys']}"
        f"&wishes={u['wishes']}"
        f"&best_score={u['best_score']}"
        f"&rival_name={quote(u['rival_name'])}"
        f"&rival_score={u['rival_score']}"
        f"&gift={quote(gift_id)}"
        f"&opened={opened}"
        f"&guests={quote(guests_str)}"
    )
    return BASE_WEB_APP_URL + params


def main_kb(uid):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(
        types.KeyboardButton(
            text="🎄 Mening Archamni Ochish",
            web_app=types.WebAppInfo(build_web_app_url(uid)),
        )
    )
    kb.row(
        types.KeyboardButton(text="✨ Yangi archa yaratish"),
        types.KeyboardButton(text="⚔️ Bellashuv holati"),
    )
    kb.row(
        types.KeyboardButton(text="🎁 Yangi yil sovg'asi"),
        types.KeyboardButton(text="🔗 Ulashish matni"),
    )
    return kb


def question_kb(q_idx):
    _, opts = QUESTIONS[q_idx]
    ikb = types.InlineKeyboardMarkup()
    for i, opt in enumerate(opts):
        ikb.add(types.InlineKeyboardButton(text=opt, callback_data=f"ans:{q_idx}:{i}"))
    return ikb


def send_question(chat_id, uid, q_idx):
    q_text, _ = QUESTIONS[q_idx]
    bot.send_message(
        chat_id,
        f"🎄 *Shaxsiy Archa Yaratish*\n\n*{q_text}*\nO‘zingga yoqqan variantni tanla 👇",
        parse_mode="Markdown",
        reply_markup=question_kb(q_idx),
    )


def get_share_payload(uid):
    u = get_u(uid)
    share_link = f"https://t.me/{BOT_USERNAME}?start=tree_{uid}"
    template = TEASER_TEMPLATES[u["teaser_idx"] % len(TEASER_TEMPLATES)]
    teaser_text = template.format(link=share_link)
    return share_link, teaser_text


def send_duel_status(chat_id, uid):
    u = get_u(uid)
    rival_line = (
        f"🆚 Raqibing: *{u['rival_name']}* — *{u['rival_score']}/10*"
        if u.get("rival_name")
        else "🆚 Hali raqib natijasi yo‘q — havolani do‘stingga yubor!"
    )
    bot.send_message(
        chat_id,
        f"⚔️ *Natijani Yangilash Bellashuvi*\n\n"
        f"🏆 Sening eng yaxshi natijang: *{u['best_score']}/10*\n"
        f"{rival_line}\n"
        f"🎄 Archangdagi bezaklar: *{u['toys']} ta*",
        parse_mode="Markdown",
        reply_markup=main_kb(uid),
    )


@bot.message_handler(commands=["start"])
def start(message):
    uid = message.from_user.id
    name = message.from_user.first_name or "Do'stim"
    viewer = get_u(uid, name)

    parts = message.text.split()
    if len(parts) > 1 and parts[1].startswith("tree_"):
        try:
            owner_id = int(parts[1].replace("tree_", ""))
            if owner_id != uid and owner_id in users:
                owner = get_u(owner_id)
                if name not in owner["guests"]:
                    owner["guests"].append(name)
                    owner["toys"] += 1
                    try:
                        bot.send_message(
                            owner_id,
                            f"🎉 *Yangi mehmon!* Do‘sting *{name}* sening archangga kirdi va +1 bezak qo‘shdi! 🎄",
                            parse_mode="Markdown",
                        )
                    except Exception:
                        pass

                viewer["rival_name"] = owner["name"]
                viewer["rival_owner_id"] = owner_id
                save_users()

                ikb = types.InlineKeyboardMarkup()
                ikb.add(
                    types.InlineKeyboardButton(
                        text=f"🎄 {owner['name']}ning Archasini Ochish",
                        web_app=types.WebAppInfo(build_web_app_url(uid, owner_id)),
                    )
                )
                bot.send_message(
                    message.chat.id,
                    f"👀⚔️ *Salom, {name}!*\n\nSen do‘sting *{owner['name']}* yuborgan 2027 archasiga kirding!\n"
                    f"Uning eng yaxshi natijasi: *{owner['best_score']}/10*.\n"
                    "Pastdan archasini ko‘r yoki *«✨ Yangi archa yaratish»* ni bosib o‘z natijangni ko‘rsat 👇",
                    parse_mode="Markdown",
                    reply_markup=ikb,
                )
                bot.send_message(message.chat.id, "👇 Asosiy menyu:", reply_markup=main_kb(uid))
                return
        except ValueError:
            pass

    save_users()
    bot.send_message(
        message.chat.id,
        f"❄️ *Salom, {name}!* 2027-yil archa olamiga xush kelibsiz!\n\n"
        "• ✨ *Yangi archa yaratish* — 10 ta savolga javob berib natija yangilash\n"
        "• ⚔️ *Bellashuv holati* — sening va do‘stingning natijalarini solishtirish\n"
        "• 🎁 *Yangi yil sovg'asi* — sirli kapsula\n"
        "• 🔗 *Ulashish matni* — do‘stni archaga chorlash",
        parse_mode="Markdown",
        reply_markup=main_kb(uid),
    )


@bot.message_handler(func=lambda m: isinstance(m.text, str))
def router(message):
    uid = message.from_user.id
    name = message.from_user.first_name or "Do'stim"
    u = get_u(uid, name)
    txt = message.text.strip()

    if "Yangi archa yaratish" in txt:
        u["answers"] = {}
        u["quiz_correct"] = 0
        u["tree_ready"] = False
        save_users()
        bot.send_message(
            message.chat.id,
            "✨❄️ *Bellashuv va archa yaratish boshlandi!* 🎄✨\n\n"
            "10 ta savolga variant tanla — oxirida natijang hisoblanadi va rekording yangilanadi! 👇",
            parse_mode="Markdown",
            reply_markup=main_kb(uid),
        )
        send_question(message.chat.id, uid, 0)
        return

    if "Bellashuv holati" in txt:
        save_users()
        send_duel_status(message.chat.id, uid)
        return

    if "Yangi yil sovg" in txt:
        gift = random.choice(MYSTERY_GIFTS)
        u["gift"] = gift
        u["gift_opened"] = False
        u["wishes"] += 1
        save_users()

        ikb = types.InlineKeyboardMarkup()
        ikb.add(types.InlineKeyboardButton(text="🔓 Sirli Sovg‘ani Ochish", callback_data="open_gift"))
        ikb.add(
            types.InlineKeyboardButton(
                text="🎄 Web Ichida Ham Ko‘rish",
                web_app=types.WebAppInfo(build_web_app_url(uid)),
            )
        )

        bot.send_message(
            message.chat.id,
            "🎁✨ *SIRLI YANGI YIL SOVG‘ASI KELDI!* ✨🎁\n\n"
            "Kapsula ichida seni nima kutayotgani hozircha *maxfiy*...\n"
            f"🔑 Kapsula kodi: `{gift['code']}`\n\n"
            "Pastdan *«🔓 Sirli Sovg‘ani Ochish»* ni bos yoki *Web ichida* birga och 👇",
            parse_mode="Markdown",
            reply_markup=ikb,
        )
        return

    if "Ulashish matni" in txt:
        share_link, teaser_text = get_share_payload(uid)
        holat = "✅ 10/10 savol tugallangan" if u["tree_ready"] else "⏳ Hali 10 ta savol tugallanmagan"
        save_users()

        ikb = types.InlineKeyboardMarkup()
        ikb.add(
            types.InlineKeyboardButton(
                text="📤 Do‘stga Yuborish",
                switch_inline_query=teaser_text,
            )
        )
        ikb.add(
            types.InlineKeyboardButton(
                text="🔄 Boshqa Matn",
                callback_data="rotate_teaser",
            )
        )

        bot.send_message(
            message.chat.id,
            f"🎄 *Do‘stni Archaga Chorlash* ({holat})\n\n"
            f"{teaser_text}\n\n"
            f"🔗 Havola: {share_link}",
            parse_mode="Markdown",
            reply_markup=ikb,
        )
        return

    save_users()
    bot.send_message(message.chat.id, "🎄 Pastdagi tugmalardan foydalaning:", reply_markup=main_kb(uid))


@bot.callback_query_handler(func=lambda c: True)
def callbacks(call):
    uid = call.from_user.id
    name = call.from_user.first_name or "Do'stim"
    u = get_u(uid, name)
    data = call.data or ""

    if data == "rotate_teaser":
        u["teaser_idx"] += 1
        save_users()
        share_link, teaser_text = get_share_payload(uid)

        ikb = types.InlineKeyboardMarkup()
        ikb.add(
            types.InlineKeyboardButton(
                text="📤 Do‘stga Yuborish",
                switch_inline_query=teaser_text,
            )
        )
        ikb.add(
            types.InlineKeyboardButton(
                text="🔄 Boshqa Matn",
                callback_data="rotate_teaser",
            )
        )

        bot.answer_callback_query(call.id, "✨ Yangi matn!")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"🎄 *Do‘stni Archaga Chorlash*\n\n"
                 f"{teaser_text}\n\n"
                 f"🔗 Havola: {share_link}",
            parse_mode="Markdown",
            reply_markup=ikb,
        )
        return

    if data == "open_gift":
        gift = u.get("gift")
        if not gift:
            bot.answer_callback_query(call.id, "Avval «🎁 Yangi yil sovg'asi» tugmasini bosing!", show_alert=True)
            return

        u["gift_opened"] = True
        u["toys"] += 1
        save_users()

        ikb = types.InlineKeyboardMarkup()
        ikb.add(
            types.InlineKeyboardButton(
                text="🎄 Web Ichida Sovg‘a Bilan Ochish",
                web_app=types.WebAppInfo(build_web_app_url(uid)),
            )
        )

        bot.answer_callback_query(call.id, "🎉 Sirli sovg‘a ochildi!")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"🎊🎁 *SIRLI SOVG‘A OCHILDI!* 🎁🎊\n\n"
                 f"Senga tushdi: *{gift['title']}*\n"
                 f"Kod: `{gift['code']}`\n\n"
                 f"💌 *Maxfiy xabar:*\n_{gift['secret']}_\n\n"
                 f"✨ Archangga yana *+1 bezak* qo‘shildi!",
            parse_mode="Markdown",
            reply_markup=ikb,
        )
        return

    if data.startswith("ans:"):
        _, q_str, opt_str = data.split(":")
        q_idx = int(q_str)
        opt_idx = int(opt_str)

        q_text, opts = QUESTIONS[q_idx]
        chosen_opt = opts[opt_idx]
        u["answers"][q_idx] = chosen_opt
        if opt_idx == 0:
            u["quiz_correct"] += 1
        u["toys"] += 1
        save_users()

        bot.answer_callback_query(call.id, f"Tanlandi: {chosen_opt}")
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"✅ *{q_text}*\n👉 *{chosen_opt}*  _(+1 bezak)_",
            parse_mode="Markdown",
        )

        if q_idx + 1 < len(QUESTIONS):
            send_question(call.message.chat.id, uid, q_idx + 1)
        else:
            final_score = u["quiz_correct"]
            improved = final_score > u["best_score"]
            if improved:
                u["best_score"] = final_score
            u["tree_ready"] = True

            owner_id = u.get("rival_owner_id")
            if owner_id and owner_id in users and owner_id != uid:
                owner = get_u(owner_id)
                owner["rival_name"] = name
                owner["rival_score"] = max(owner.get("rival_score", 0), final_score)
                try:
                    bot.send_message(
                        owner_id,
                        f"⚔️ *Bellashuv yangilandi!* *{name}* 10 ta savoldan *{final_score}/10* natija ko‘rsatdi!\n"
                        f"Sening eng yaxshi natijang: *{owner['best_score']}/10*. Qani, natijangni yangilab ko‘r-chi! 🔥",
                        parse_mode="Markdown",
                    )
                except Exception:
                    pass

            save_users()
            share_link, teaser_text = get_share_payload(uid)
            rekord_matn = "🔥 *YANGI SHAXSIY REKORD!* " if improved else ""

            ikb = types.InlineKeyboardMarkup()
            ikb.add(
                types.InlineKeyboardButton(
                    text="📤 Do‘stga Yuborish",
                    switch_inline_query=teaser_text,
                )
            )
            ikb.add(
                types.InlineKeyboardButton(
                    text="🎄 Shaxsiy Archamni Web’da Ochish",
                    web_app=types.WebAppInfo(build_web_app_url(uid)),
                )
            )

            bot.send_message(
                call.message.chat.id,
                f"🎄✨ *10 ta savol yakunlandi!* ✨🎄\n\n"
                f"{rekord_matn}Joriy natija: *{final_score}/10* | Eng yaxshi natija: *{u['best_score']}/10*\n\n"
                f"{teaser_text}\n\n"
                f"Havola: {share_link}",
                parse_mode="Markdown",
                reply_markup=ikb,
            )


def reminder_worker():
    idle_seconds = 12 * 3600
    cooldown_seconds = 24 * 3600
    while True:
        time.sleep(1800)
        now = int(time.time())
        snapshot = list(users.items())
        for uid, u in snapshot:
            if not u.get("reminders_enabled", True):
                continue
            last_active = u.get("last_active_ts", now)
            last_rem = u.get("last_reminder_ts", now)
            if (now - last_active) >= idle_seconds and (now - last_rem) >= cooldown_seconds:
                msg = random.choice(REMINDER_MESSAGES)
                try:
                    bot.send_message(uid, msg, parse_mode="Markdown", reply_markup=main_kb(uid))
                    u["last_reminder_ts"] = now
                    save_users()
                except Exception:
                    pass


threading.Thread(target=reminder_worker, daemon=True).start()
print("Yakuniy Archa bot ishga tushdi...")
bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)
