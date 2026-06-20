from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from texts import CATEGORIES, DEPARTMENTS, TEXTS


def language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
                InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="lang:uz"),
            ]
        ]
    )


def main_menu_keyboard(lang: str) -> ReplyKeyboardMarkup:
    labels = TEXTS[lang]
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=labels["menu_start_appeal"])],
            [
                KeyboardButton(text=labels["menu_change_language"]),
                KeyboardButton(text=labels["menu_about"]),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder=labels["menu_placeholder"],
    )


def appeal_type_keyboard(lang: str) -> InlineKeyboardMarkup:
    labels = TEXTS[lang]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=labels["anonymous_appeal_button"], callback_data="type:anonymous")],
            [InlineKeyboardButton(text=labels["public_appeal_button"], callback_data="type:public")],
            [InlineKeyboardButton(text=labels["back_button"], callback_data="appeal:back")],
        ]
    )


def departments_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"{value['icon']} {value[lang]}", callback_data=f"department:{key}")]
            for key, value in DEPARTMENTS.items()
        ]
    )


def categories_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"{value['icon']} {value[lang]}", callback_data=f"category:{key}")]
            for key, value in CATEGORIES.items()
        ]
    )


def admin_request_keyboard(request_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Взять в работу",
                    callback_data=f"admin:take:{request_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="💬 Ответить",
                    callback_data=f"admin:reply:{request_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="✔️ Закрыть",
                    callback_data=f"admin:close:{request_id}",
                )
            ],
        ]
    )


def satisfaction_keyboard(request_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⭐ 1", callback_data=f"rating:{request_id}:1"),
                InlineKeyboardButton(text="⭐⭐ 2", callback_data=f"rating:{request_id}:2"),
            ],
            [
                InlineKeyboardButton(text="⭐⭐⭐ 3", callback_data=f"rating:{request_id}:3"),
                InlineKeyboardButton(text="⭐⭐⭐⭐ 4", callback_data=f"rating:{request_id}:4"),
            ],
            [
                InlineKeyboardButton(text="⭐⭐⭐⭐⭐ 5", callback_data=f"rating:{request_id}:5"),
            ],
        ]
    )


def request_saved_keyboard(lang: str) -> InlineKeyboardMarkup:
    labels = TEXTS[lang]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=labels["send_another_button"],
                    callback_data="appeal:new",
                )
            ],
            [
                InlineKeyboardButton(
                    text=labels["home_button"],
                    callback_data="menu:home",
                )
            ],
        ]
    )


def rating_saved_keyboard(lang: str) -> InlineKeyboardMarkup:
    labels = TEXTS[lang]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=labels["new_appeal_button"],
                    callback_data="appeal:new",
                )
            ],
            [
                InlineKeyboardButton(
                    text=labels["home_button"],
                    callback_data="menu:home",
                )
            ],
        ]
    )
