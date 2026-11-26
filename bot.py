import json, asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = "9157543739:AAEk7sOQNoeJ9LARjOO4a3xXCdRk8CrMb5g"

def load_data(uid):
    try:
        with open(f"pokupki_{uid}.json","r",encoding="utf-8") as f: return json.load(f)
    except: return []

def save_data(items, uid):
    with open(f"pokupki_{uid}.json","w","utf-8") as f: json.dump(items,f,ensure_ascii=False,indent=2)

def show_items(items):
    if not items: return "Список пуст."
    return "\n".join(f"{i}. {x['name']} — {x['bought']}" for i,x in enumerate(items,1))

def menu_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("1 Добавить", callback_data="1")],
        [InlineKeyboardButton("2 Показать", callback_data="2")],
        [InlineKeyboardButton("3 Отметить купленное", callback_data="3")],
        [InlineKeyboardButton("4 Удалить", callback_data="4")],
    ])

async def start(update, context):
    context.user_data.clear()
    await update.message.reply_text(
        "🛒 <b>Добро пожаловать в Список Покупок!</b>\n\nВыберите действие:",
        parse_mode="HTML", reply_markup=menu_kb())

async def buttons(update, context):
    q = update.callback_query; await q.answer()
    uid = q.from_user.id; d = q.data; items = load_data(uid)
    back = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data="menu")]])

    if d == "menu":
        context.user_data.clear()
        await q.edit_message_text("Выберите действие:", reply_markup=menu_kb())
    elif d == "1":
        context.user_data["state"] = "add"
        await q.edit_message_text("Название покупки:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Отмена", callback_data="menu")]]))
    elif d == "2":
        await q.edit_message_text(show_items(items), reply_markup=back)
    elif d == "3":
        if not items: await q.edit_message_text("Список пуст.", reply_markup=back)
        else:
            kb = [[InlineKeyboardButton(f"{i}. {x['name']} ({x['bought']})", callback_data=f"m_{i-1}")] for i,x in enumerate(items,1)]
            kb.append([InlineKeyboardButton("🔙 Назад", callback_data="menu")])
            await q.edit_message_text("Номер купленной покупки:", reply_markup=InlineKeyboardMarkup(kb))
    elif d.startswith("m_"):
        idx = int(d.split("_")[1]); items[idx]["bought"] = "Да"; save_data(items, uid)
        await q.edit_message_text("Отмечено!", reply_markup=menu_kb())
    elif d == "4":
        if not items: await q.edit_message_text("Список пуст.", reply_markup=back)
        else:
            kb = [[InlineKeyboardButton(f"❌ {i}. {x['name']}", callback_data=f"d_{i-1}")] for i,x in enumerate(items,1)]
            kb.append([InlineKeyboardButton("🔙 Назад", callback_data="menu")])
            await q.edit_message_text("Номер для удаления:", reply_markup=InlineKeyboardMarkup(kb))
    elif d.startswith("d_"):
        idx = int(d.split("_")[1]); r = items.pop(idx); save_data(items, uid)
        await q.edit_message_text(f"{r['name']} удалена.", reply_markup=menu_kb())

async def text_msg(update, context):
    uid = update.message.from_user.id
    if context.user_data.get("state") == "add":
        name = update.message.text.strip().capitalize()
        if not name:
            await update.message.reply_text("Название не должно быть пустым."); return
        context.user_data["state"] = None
        items = load_data(uid); items.append({"name": name, "bought": "Нет"}); save_data(items, uid)
        await update.message.reply_text("Покупка добавлена!", reply_markup=menu_kb())
    else:
        await update.message.reply_text("Выберите действие:", reply_markup=menu_kb())

async def run():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_msg))
    async with app:
        await app.start(); print("✅ Бот запущен!")
        await app.updater.start_polling()
        await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(run())
