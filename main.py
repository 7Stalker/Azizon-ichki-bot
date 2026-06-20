import asyncio
import logging
import re
from datetime import datetime, timedelta
from html import escape

from aiogram import Bot, Dispatcher, F, Router
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove
from aiogram.client.default import DefaultBotProperties

from config import settings
from database import (
    add_request,
    add_bot_role,
    get_role_ids,
    get_user_language,
    get_request,
    get_weekly_stats,
    init_db,
    remove_bot_role,
    set_request_admin_reply,
    set_request_status,
    set_satisfaction_rating,
    set_user_language,
)
from keyboards import (
    admin_request_keyboard,
    appeal_type_keyboard,
    categories_keyboard,
    departments_keyboard,
    language_keyboard,
    main_menu_keyboard,
    rating_saved_keyboard,
    request_saved_keyboard,
    satisfaction_keyboard,
)
from texts import (
    CATEGORIES,
    DEPARTMENTS,
    STATUS_ANSWERED,
    STATUS_CLOSED,
    STATUS_IN_PROGRESS,
    STATUS_NEW,
    TEXTS,
)


router = Router()
logger = logging.getLogger(__name__)

ROLE_ADMIN = "admin"
ROLE_CEO = "ceo"

MENU_START_TEXTS = {
    TEXTS["ru"]["menu_start_appeal"],
    TEXTS["uz"]["menu_start_appeal"],
}
MENU_CHANGE_LANGUAGE_TEXTS = {
    TEXTS["ru"]["menu_change_language"],
    TEXTS["uz"]["menu_change_language"],
}
MENU_ABOUT_TEXTS = {
    TEXTS["ru"]["menu_about"],
    TEXTS["uz"]["menu_about"],
}


class AppealForm(StatesGroup):
    language = State()
    appeal_type = State()
    full_name = State()
    phone = State()
    department = State()
    category = State()
    text = State()


class AdminReply(StatesGroup):
    waiting_for_reply = State()


def t(lang: str, key: str, **kwargs: object) -> str:
    template = TEXTS.get(lang, TEXTS["ru"])[key]
    return template.format(**kwargs)


def format_request_number(request_id: int) -> str:
    return f"#AZ-{request_id:04d}"


def format_admin_datetime(value: str) -> str:
    try:
        created_at = datetime.fromisoformat(value)
    except ValueError:
        return value

    # Dates are stored in UTC; AZIZON operates in Uzbekistan time (UTC+5).
    local_time = created_at + timedelta(hours=5)
    return local_time.strftime("%d.%m.%Y %H:%M")


def icon_label(value: str, items: dict) -> str:
    for item in items.values():
        if value in {item["ru"], item["uz"]}:
            return f"{item['icon']} {item['ru']}"
    return escape(value)


def get_known_language(user_id: int) -> str | None:
    lang = get_user_language(user_id)
    return lang if lang in TEXTS else None


def get_admin_ids() -> set[int]:
    return settings.admin_ids | get_role_ids(ROLE_ADMIN)


def get_ceo_ids() -> set[int]:
    return settings.ceo_ids | get_role_ids(ROLE_CEO)


def get_super_admin_ids() -> set[int]:
    return settings.super_admin_ids


def is_admin(user_id: int) -> bool:
    return user_id in get_admin_ids()


def is_super_admin(user_id: int) -> bool:
    return user_id in get_super_admin_ids()


def is_ceo(user_id: int) -> bool:
    return user_id in get_ceo_ids()


def yes_no(value: bool) -> str:
    return "✅ Да" if value else "❌ Нет"


def format_id_list(ids: set[int]) -> str:
    if not ids:
        return "нет"

    return "\n".join(f"• <code>{user_id}</code>" for user_id in sorted(ids))


def parse_target_user_id(message: Message) -> int | None:
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id

    if not message.text:
        return None

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        return None

    value = parts[1].strip()
    if not value.isdigit():
        return None

    return int(value)


async def require_super_admin(message: Message) -> bool:
    if is_super_admin(message.from_user.id):
        return True

    await message.answer(
        "Нет доступа. Управлять менеджерами и CEO может только super admin из SUPER_ADMIN_IDS."
    )
    return False


