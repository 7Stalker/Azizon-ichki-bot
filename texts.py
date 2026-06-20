STATUS_NEW = "Новое"
STATUS_IN_PROGRESS = "В работе"
STATUS_ANSWERED = "Ответ отправлен"
STATUS_CLOSED = "Закрыто"


TEXTS = {
    "ru": {
        "choose_language": "<b>🌐 Выберите язык / Tilni tanlang</b>",
        "language_saved": "✅ Язык выбран.",
        "welcome": (
            "<b>🏢 AZIZON Ichki Portal</b>\n\n"
            "Здравствуйте!\n"
            "Это внутренний портал для обращений сотрудников.\n\n"
            "Здесь вы можете:\n"
            "• 📝 оставить обращение\n"
            "• 💡 отправить предложение\n"
            "• ⚠️ сообщить о проблеме\n"
            "• 🤝 получить ответ от ответственного менеджера\n\n"
            "Выберите действие ниже 👇"
        ),
        "help": (
            "<b>ℹ️ Помощь</b>\n\n"
            "Нажмите <b>🚀 Начать обращение</b>, выберите тип обращения, участок, категорию и напишите текст.\n\n"
            "Если хотите изменить язык, нажмите <b>🌐 Сменить язык</b>.\n"
            "Чтобы узнать свой Telegram ID, отправьте команду /my_id."
        ),
        "about_portal": (
            "<b>ℹ️ О портале</b>\n\n"
            "AZIZON Ichki Portal помогает сотрудникам быстро и удобно отправлять обращения ответственным менеджерам.\n\n"
            "Можно написать анонимно или указать свои данные для обратной связи."
        ),
        "menu_start_appeal": "🚀 Начать обращение",
        "menu_change_language": "🌐 Сменить язык",
        "menu_about": "ℹ️ О портале",
        "menu_placeholder": "Выберите действие",
        "appeal_format_prompt": (
            "<b>Выберите формат обращения</b>\n\n"
            "🕊 <b>Анонимное</b> — менеджер не увидит ваше имя и телефон.\n"
            "👤 <b>Неанонимное</b> — вы оставляете ФИО и номер телефона для связи."
        ),
        "anonymous_appeal_button": "🕊 Анонимное обращение",
        "public_appeal_button": "👤 Неанонимное обращение",
        "back_button": "⬅️ Назад",
        "home_button": "🏠 Главное меню",
        "send_another_button": "➕ Отправить ещё обращение",
        "new_appeal_button": "➕ Отправить новое обращение",
        "menu_returned": "🏠 Главное меню",
        "choose_appeal_type": "Выберите тип обращения:",
        "anonymous": "Анонимное",
        "public": "Неанонимное",
        "ask_full_name": "Напишите ваше ФИО:",
        "wrong_full_name": "Пожалуйста, напишите ФИО текстом.",
        "ask_phone": "Напишите ваш номер телефона:",
        "wrong_phone": "Пожалуйста, напишите корректный номер телефона.",
        "ask_department": "Выберите участок/отдел:",
        "ask_category": "Выберите категорию обращения:",
        "ask_text": "Напишите текст обращения:",
        "wrong_text": "Пожалуйста, напишите обращение подробнее.",
        "request_saved": (
            "<b>✅ Обращение принято</b>\n\n"
            "Спасибо. Ваше обращение успешно отправлено.\n\n"
            "<b>Номер обращения:</b> {request_number} <b>Статус:</b> Новое\n\n"
            "Ответственный менеджер рассмотрит обращение.\n"
            "Ответ придёт вам в этом боте. Пожалуйста, ожидайте."
        ),
        "admin_reply": (
            "<b>💬 Ответ по обращению {request_id}</b>\n\n"
            "Ответственный менеджер отправил ответ:\n\n"
            "“{reply}”\n\n"
            "Пожалуйста, оцените, насколько вы удовлетворены ответом."
        ),
        "satisfaction_prompt": "Пожалуйста, оцените, насколько вы удовлетворены ответом.",
        "rating_saved": (
            "<b>✅ Спасибо за оценку!</b>\n\n"
            "Ваше мнение помогает улучшать внутренние процессы AZIZON."
        ),
        "my_id": "Ваш Telegram ID: <code>{user_id}</code>",
    },
    "uz": {
        "choose_language": "<b>🌐 Выберите язык / Tilni tanlang</b>",
        "language_saved": "✅ Til tanlandi.",
        "welcome": (
            "<b>🏢 AZIZON Ichki Portal</b>\n\n"
            "Assalomu alaykum!\n"
            "Bu xodimlar murojaatlari uchun ichki portal.\n\n"
            "Bu yerda siz:\n"
            "• 📝 murojaat qoldirishingiz\n"
            "• 💡 taklif yuborishingiz\n"
            "• ⚠️ muammo haqida yozishingiz\n"
            "• 🤝 mas’ul menejerdan javob olishingiz mumkin\n\n"
            "Quyidagi tugmani tanlang 👇"
        ),
        "help": (
            "<b>ℹ️ Yordam</b>\n\n"
            "<b>🚀 Murojaat boshlash</b> tugmasini bosing, murojaat turi, bo‘lim va kategoriyani tanlang, keyin matn yozing.\n\n"
            "Tilni almashtirish uchun <b>🌐 Tilni o‘zgartirish</b> tugmasini bosing.\n"
            "Telegram ID ni bilish uchun /my_id buyrug‘ini yuboring."
        ),
        "about_portal": (
            "<b>ℹ️ Portal haqida</b>\n\n"
            "AZIZON Ichki Portal xodimlarga murojaatlarini mas’ul menejerlarga tez va qulay yuborishga yordam beradi.\n\n"
            "Murojaatni anonim yoki shaxsiy ma’lumotlar bilan yuborish mumkin."
        ),
        "menu_start_appeal": "🚀 Murojaat boshlash",
        "menu_change_language": "🌐 Tilni o‘zgartirish",
        "menu_about": "ℹ️ Portal haqida",
        "menu_placeholder": "Tugmani tanlang",
        "appeal_format_prompt": (
            "<b>Murojaat formatini tanlang</b>\n\n"
            "🕊 <b>Anonim</b> — menejer ismingiz va telefon raqamingizni ko‘rmaydi.\n"
            "👤 <b>Ochiq</b> — F.I.Sh. va telefon raqamingizni qoldirasiz."
        ),
        "anonymous_appeal_button": "🕊 Anonim murojaat",
        "public_appeal_button": "👤 Ochiq murojaat",
        "back_button": "⬅️ Orqaga",
        "home_button": "🏠 Asosiy menyu",
        "send_another_button": "➕ Yana murojaat yuborish",
        "new_appeal_button": "➕ Yangi murojaat yuborish",
        "menu_returned": "🏠 Asosiy menyu",
        "choose_appeal_type": "Murojaat turini tanlang:",
        "anonymous": "Anonim",
        "public": "Anonim emas",
        "ask_full_name": "F.I.Sh. ni yozing:",
        "wrong_full_name": "Iltimos, F.I.Sh. ni matn ko‘rinishida yozing.",
        "ask_phone": "Telefon raqamingizni yozing:",
        "wrong_phone": "Iltimos, to‘g‘ri telefon raqamini yozing.",
        "ask_department": "Uchastka/bo‘limni tanlang:",
        "ask_category": "Murojaat kategoriyasini tanlang:",
        "ask_text": "Murojaat matnini yozing:",
        "wrong_text": "Iltimos, murojaatni batafsilroq yozing.",
        "request_saved": (
            "<b>✅ Murojaat qabul qilindi</b>\n\n"
            "Rahmat. Murojaatingiz muvaffaqiyatli yuborildi.\n\n"
            "<b>Murojaat raqami:</b> {request_number} <b>Status:</b> Yangi\n\n"
            "Mas’ul menejer murojaatingizni ko‘rib chiqadi.\n"
            "Javob ushbu bot orqali yuboriladi. Iltimos, kuting."
        ),
        "admin_reply": (
            "<b>💬 {request_id} murojaati bo‘yicha javob</b>\n\n"
            "Mas’ul menejer javob yubordi:\n\n"
            "“{reply}”\n\n"
            "Iltimos, javobdan qanchalik mamnun ekaningizni baholang."
        ),
        "satisfaction_prompt": "Iltimos, javobdan qanchalik mamnun ekaningizni baholang.",
        "rating_saved": (
            "<b>✅ Baholaganingiz uchun rahmat!</b>\n\n"
            "Fikringiz AZIZON ichki jarayonlarini yaxshilashga yordam beradi."
        ),
        "my_id": "Sizning Telegram ID: <code>{user_id}</code>",
    },
}


