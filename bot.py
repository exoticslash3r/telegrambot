#!/usr/bin/env python3
import json
import os
import time

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ================= CONFIG =================
TOKEN = "8183647252:AAEgRM_0Fwv53etIW5-AkdBdbR2DRnmNW1k"
ADMIN_IDS = {8522370648, 7881512026}  # Add multiple admins here
PUBLISH_CODE = "XDFGA741OE380"

QUESTIONS_ACCEPT_LINK = "https://t.me/+32JLbXYy-GBhNzBk"

MAIN_BANNER = "https://ibb.co/jkJMWfjC"
ROLE_BANNER = "https://i.ibb.co/Xf9x7R39/banner.jpg"

MISSIONS_FILE = "missions.json"
TARGETS_FILE = "targets.json"
USERS_FILE = "users.json"
# =========================================

# ================= STORAGE =================
def load_file(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(default, f, indent=2)
    return default


def save_file(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


MISSIONS = load_file(MISSIONS_FILE, {})
TARGETS = load_file(TARGETS_FILE, {})
USERS = set(load_file(USERS_FILE, []))


def save_users():
    save_file(USERS_FILE, list(USERS))


def user_label(u):
    return f"@{u.username}" if u.username else u.first_name or str(u.id)


def gen_id(prefix):
    return f"{prefix}_{int(time.time())}"


async def notify_all(bot, text):
    for uid in USERS.copy():
        try:
            await bot.send_message(uid, text)
        except:
            pass


async def send_to_admins(bot, text, **kwargs):
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, text, **kwargs)
        except:
            pass


# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    USERS.add(update.effective_user.id)
    save_users()

    keyboard = [
        [
            InlineKeyboardButton("741654 Division Questions", callback_data="questions"),
            InlineKeyboardButton("741654 Division Missions", callback_data="missions"),
        ],
        [
            InlineKeyboardButton("741654 Division Targets", callback_data="targets"),
            InlineKeyboardButton("741654 Division Target Publisher", callback_data="publish_target"),
        ],
        [
            InlineKeyboardButton("741564 Division Role Requestor", callback_data="roles"),
            InlineKeyboardButton("741654 Division Mission Publisher", callback_data="mission_menu"),
        ],
        [
            InlineKeyboardButton("741654 Division Announcer Radio", callback_data="announce"),
        ],
    ]

    await update.message.reply_photo(
        photo=MAIN_BANNER,
        caption="*741x1654 Division faction.*\n\nAbout 741654 Division-->https://741654-division-forum.netlify.app/",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


# ================= CALLBACKS =================
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    d = q.data
    u = q.from_user

    # ---------- QUESTIONS ----------
    if d == "questions":
        context.user_data.clear()
        context.user_data["q_step"] = 0
        context.user_data["q_answers"] = []
        await q.message.reply_text("1. are you sure about your actions?")

    # ---------- MISSIONS ----------
    elif d == "missions":
        if not MISSIONS:
            await q.message.reply_text("No missions available.")
            return
        kb = [
            [InlineKeyboardButton(m["title"], callback_data=f"open_mission:{mid}")]
            for mid, m in MISSIONS.items()
        ]
        await q.message.reply_text(
            "🔌 *Missions*",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(kb),
        )

    elif d.startswith("open_mission:"):
        mid = d.split(":")[1]
        if mid not in MISSIONS:
            await q.message.reply_text("Mission not found.")
            return
        m = MISSIONS[mid]
        kb = [[InlineKeyboardButton("✅ Do Mission", callback_data=f"do_mission:{mid}")]]
        await q.message.reply_text(
            f"*{m['title']}*\n\n{m['document']}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(kb),
        )

    elif d.startswith("do_mission:"):
        context.user_data.clear()
        context.user_data["awaiting_proof"] = d.split(":")[1]
        await q.message.reply_text("Send proof (any media or text).")

    # ---------- MISSION ADMIN ----------
    elif d == "mission_menu":
        if u.id not in ADMIN_IDS:
            await q.message.reply_text("❌ Admin only.")
            return
        kb = [
            [InlineKeyboardButton("✅ Publish Mission", callback_data="publish_mission")],
            [InlineKeyboardButton("❌ Delete Mission", callback_data="delete_mission")],
        ]
        await q.message.reply_text("Mission admin:", reply_markup=InlineKeyboardMarkup(kb))

    elif d in ("publish_mission", "delete_mission"):
        if u.id not in ADMIN_IDS:
            return
        context.user_data.clear()
        context.user_data["flow"] = d
        await q.message.reply_text("Enter publish code:")

    # ---------- TARGETS ----------
    elif d == "targets":
        if not TARGETS:
            await q.message.reply_text("No targets available.")
            return
        await q.message.reply_text(
            "❌ *Targets*",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton(t, callback_data="noop")] for t in TARGETS.values()]
            ),
        )

    elif d == "publish_target":
        if u.id not in ADMIN_IDS:
            await q.message.reply_text("❌ Admin only.")
            return
        context.user_data.clear()
        context.user_data["flow"] = "publish_target"
        await q.message.reply_text("Enter publish code:")

    # ---------- ANNOUNCE ----------
    elif d == "announce":
        if u.id not in ADMIN_IDS:
            await q.message.reply_text("❌ Admin only.")
            return
        context.user_data.clear()
        context.user_data["flow"] = "announce"
        await q.message.reply_text("Enter announcement code:")

    # ---------- ROLES ----------
    elif d == "roles":
        context.user_data.clear()
        context.user_data["role_step"] = "choose"
        await q.message.reply_photo(
            photo=ROLE_BANNER,
            caption=(
                "🎭 *Role Request*\n\n"
                "1 → 741654-.Access1\n"
                "2 → 741654-.Access2\n"
                "3 → 741654-.Access3\n\n"
                "Send the role number (1–3)."
            ),
            parse_mode="Markdown",
        )

    elif d == "noop":
        pass


