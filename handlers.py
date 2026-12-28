import logging
import random

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from keyboards import cancel_keyboard, main_menu
from services import parse_names, split_names
from storage import NameStore


logger = logging.getLogger(__name__)


class BotHandlers:
    def __init__(self, store: NameStore) -> None:
        self.store = store

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        context.user_data.clear()
        user = update.effective_user

        if user is None or update.message is None:
            return

        text = (
            f"👋 Assalomu alaykum, {user.first_name}!\n\n"
            "🎲 RANDOM NAME BOT ga xush kelibsiz!\n\n"
            "Bot orqali:\n"
            "🎲 Tasodifiy ism tanlash\n"
            "👥 Guruhlarga ajratish\n"
            "➕ Ism qo'shish\n"
            "📋 Ismlar ro'yxatini ko'rish\n"
            "❌ Ismlarni o'chirish\n\n"
            "Kerakli bo'limni tanlang:"
        )
        await update.message.reply_text(text, reply_markup=main_menu())

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        context.user_data.pop("mode", None)
        if update.message is not None:
            await update.message.reply_text(
                "❌ Amal bekor qilindi.",
                reply_markup=main_menu(),
            )

    async def button(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        if query is None or update.effective_user is None:
            return

        await query.answer()
        user_id = update.effective_user.id

        if query.data == "home":
            context.user_data.pop("mode", None)
            await query.edit_message_text(
                "🏠 ASOSIY MENYU\n\nKerakli bo'limni tanlang:",
                reply_markup=main_menu(),
            )
        elif query.data == "pick":
            context.user_data.pop("mode", None)
            await self._pick_name(query, user_id)
        elif query.data == "groups":
            await self._ask_group_count(query, context, user_id)
        elif query.data == "list":
            context.user_data.pop("mode", None)
            await self._show_names(query, user_id)
        elif query.data == "add":
            context.user_data["mode"] = "add"
            await query.edit_message_text(
                "➕ ISM QO'SHISH\n\n"
                "Har bir ismingizni yangi qatordan yoki vergul bilan yuboring.\n"
                "Namuna:\nAli\nVali\nHasan",
                reply_markup=cancel_keyboard(),
            )
        elif query.data == "remove":
            names = self.store.get_names(user_id)
            if not names:
                await query.edit_message_text(
                    "⚠️ O'chirish uchun ismlar mavjud emas.",
                    reply_markup=main_menu(),
                )
                return

            context.user_data["mode"] = "remove"
            await query.edit_message_text(
                "❌ O'CHIRISH\n\nO'chirmoqchi bo'lgan ismingizni yuboring:",
                reply_markup=cancel_keyboard(),
            )
        elif query.data == "clear":
            names = self.store.get_names(user_id)
            if not names:
                await query.edit_message_text(
                    "Ro'yxat bo'sh.",
                    reply_markup=main_menu(),
                )
                return

            await query.edit_message_text(
                "⚠️ Barcha ismlarni o'chirishni tasdiqlaysizmi?",
                reply_markup=InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton(
                            "✅ Ha, tozalash", callback_data="clear_yes"
                        ),
                        InlineKeyboardButton(
                            "❌ Bekor qilish", callback_data="home"
                        ),
                    ]
                ]),
            )
        elif query.data == "clear_yes":
            try:
                self.store.clear(user_id)
            except OSError:
                logger.exception("Ma'lumotlarni tozalashda xato")
                await query.edit_message_text(
                    "⚠️ Ma'lumotlar tozalanmadi. Keyinroq qayta urinib ko'ring.",
                    reply_markup=main_menu(),
                )
                return

            context.user_data.clear()
            await query.edit_message_text(
                "✅ Barcha ismlar o'chirildi!",
                reply_markup=main_menu(),
            )
        elif query.data == "help":
            await query.edit_message_text(
                "ℹ️ BOT YORDAMI\n\n"
                "🎲 Random tanlash — tasodifiy ism tanlaydi.\n"
                "👥 Guruhlash — ismlarni guruhlarga bo'ladi.\n"
                "➕ Qo'shish — yangi ismlar qo'shadi.\n"
                "📋 Ro'yxat — ismlarni ko'rsatadi.\n"
                "❌ O'chirish — bitta ismni o'chiradi.\n"
                "🗑 Tozalash — barcha ismlarni o'chiradi.",
                reply_markup=main_menu(),
            )

    async def text(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if update.effective_user is None or update.message is None:
            return

        user_id = update.effective_user.id
        message = update.message.text or ""
        mode = context.user_data.get("mode")

        if not mode:
            await update.message.reply_text(
                "👇 Menyudan kerakli bo'limni tanlang.",
                reply_markup=main_menu(),
            )
            return

        if mode == "groups":
            await self._create_groups(update, context)
        elif mode == "add":
            await self._add_names(update, context, user_id, message)
        elif mode == "remove":
            await self._remove_name(update, context, user_id, message)

    async def _pick_name(self, query, user_id: int) -> None:
        names = self.store.get_names(user_id)
        if not names:
            await query.edit_message_text(
                "⚠️ Ismlar ro'yxati bo'sh!",
                reply_markup=main_menu(),
            )
            return

        await query.edit_message_text(
            "🎉 TASODIFIY TANLOV!\n\n"
            f"🏆 G'olib: {random.choice(names)}\n\n"
            f"👥 Ishtirokchilar: {len(names)} ta",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "🔄 Yana tanlash", callback_data="pick"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🏠 Asosiy menyu", callback_data="home"
                    )
                ],
            ]),
        )

    async def _ask_group_count(self, query, context, user_id: int) -> None:
        names = self.store.get_names(user_id)
        if not names:
            await query.edit_message_text(
                "⚠️ Avval ismlar qo'shing!",
                reply_markup=main_menu(),
            )
            return

        context.user_data["mode"] = "groups"
        await query.edit_message_text(
            "👥 GURUHLARGA AJRATISH\n\n"
            f"Jami ishtirokchilar: {len(names)} ta\n\n"
            "Nechta guruhga ajratmoqchisiz?\n"
            "Masalan: 4",
            reply_markup=cancel_keyboard(),
        )

    async def _create_groups(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
    ) -> None:
        if update.effective_user is None or update.message is None:
            return

        user_id = update.effective_user.id
        names = self.store.get_names(user_id)
        if not names:
            context.user_data.pop("mode", None)
            await update.message.reply_text(
                "⚠️ Ismlar ro'yxati bo'sh!",
                reply_markup=main_menu(),
            )
            return

        try:
            group_count = int(update.message.text or "")
            if group_count <= 0:
                raise ValueError
        except ValueError:
            await update.message.reply_text(
                "⚠️ Iltimos, musbat butun son kiriting.\nMasalan: 4"
            )
            return

        if group_count > len(names):
            await update.message.reply_text(
                "⚠️ Guruhlar soni ishtirokchilar sonidan ko'p bo'lmasligi kerak."
            )
            return

        groups = split_names(names, group_count)
        context.user_data.pop("mode", None)
        result = ["🎉 GURUHLARGA AJRATISH NATIJASI!", ""]

        for index, group in enumerate(groups, start=1):
            result.append(f"🔹 {index}-GURUH ({len(group)} kishi)")
            result.extend(
                f"  {number}. {name}"
                for number, name in enumerate(group, start=1)
            )
            result.append("")

        text = "\n".join(result)
        if len(text) > 4000:
            text = "✅ Guruhlar yaratildi, lekin natija juda uzun.\nGuruhlar sonini kamaytiring."

        await update.message.reply_text(text, reply_markup=main_menu())

    async def _show_names(self, query, user_id: int) -> None:
        names = self.store.get_names(user_id)
        if not names:
            text = "📋 Hozircha ismlar mavjud emas."
        else:
            lines = ["📋 ISMLAR RO'YXATI", ""]
            lines.extend(f"{index}. {name}" for index, name in enumerate(names, start=1))
            lines.extend(["", f"👥 Jami: {len(names)} ta"])
            text = "\n".join(lines)

        if len(text) > 4000:
            text = text[:3990] + "\n..."

        await query.edit_message_text(text, reply_markup=main_menu())

    async def _add_names(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        user_id: int,
        message: str,
    ) -> None:
        if update.message is None:
            return

        names = parse_names(message)
        valid_names = [
            name for name in names
            if 0 < len(name) <= 60
        ]
        try:
            added, duplicates = self.store.add_names(user_id, valid_names)
        except OSError:
            logger.exception("Ma'lumotlarni saqlashda xato")
            await update.message.reply_text(
                "⚠️ Ismlar saqlanmadi. Keyinroq qayta urinib ko'ring.",
                reply_markup=main_menu(),
            )
            return

        ignored = len(names) - len(valid_names)
        context.user_data.pop("mode", None)
        await update.message.reply_text(
            f"✅ Qo'shildi: {added} ta\n"
            f"⚠️ Takroriy: {duplicates} ta\n"
            f"🚫 Xatolik/uzunlik: {ignored} ta\n"
            f"👥 Jami: {len(self.store.get_names(user_id))} ta",
            reply_markup=main_menu(),
        )

    async def _remove_name(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        user_id: int,
        message: str,
    ) -> None:
        if update.message is None:
            return

        try:
            found = self.store.remove_name(user_id, message.strip())
        except OSError:
            logger.exception("Ma'lumotlarni o'chirishda xato")
            await update.message.reply_text(
                "⚠️ Ism o'chirilmadi. Keyinroq qayta urinib ko'ring.",
                reply_markup=main_menu(),
            )
            return

        context.user_data.pop("mode", None)
        text = (
            f"✅ '{found}' o'chirildi."
            if found
            else "⚠️ Bunday ism topilmadi."
        )
        await update.message.reply_text(text, reply_markup=main_menu())