async def add_role_command(message: Message, role: str, role_title: str) -> None:
    if not await require_super_admin(message):
        return

    target_id = parse_target_user_id(message)
    if not target_id:
        await message.answer(
            f"Укажите Telegram ID: <code>/{message.text.split()[0][1:]} 123456789</code>\n"
            "Также можно ответить этой командой на сообщение пользователя."
        )
        return

    add_bot_role(target_id, role)
    await message.answer(f"Готово. Пользователь <code>{target_id}</code> добавлен как {role_title}.")


async def remove_role_command(
    message: Message,
    role: str,
    role_title: str,
    env_ids: set[int],
    env_name: str,
) -> None:
    if not await require_super_admin(message):
        return

    target_id = parse_target_user_id(message)
    if not target_id:
        await message.answer(
            f"Укажите Telegram ID: <code>/{message.text.split()[0][1:]} 123456789</code>\n"
            "Также можно ответить этой командой на сообщение пользователя."
        )
        return

    removed = remove_bot_role(target_id, role)
    if target_id in env_ids:
        await message.answer(
            f"Роль {role_title} удалена из базы: {'да' if removed else 'нет'}.\n\n"
            f"Но этот ID также указан в <code>{env_name}</code> в .env, поэтому роль останется активной "
            "до удаления ID из .env и перезапуска бота."
        )
        return

    if removed:
        await message.answer(f"Готово. Пользователь <code>{target_id}</code> больше не {role_title}.")
    else:
        await message.answer(f"Пользователь <code>{target_id}</code> не найден в списке {role_title}.")


def sanitize_error(error: Exception) -> str:
    text = str(error)
    if settings.bot_token:
        text = text.replace(settings.bot_token, "[BOT_TOKEN]")
    return re.sub(r"\b\d{6,}:[A-Za-z0-9_-]{20,}\b", "[BOT_TOKEN]", text)


def make_request_text(row: dict) -> str:
    anonymous = bool(row["is_anonymous"])
    request_type = "🕊 Анонимное" if anonymous else "👤 Неанонимное"
    department = icon_label(row["department"], DEPARTMENTS)
    category = icon_label(row["category"], CATEGORIES)
    created_at = format_admin_datetime(row["created_at"])

    lines = [
        f"<b>📩 Новое обращение {format_request_number(row['id'])}</b>",
        "",
        f"<b>Тип:</b> {request_type}",
        f"<b>Участок:</b> {department}",
        f"<b>Категория:</b> {category}",
        f"<b>Статус:</b> {escape(row['status'])}",
        f"<b>Дата:</b> {created_at}",
    ]

    if not anonymous:
        lines.extend(
            [
                "",
                f"<b>ФИО:</b> {escape(row['full_name'] or '-')}",
                f"<b>Телефон:</b> {escape(row['phone'] or '-')}",
            ]
        )

    lines.extend(
        [
            "",
            f"<b>Текст обращения:</b>\n“{escape(row['text'])}”",
        ]
    )
    return "\n".join(lines)


def make_admin_status_text(row: dict, title: str) -> str:
    if not row:
        return f"<b>{escape(title)}</b>\nОбращение не найдено."

    return (
        f"<b>{escape(title)}</b>\n"
        f"<b>Обращение:</b> {format_request_number(row['id'])}\n"
        f"<b>Статус:</b> {escape(row['status'])}"
    )


async def notify_admins(bot: Bot, request_id: int) -> None:
    row = get_request(request_id)
    if not row:
        return

    admin_ids = get_admin_ids()
    if not admin_ids:
        logger.error("ADMIN_IDS пустой. Обращение %s не отправлено администраторам.", format_request_number(request_id))
        return

    for admin_id in admin_ids:
        try:
            await bot.send_message(
                admin_id,
                make_request_text(row),
                reply_markup=admin_request_keyboard(request_id),
            )
        except TelegramAPIError as error:
            logger.error(
                "Не удалось отправить обращение админу. ADMIN_ID=%s. Ошибка Telegram: %s: %s",
                admin_id,
                error.__class__.__name__,
                sanitize_error(error),
            )
        except Exception as error:
            logger.exception(
                "Не удалось отправить обращение админу. ADMIN_ID=%s. Ошибка: %s",
                admin_id,
                sanitize_error(error),
            )


