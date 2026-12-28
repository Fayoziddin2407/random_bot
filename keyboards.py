from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎲 Random tanlash", callback_data="pick")],
        [InlineKeyboardButton("👥 Guruhlarga ajratish", callback_data="groups")],
        [
            InlineKeyboardButton("➕ Ism qo'shish", callback_data="add"),
            InlineKeyboardButton("📋 Ismlar ro'yxati", callback_data="list"),
        ],
        [
            InlineKeyboardButton("❌ Ismni o'chirish", callback_data="remove"),
            InlineKeyboardButton("🗑 Tozalash", callback_data="clear"),
        ],
        [InlineKeyboardButton("ℹ️ Yordam", callback_data="help")],
    ])


def cancel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("❌ Bekor qilish", callback_data="home")]
    ])