DEPARTMENTS = {
    "production": {"icon": "🏭", "ru": "Производство", "uz": "Ishlab chiqarish"},
    "warehouse": {"icon": "📦", "ru": "Склад", "uz": "Ombor"},
    "logistics": {"icon": "🚚", "ru": "Логистика", "uz": "Logistika"},
    "sales": {"icon": "🛒", "ru": "Продажи", "uz": "Savdo"},
    "administration": {"icon": "🏢", "ru": "Администрация", "uz": "Administratsiya"},
    "other": {"icon": "➕", "ru": "Другое", "uz": "Boshqa"},
}


CATEGORIES = {
    "complaint": {"icon": "⚠️", "ru": "Жалоба", "uz": "Shikoyat"},
    "question": {"icon": "❓", "ru": "Вопрос", "uz": "Savol"},
    "suggestion": {"icon": "💡", "ru": "Предложение", "uz": "Taklif"},
    "conflict": {"icon": "🤝", "ru": "Конфликт", "uz": "Nizo"},
    "rule_violation": {"icon": "🚫", "ru": "Нарушение правил", "uz": "Qoidabuzarlik"},
    "improvement_idea": {"icon": "📈", "ru": "Идея по улучшению", "uz": "Yaxshilash g‘oyasi"},
    "other": {"icon": "➕", "ru": "Другое", "uz": "Boshqa"},
}