# ================= MESSAGES =================
async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    u = msg.from_user
    text = msg.text or ""

    # ---------- QUESTIONS ----------
    if "q_step" in context.user_data:
        QUESTIONS = [
            "1. are you sure about your actions and fate?",
            "2. what is your nickname (how do you want Members to call you)?",
            "3. what is your Nationality?",
            "4. how old are you?",
            "5. what is your skin color?",
            "6. Are you an neo-nazi?",
            "7. why should we accept you?",
        ]

        context.user_data["q_answers"].append(text)
        context.user_data["q_step"] += 1

        if context.user_data["q_step"] < len(QUESTIONS):
            await msg.reply_text(QUESTIONS[context.user_data["q_step"]])
            return

        answers = context.user_data["q_answers"]

        kb = InlineKeyboardMarkup(
            [[
                InlineKeyboardButton("✅ Accept", callback_data=f"q_accept:{u.id}"),
                InlineKeyboardButton("❌ Decline", callback_data=f"q_decline:{u.id}")
            ]]
        )

        await send_to_admins(
            context.bot,
            (
                "📥 *Questions Submission*\n\n"
                f"👤 {user_label(u)}\n"
                f"🆔 `{u.id}`\n\n"
                f"1️⃣ {answers[0]}\n"
                f"2️⃣ {answers[1]}\n"
                f"3️⃣ {answers[2]}\n"
                f"4️⃣ {answers[3]}\n"
                f"5️⃣ {answers[4]}\n"
                f"6️⃣ {answers[5]}\n"
                f"7️⃣ {answers[6]}"
            ),
            parse_mode="Markdown",
            reply_markup=kb,
        )

        await msg.reply_text("✅ Application submitted.")
        context.user_data.clear()
        return

    # ---------- PROOF ----------
    if "awaiting_proof" in context.user_data:
        mid = context.user_data.pop("awaiting_proof")
        if mid in MISSIONS:
            await msg.copy(ADMIN_IDS.pop())
            await msg.reply_text("✅ Proof sent.")
        return

    # ---------- FLOW ----------
    flow = context.user_data.get("flow")
    if flow:
        if text != PUBLISH_CODE:
            await msg.reply_text("❌ Invalid code.")
            context.user_data.clear()
            return

        if flow == "publish_mission":
            context.user_data.clear()
            context.user_data["mission_title"] = True
            await msg.reply_text("Send mission title.")
        elif flow == "delete_mission":
            context.user_data.clear()
            context.user_data["delete"] = True
            await msg.reply_text("Send mission ID:\n" + "\n".join(MISSIONS.keys()))
        elif flow == "publish_target":
            context.user_data.clear()
            context.user_data["target"] = True
            await msg.reply_text("Send target text.")
        elif flow == "announce":
            context.user_data.clear()
            context.user_data["announce"] = True
            await msg.reply_text("Send announcement text.")
        return

    # ---------- CREATE MISSION ----------
    if context.user_data.get("mission_title"):
        context.user_data.pop("mission_title")
        context.user_data["mission_title_text"] = text
        context.user_data["mission_desc"] = True
        await msg.reply_text("Send mission description.")
        return

    if context.user_data.get("mission_desc"):
        title = context.user_data.pop("mission_title_text")
        mid = gen_id("m")
        MISSIONS[mid] = {"title": title, "document": text}
        save_file(MISSIONS_FILE, MISSIONS)
        await notify_all(context.bot, f"🔔 New mission:\n{title}")
        await msg.reply_text(f"✅ Mission published\nID: `{mid}`", parse_mode="Markdown")
        context.user_data.clear()
        return

    # ---------- DELETE MISSION ----------
    if context.user_data.get("delete") and text in MISSIONS:
        del MISSIONS[text]
        save_file(MISSIONS_FILE, MISSIONS)
        await msg.reply_text("❌ Mission deleted.")
        context.user_data.clear()
        return

    # ---------- TARGET ----------
    if context.user_data.get("target"):
        tid = gen_id("t")
        TARGETS[tid] = text
        save_file(TARGETS_FILE, TARGETS)
        await notify_all(context.bot, f"❌ New target:\n{text}")
        await msg.reply_text("✅ Target published.")
        context.user_data.clear()
        return

    # ---------- ANNOUNCE ----------
    if context.user_data.get("announce"):
        await notify_all(context.bot, f"📢 Announcement:\n\n{text}")
        await msg.reply_text("✅ Announcement sent.")
        context.user_data.clear()
        return

    # ---------- ROLE REQUEST ----------
    if context.user_data.get("role_step") == "choose":
        if text not in ("1", "2", "3"):
            await msg.reply_text("Send 1, 2, or 3.")
            return
        roles = {"1": "741-.good", "2": "741-.supreme", "3": "741-.god"}
        context.user_data["requested_role"] = roles[text]
        context.user_data["role_step"] = "reason"
        await msg.reply_text(f"Why do you want *{roles[text]}*?", parse_mode="Markdown")
        return

    if context.user_data.get("role_step") == "reason":
        role = context.user_data["requested_role"]

        kb = InlineKeyboardMarkup(
            [[
                InlineKeyboardButton("✅ Accept", callback_data=f"role_accept:{u.id}:{role}"),
                InlineKeyboardButton("❌ Decline", callback_data=f"role_decline:{u.id}:{role}"),
            ]]
        )

        await send_to_admins(
            context.bot,
            (
                "🎭 *Role Request*\n\n"
                f"👤 {user_label(u)}\n"
                f"🆔 `{u.id}`\n"
                f"🎖 {role}\n\n"
                f"📝 {text}"
            ),
            parse_mode="Markdown",
            reply_markup=kb,
        )

        await msg.reply_text("✅ Role request sent.")
        context.user_data.clear()
        return


# ================= ADMIN CALLBACKS =================
async def admin_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if q.from_user.id not in ADMIN_IDS:
        return

    d = q.data

    if d.startswith("q_accept:"):
        uid = int(d.split(":")[1])
        await context.bot.send_message(uid, f"✅ Accepted:\n{QUESTIONS_ACCEPT_LINK}")
        await q.message.edit_text("✅ Accepted")

    elif d.startswith("q_decline:"):
        uid = int(d.split(":")[1])
        await context.bot.send_message(uid, "❌ Declined.")
        await q.message.edit_text("❌ Declined")

    elif d.startswith("role_accept:"):
        _, uid, role = d.split(":")
        await context.bot.send_message(int(uid), f"✅ Accepted for role: {role}")
        await q.message.edit_text("✅ Role accepted")

    elif d.startswith("role_decline:"):
        _, uid, role = d.split(":")
        await context.bot.send_message(int(uid), f"❌ Declined for role: {role}")
        await q.message.edit_text("❌ Role declined")


# ================= MAIN =================
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        CallbackQueryHandler(
            admin_handler,
            pattern="^(q_accept|q_decline|role_accept|role_decline)",
        )
    )
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, message_handler))

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