async def send_test_message_to_admins(bot: Bot) -> tuple[int, list[tuple[int, str]]]:
    sent_count = 0
    failed: list[tuple[int, str]] = []
    admin_ids = get_admin_ids()

    if not admin_ids:
        logger.error("ADMIN_IDS пустой. Тестовое сообщение администраторам не отправлено.")
        return sent_count, failed

    for admin_id in admin_ids:
        try:
            await bot.send_message(admin_id, "Тестовое сообщение для администратора AZIZON bot")
            sent_count += 1
        except TelegramAPIError as error:
            error_text = f"{error.__class__.__name__}: {sanitize_error(error)}"
            failed.append((admin_id, error_text))
            logger.error(
                "Не удалось отправить тестовое сообщение админу. ADMIN_ID=%s. Ошибка Telegram: %s",
                admin_id,
                error_text,
            )
        except Exception as error:
            error_text = f"{error.__class__.__name__}: {sanitize_error(error)}"
            failed.append((admin_id, error_text))
            logger.exception(
                "Не удалось отправить тестовое сообщение админу. ADMIN_ID=%s. Ошибка: %s",
                admin_id,
                error_text,
            )

    return sent_count, failed


async def ask_language(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(AppealForm.language)
    await message.answer(
        TEXTS["ru"]["choose_language"],
        reply_markup=language_keyboard(),
    )


async def show_main_menu(message: Message, lang: str) -> None:
    await message.answer(
        t(lang, "welcome"),
        reply_markup=main_menu_keyboard(lang),
    )


async def start_appeal_flow(message: Message, state: FSMContext, lang: str) -> None:
    await state.clear()
    await state.update_data(language=lang)
    await state.set_state(AppealForm.appeal_type)
    await message.answer(t(lang, "appeal_format_prompt"), reply_markup=appeal_type_keyboard(lang))


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    lang = get_known_language(message.from_user.id)
    if lang:
        await show_main_menu(message, lang)
        return

    await ask_language(message, state)


@router.message(Command("help"))
async def cmd_help(message: Message, state: FSMContext) -> None:
    lang = get_known_language(message.from_user.id)
    if not lang:
        await ask_language(message, state)
        return

    await message.answer(t(lang, "help"), reply_markup=main_menu_keyboard(lang))


@router.message(Command("my_id"))
async def my_id(message: Message) -> None:
    lang = get_known_language(message.from_user.id) or "ru"
    await message.answer(t(lang, "my_id", user_id=message.from_user.id))


@router.message(Command("whoami"))
async def whoami(message: Message) -> None:
    user_id = message.from_user.id
    await message.answer(
        "<b>👤 Ваш профиль</b>\n\n"
        f"<b>Telegram ID:</b> <code>{user_id}</code>\n"
        f"<b>SUPER_ADMIN:</b> {yes_no(is_super_admin(user_id))}\n"
        f"<b>ADMIN:</b> {yes_no(is_admin(user_id))}\n"
        f"<b>CEO:</b> {yes_no(is_ceo(user_id))}"
    )


@router.message(Command("test_admins"))
async def test_admins(message: Message, bot: Bot) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("Нет доступа. Сначала узнайте свой Telegram ID через /my_id и попросите super admin добавить вас в менеджеры.")
        return

    sent_count, failed = await send_test_message_to_admins(bot)
    lines = [
        "Проверка ADMIN_IDS завершена.",
        f"Отправлено: {sent_count}",
        f"Ошибок: {len(failed)}",
    ]

    if failed:
        lines.append("Подробности ошибок выведены в консоль/лог бота.")

    await message.answer("\n".join(lines))


@router.message(Command("super_admins"))
async def super_admins(message: Message) -> None:
    if not await require_super_admin(message):
        return

    await message.answer(
        "<b>SUPER_ADMIN_IDS</b>\n\n"
        f"{format_id_list(get_super_admin_ids())}"
    )


@router.message(Command("admins"))
async def admins(message: Message) -> None:
    if not await require_super_admin(message):
        return

    await message.answer(
        "<b>ADMIN</b>\n\n"
        "Менеджеры получают новые обращения и могут отвечать сотрудникам.\n\n"
        f"{format_id_list(get_admin_ids())}"
    )


@router.message(Command("ceos"))
async def ceos(message: Message) -> None:
    if not await require_super_admin(message):
        return

    await message.answer(
        "<b>CEO</b>\n\n"
        "CEO могут смотреть отчёт /weekly_report.\n\n"
        f"{format_id_list(get_ceo_ids())}"
    )


@router.message(Command("add_admin"))
async def add_admin(message: Message) -> None:
    await add_role_command(message, ROLE_ADMIN, "менеджер")


@router.message(Command("remove_admin"))
async def remove_admin(message: Message) -> None:
    await remove_role_command(message, ROLE_ADMIN, "менеджер", settings.admin_ids, "ADMIN_IDS")


@router.message(Command("add_ceo"))
async def add_ceo(message: Message) -> None:
    await add_role_command(message, ROLE_CEO, "CEO")


@router.message(Command("remove_ceo"))
async def remove_ceo(message: Message) -> None:
    await remove_role_command(message, ROLE_CEO, "CEO", settings.ceo_ids, "CEO_IDS")


@router.message(StateFilter(None), F.text.in_(MENU_START_TEXTS))
async def main_menu_start_appeal(message: Message, state: FSMContext) -> None:
    lang = get_known_language(message.from_user.id)
    if not lang:
        await ask_language(message, state)
        return

    await start_appeal_flow(message, state, lang)


@router.message(StateFilter(None), F.text.in_(MENU_CHANGE_LANGUAGE_TEXTS))
async def main_menu_change_language(message: Message, state: FSMContext) -> None:
    await ask_language(message, state)


@router.message(StateFilter(None), F.text.in_(MENU_ABOUT_TEXTS))
async def main_menu_about(message: Message, state: FSMContext) -> None:
    lang = get_known_language(message.from_user.id)
    if not lang:
        await ask_language(message, state)
        return

    await message.answer(t(lang, "about_portal"), reply_markup=main_menu_keyboard(lang))


@router.callback_query(F.data.startswith("lang:"), AppealForm.language)
async def choose_language(callback: CallbackQuery, state: FSMContext) -> None:
    lang = callback.data.split(":", 1)[1]
    if lang not in TEXTS:
        await callback.answer()
        return

    set_user_language(callback.from_user.id, lang)
    await state.clear()
    await callback.message.edit_text(t(lang, "language_saved"))
    await callback.message.answer(t(lang, "welcome"), reply_markup=main_menu_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data == "appeal:back")
async def appeal_back(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    lang = data.get("language") or get_known_language(callback.from_user.id) or "ru"
    await state.clear()
    await callback.message.edit_text(t(lang, "menu_returned"))
    await callback.message.answer(t(lang, "welcome"), reply_markup=main_menu_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data == "appeal:new")
async def appeal_new(callback: CallbackQuery, state: FSMContext) -> None:
    lang = get_known_language(callback.from_user.id) or "ru"
    await callback.message.edit_reply_markup(reply_markup=None)
    await start_appeal_flow(callback.message, state, lang)
    await callback.answer()


@router.callback_query(F.data == "menu:home")
async def callback_main_menu(callback: CallbackQuery, state: FSMContext) -> None:
    lang = get_known_language(callback.from_user.id) or "ru"
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(t(lang, "welcome"), reply_markup=main_menu_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data.startswith("type:"), AppealForm.appeal_type)
async def choose_appeal_type(callback: CallbackQuery, state: FSMContext) -> None:
    appeal_type = callback.data.split(":", 1)[1]
    data = await state.get_data()
    lang = data.get("language", "ru")

    if appeal_type not in {"anonymous", "public"}:
        await callback.answer()
        return

    await state.update_data(is_anonymous=appeal_type == "anonymous")

    if appeal_type == "anonymous":
        await state.set_state(AppealForm.department)
        await callback.message.edit_text(t(lang, "ask_department"), reply_markup=departments_keyboard(lang))
    else:
        await state.set_state(AppealForm.full_name)
        await callback.message.edit_text(t(lang, "ask_full_name"))

    await callback.answer()


@router.message(AppealForm.full_name)
async def ask_phone(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = data.get("language", "ru")
    full_name = message.text.strip() if message.text else ""

    if len(full_name) < 3:
        await message.answer(t(lang, "wrong_full_name"))
        return

    await state.update_data(full_name=full_name)
    await state.set_state(AppealForm.phone)
    await message.answer(t(lang, "ask_phone"))


@router.message(AppealForm.phone)
async def ask_department_for_public(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = data.get("language", "ru")
    phone = message.text.strip() if message.text else ""

    if len(phone) < 5:
        await message.answer(t(lang, "wrong_phone"))
        return

    await state.update_data(phone=phone)
    await state.set_state(AppealForm.department)
    await message.answer(t(lang, "ask_department"), reply_markup=departments_keyboard(lang))


@router.callback_query(F.data.startswith("department:"), AppealForm.department)
async def choose_department(callback: CallbackQuery, state: FSMContext) -> None:
    department_key = callback.data.split(":", 1)[1]
    data = await state.get_data()
    lang = data.get("language", "ru")

    if department_key not in DEPARTMENTS:
        await callback.answer()
        return

    await state.update_data(department=DEPARTMENTS[department_key]["ru"])
    await state.set_state(AppealForm.category)
    await callback.message.edit_text(t(lang, "ask_category"), reply_markup=categories_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data.startswith("category:"), AppealForm.category)
async def choose_category(callback: CallbackQuery, state: FSMContext) -> None:
    category_key = callback.data.split(":", 1)[1]
    data = await state.get_data()
    lang = data.get("language", "ru")

    if category_key not in CATEGORIES:
        await callback.answer()
        return

    await state.update_data(category=CATEGORIES[category_key]["ru"])
    await state.set_state(AppealForm.text)
    await callback.message.edit_text(t(lang, "ask_text"))
    await callback.answer()


@router.message(AppealForm.text)
async def save_appeal(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    lang = data.get("language", "ru")
    appeal_text = message.text.strip() if message.text else ""

    if len(appeal_text) < 5:
        await message.answer(t(lang, "wrong_text"))
        return

    is_anonymous = bool(data.get("is_anonymous", True))
    request_id = add_request(
        user_id=message.from_user.id,
        language=lang,
        is_anonymous=is_anonymous,
        full_name=None if is_anonymous else data.get("full_name"),
        phone=None if is_anonymous else data.get("phone"),
        department=data["department"],
        category=data["category"],
        text=appeal_text,
    )

    await notify_admins(bot, request_id)
    await state.clear()
    await message.answer(
        t(lang, "request_saved", request_number=format_request_number(request_id)),
        reply_markup=request_saved_keyboard(lang),
    )


@router.callback_query(F.data.startswith("admin:take:"))
async def admin_take_request(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    request_id = int(callback.data.rsplit(":", 1)[1])
    set_request_status(request_id, STATUS_IN_PROGRESS)
    row = get_request(request_id)
    if not row:
        await callback.answer("Обращение не найдено", show_alert=True)
        return

    await callback.message.answer(make_admin_status_text(row, "Обращение взято в работу"))
    await callback.answer("Статус обновлен")


@router.callback_query(F.data.startswith("admin:reply:"))
async def admin_reply_start(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    request_id = int(callback.data.rsplit(":", 1)[1])
    row = get_request(request_id)
    if not row:
        await callback.answer("Обращение не найдено", show_alert=True)
        return

    await state.set_state(AdminReply.waiting_for_reply)
    await state.update_data(reply_request_id=request_id)
    await callback.message.answer(f"Напишите ответ для обращения {format_request_number(request_id)}.")
    await callback.answer()


@router.message(AdminReply.waiting_for_reply)
async def admin_send_reply(message: Message, state: FSMContext, bot: Bot) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("Нет доступа.")
        await state.clear()
        return

    data = await state.get_data()
    request_id = data.get("reply_request_id")
    row = get_request(request_id)
    reply_text = message.text.strip() if message.text else ""

    if not row:
        await message.answer("Обращение не найдено.")
        await state.clear()
        return

    if len(reply_text) < 2:
        await message.answer("Ответ слишком короткий. Напишите ответ текстом.")
        return

    try:
        await bot.send_message(
            row["user_id"],
            t(row["language"], "admin_reply", request_id=format_request_number(request_id), reply=escape(reply_text)),
            reply_markup=satisfaction_keyboard(request_id),
        )
    except TelegramAPIError:
        await message.answer("Не удалось отправить ответ сотруднику. Возможно, он заблокировал бота.")
    else:
        set_request_admin_reply(request_id, reply_text, STATUS_ANSWERED)
        updated_row = get_request(request_id)
        await message.answer(make_admin_status_text(updated_row, "Ответ отправлен сотруднику"))

    await state.clear()


@router.callback_query(F.data.startswith("rating:"))
async def save_satisfaction_rating(callback: CallbackQuery) -> None:
    parts = callback.data.split(":")
    if len(parts) != 3:
        await callback.answer()
        return

    request_id = int(parts[1])
    rating = int(parts[2])
    row = get_request(request_id)

    if rating not in {1, 2, 3, 4, 5}:
        await callback.answer()
        return

    if not row:
        await callback.answer("Обращение не найдено", show_alert=True)
        return

    if row["user_id"] != callback.from_user.id:
        await callback.answer("Эта оценка доступна только автору обращения", show_alert=True)
        return

    set_satisfaction_rating(request_id, rating)
    lang = row.get("language", "ru")
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(t(lang, "rating_saved"), reply_markup=rating_saved_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:close:"))
async def admin_close_request(callback: CallbackQuery) -> None:
    if not is_admin(callback.from_user.id):
        await callback.answer("Нет доступа", show_alert=True)
        return

    request_id = int(callback.data.rsplit(":", 1)[1])
    set_request_status(request_id, STATUS_CLOSED)
    row = get_request(request_id)
    if not row:
        await callback.answer("Обращение не найдено", show_alert=True)
        return

    await callback.message.answer(make_admin_status_text(row, "Обращение закрыто"))
    await callback.answer("Обращение закрыто")


@router.message(Command("weekly_report"))
async def weekly_report(message: Message) -> None:
    allowed_ids = get_admin_ids() | get_ceo_ids() | get_super_admin_ids()
    if message.from_user.id not in allowed_ids:
        await message.answer("Нет доступа.")
        return

    stats = get_weekly_stats()
    status_counts = stats["statuses"]
    department_counts = stats["departments"]
    category_counts = stats["categories"]
    rating_counts = stats["rating_counts"]
    average_rating = stats["average_rating"]
    average_rating_text = f"{average_rating:.2f}" if average_rating is not None else "нет данных"

    lines = [
        "<b>Отчет за последние 7 дней</b>",
        "",
        f"Всего обращений: <b>{stats['total']}</b>",
        f"Анонимных: <b>{stats['anonymous']}</b>",
        f"Неанонимных: <b>{stats['public']}</b>",
        f"Новых: <b>{status_counts.get(STATUS_NEW, 0)}</b>",
        f"В работе: <b>{status_counts.get(STATUS_IN_PROGRESS, 0)}</b>",
        f"С ответом: <b>{status_counts.get(STATUS_ANSWERED, 0)}</b>",
        f"Закрытых: <b>{status_counts.get(STATUS_CLOSED, 0)}</b>",
        f"Оценили ответы: <b>{stats['rated_count']}</b>",
        f"Средняя оценка удовлетворенности: <b>{average_rating_text}</b>",
        f"Оценок 1: <b>{rating_counts.get(1, 0)}</b>",
        f"Оценок 2: <b>{rating_counts.get(2, 0)}</b>",
        f"Оценок 3: <b>{rating_counts.get(3, 0)}</b>",
        f"Оценок 4: <b>{rating_counts.get(4, 0)}</b>",
        f"Оценок 5: <b>{rating_counts.get(5, 0)}</b>",
        "",
        "<b>По участкам:</b>",
    ]

    if department_counts:
        lines.extend(f"- {escape(name)}: <b>{count}</b>" for name, count in department_counts.items())
    else:
        lines.append("- нет данных")

    lines.append("")
    lines.append("<b>По категориям:</b>")

    if category_counts:
        lines.extend(f"- {escape(name)}: <b>{count}</b>" for name, count in category_counts.items())
    else:
        lines.append("- нет данных")

    await message.answer("\n".join(lines))


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    init_db()

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
