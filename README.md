# AZIZON Ichki Portal Telegram Bot

Telegram-бот для внутреннего HR-портала компании AZIZON. Бот принимает анонимные и неанонимные обращения сотрудников, сохраняет их в SQLite, отправляет обращения администраторам, позволяет менеджеру ответить сотруднику и собирает оценку удовлетворённости.

## Возможности

- выбор языка: русский или o‘zbekcha;
- главное меню без ручного ввода команд;
- анонимные и неанонимные обращения;
- выбор участка/отдела и категории;
- отправка обращений администраторам;
- кнопки администратора: взять в работу, ответить, закрыть;
- ответ сотруднику прямо в боте;
- оценка удовлетворённости ответом от 1 до 5;
- отчёт `/weekly_report` за последние 7 дней для администраторов и CEO.

## Готовность к деплою

Проект готов к запуску на Ubuntu VPS через `systemd`, включая DigitalOcean Droplet с Ubuntu.

Что уже есть:

- `main.py` запускает aiogram 3 bot polling;
- `.env` используется для `BOT_TOKEN`, `ADMIN_IDS`, `CEO_IDS`, `SUPER_ADMIN_IDS`;
- `requirements.txt` содержит зависимости;
- SQLite-база создаётся автоматически в `storage/bot.db`;
- `.env` и база исключены из git через `.gitignore`;
- код проходит проверку `python -m compileall .`.

Важно для 24/7:

- храните `.env` только на сервере и не отправляйте токен в чат;
- делайте резервные копии `storage/bot.db`;
- после изменения `.env` или кода перезапускайте service.

## Системные требования

- Ubuntu 22.04/24.04 или совместимый Linux-сервер;
- Python 3.10 или новее;
- доступ сервера к Telegram API через интернет;
- около 200 МБ свободного места для проекта, виртуального окружения и базы;
- `systemd` для запуска 24/7.

## Локальный запуск

Создайте виртуальное окружение:

```bash
python -m venv .venv
```

Активируйте окружение.

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Установите зависимости:

```bash
pip install -r requirements.txt
```

Создайте `.env`:

```bash
cp .env.example .env
```

Заполните `.env` своими значениями:

```env
BOT_TOKEN=PASTE_TELEGRAM_BOT_TOKEN_HERE
ADMIN_IDS=PASTE_ADMIN_TELEGRAM_IDS_HERE
CEO_IDS=PASTE_CEO_TELEGRAM_IDS_HERE
SUPER_ADMIN_IDS=PASTE_SUPER_ADMIN_TELEGRAM_IDS_HERE
```

`ADMIN_IDS`, `CEO_IDS` и `SUPER_ADMIN_IDS` указываются через запятую:

```env
ADMIN_IDS=111111111,222222222
CEO_IDS=333333333
SUPER_ADMIN_IDS=444444444
```

`SUPER_ADMIN_IDS` - это владельцы/ответственные люди, которые могут управлять менеджерами и CEO прямо через команды бота.

## Как получить BOT_TOKEN

1. Откройте в Telegram официального бота `@BotFather`.
2. Отправьте команду `/newbot`.
3. Укажите название и username нового бота.
4. BotFather выдаст токен.
5. Вставьте токен в `BOT_TOKEN` в локальном файле `.env`.

Не добавляйте токен в `.env.example`, README, Git и переписку.

Запустите бота:

```bash
python main.py
```

После запуска откройте Telegram и отправьте боту `/start`.

## Как узнать Telegram ID

В этом боте отправьте команду:

```text
/my_id
```

Полученный ID можно добавить в `ADMIN_IDS`, `CEO_IDS`, `SUPER_ADMIN_IDS` или выдать роль через команды super admin.

## Управление менеджерами и CEO через бота

Сначала добавьте хотя бы один Telegram ID в `SUPER_ADMIN_IDS` в `.env`.

Super admin может управлять ролями командами:

```text
/whoami
/super_admins
/admins
/add_admin 123456789
/remove_admin 123456789
/ceos
/add_ceo 123456789
/remove_ceo 123456789
```

Также можно ответить командой на сообщение пользователя в боте:

```text
/add_admin
```

Роли в боте:

- `SUPER_ADMIN` управляет ботом: смотрит списки ролей, добавляет и удаляет менеджеров и CEO, может смотреть `/weekly_report`;
- `ADMIN` получает новые обращения, берёт их в работу, отвечает сотрудникам и закрывает обращения;
- `CEO` смотрит отчёты через `/weekly_report`;
- `Сотрудник` создаёт анонимные или открытые обращения, получает ответ менеджера и оценивает удовлетворённость;
- если вы хотите только управлять ботом, ваш ID должен быть только в `SUPER_ADMIN_IDS`, а не в `ADMIN_IDS`.

Команда `/whoami` показывает ваш Telegram ID и текущие роли.

Команда `/super_admins` показывает список текущих `SUPER_ADMIN_IDS`. Она доступна только super admin.

Команда `/admins` показывает текущих менеджеров. Она доступна только super admin.

Команда `/ceos` показывает текущих CEO. Она доступна только super admin.

Менеджер, добавленный через `/add_admin`, получает права:

- получать новые обращения;
- брать обращение в работу;
- отвечать сотруднику;
- закрывать обращение;
- смотреть `/weekly_report`;
- запускать `/test_admins`.

CEO, добавленный через `/add_ceo`, получает доступ к `/weekly_report`.

Важно:

- роли, добавленные командами, сохраняются в SQLite;
- после команд `/add_admin`, `/remove_admin`, `/add_ceo`, `/remove_ceo` перезапускать бота не нужно;
- если ID указан прямо в `.env` в `ADMIN_IDS` или `CEO_IDS`, удалить его командой нельзя полностью: нужно убрать ID из `.env` и перезапустить бота;
- `SUPER_ADMIN` сам по себе не получает новые обращения. Чтобы получать обращения, этот же ID нужно добавить в `ADMIN_IDS` или через `/add_admin`;
- `SUPER_ADMIN_IDS` управляется через `.env`, чтобы не потерять контроль над ботом.

## Где хранится база

SQLite-база создаётся автоматически:

```text
storage/bot.db
```

Для резервной копии достаточно скопировать этот файл, когда бот остановлен:

```bash
cp storage/bot.db storage/bot-backup.db
```

## Деплой на DigitalOcean Ubuntu VPS через systemd

Ниже основной рекомендуемый вариант для работы 24/7. Инструкция подходит для DigitalOcean Droplet и других Ubuntu VPS.

### 1. Подключитесь к серверу

На своём компьютере выполните:

```bash
ssh root@YOUR_SERVER_IP
```

Замените `YOUR_SERVER_IP` на IP вашего VPS.

### 2. Обновите сервер и установите Python

```bash
apt update
apt upgrade -y
apt install -y python3 python3-venv python3-pip git
```

Проверьте Python:

```bash
python3 --version
```

### 3. Создайте отдельного пользователя для бота

Так безопаснее, чем запускать бота от `root`.

```bash
adduser --disabled-password --gecos "" azizonbot
```

### 4. Загрузите проект на сервер

Рекомендуемая папка:

```text
/opt/azizon-hr-bot
```

Создайте её:

```bash
mkdir -p /opt/azizon-hr-bot
chown -R azizonbot:azizonbot /opt/azizon-hr-bot
```

Вариант A: если проект хранится в GitHub/GitLab:

```bash
cd /opt
git clone YOUR_REPOSITORY_URL azizon-hr-bot
chown -R azizonbot:azizonbot /opt/azizon-hr-bot
```

Вариант B: если загружаете файлы с компьютера через `scp`:

```bash
scp -r ./telegram-python-hr-azizon-1-aiogram root@YOUR_SERVER_IP:/opt/azizon-hr-bot
ssh root@YOUR_SERVER_IP
chown -R azizonbot:azizonbot /opt/azizon-hr-bot
```

Не загружайте `.venv`, `__pycache__`, локальные логи и тестовые файлы. `.env` лучше создать прямо на сервере.

### 5. Создайте виртуальное окружение

```bash
cd /opt/azizon-hr-bot
sudo -u azizonbot python3 -m venv .venv
```

### 6. Установите зависимости

```bash
sudo -u azizonbot /opt/azizon-hr-bot/.venv/bin/pip install --upgrade pip
sudo -u azizonbot /opt/azizon-hr-bot/.venv/bin/pip install -r requirements.txt
```

### 7. Создайте `.env` на сервере

```bash
cd /opt/azizon-hr-bot
nano .env
```

Вставьте шаблон и замените значения на свои:

```env
BOT_TOKEN=PASTE_TELEGRAM_BOT_TOKEN_HERE
ADMIN_IDS=PASTE_ADMIN_TELEGRAM_IDS_HERE
CEO_IDS=PASTE_CEO_TELEGRAM_IDS_HERE
SUPER_ADMIN_IDS=PASTE_SUPER_ADMIN_TELEGRAM_IDS_HERE
```

Сохранить в `nano`:

- `Ctrl + O`
- `Enter`
- `Ctrl + X`

Ограничьте доступ к `.env`:

```bash
chown azizonbot:azizonbot /opt/azizon-hr-bot/.env
chmod 600 /opt/azizon-hr-bot/.env
```

### 8. Проверьте запуск вручную

```bash
cd /opt/azizon-hr-bot
sudo -u azizonbot /opt/azizon-hr-bot/.venv/bin/python main.py
```

Если всё хорошо, в консоли появится примерно:

```text
Start polling
Run polling for bot ...
```

Остановите ручной запуск:

```bash
Ctrl + C
```

### 9. Создайте systemd service

Создайте файл:

```bash
nano /etc/systemd/system/azizon-hr-bot.service
```

Вставьте:

```ini
[Unit]
Description=AZIZON Ichki Portal Telegram Bot
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=azizonbot
Group=azizonbot
WorkingDirectory=/opt/azizon-hr-bot
EnvironmentFile=/opt/azizon-hr-bot/.env
ExecStart=/opt/azizon-hr-bot/.venv/bin/python /opt/azizon-hr-bot/main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Такой же пример есть в файле:

```text
deploy/azizon-hr-bot.service.example
```

### 10. Включите автозапуск и запустите бота

```bash
systemctl daemon-reload
systemctl enable azizon-hr-bot
systemctl start azizon-hr-bot
```

Проверьте статус:

```bash
systemctl status azizon-hr-bot
```

Если статус `active (running)`, бот работает 24/7.

### 11. Смотреть логи

Показать последние логи:

```bash
journalctl -u azizon-hr-bot -n 100
```

Смотреть логи в реальном времени:

```bash
journalctl -u azizon-hr-bot -f
```

Выйти из просмотра логов:

```bash
Ctrl + C
```

### 12. Перезапустить бота после изменений

Если изменили код или `.env`:

```bash
systemctl restart azizon-hr-bot
```

Проверить статус:

```bash
systemctl status azizon-hr-bot
```

Проверить логи:

```bash
journalctl -u azizon-hr-bot -n 100
```

### 13. Обновить код из Git

Если проект загружен через Git:

```bash
cd /opt/azizon-hr-bot
git pull
sudo -u azizonbot /opt/azizon-hr-bot/.venv/bin/pip install -r requirements.txt
systemctl restart azizon-hr-bot
```

### 14. Остановить или запустить вручную

Остановить:

```bash
systemctl stop azizon-hr-bot
```

Запустить:

```bash
systemctl start azizon-hr-bot
```

Перезапустить:

```bash
systemctl restart azizon-hr-bot
```

## Частые ошибки на сервере

### Бот не отвечает

Проверьте статус:

```bash
systemctl status azizon-hr-bot
```

Проверьте логи:

```bash
journalctl -u azizon-hr-bot -n 100
```

### Ошибка с BOT_TOKEN

Проверьте, что `.env` существует:

```bash
ls -la /opt/azizon-hr-bot/.env
```

Проверьте, что service видит файл:

```bash
systemctl cat azizon-hr-bot
```

Не публикуйте токен в чатах и скриншотах.

### Администратору не приходит обращение

Администратор должен сначала открыть бота и нажать `/start`. Потом можно выполнить `/my_id` и добавить правильный ID в `ADMIN_IDS`.

После изменения `.env`, включая `ADMIN_IDS`, `CEO_IDS` или `SUPER_ADMIN_IDS`:

```bash
systemctl restart azizon-hr-bot
```

## Короткий список команд для DigitalOcean

Ниже быстрый вариант для копирования по очереди. Замените `YOUR_SERVER_IP` и `YOUR_REPOSITORY_URL` на свои значения.

На своём компьютере:

```bash
ssh root@YOUR_SERVER_IP
```

На сервере:

```bash
apt update
apt upgrade -y
apt install -y python3 python3-venv python3-pip git
adduser --disabled-password --gecos "" azizonbot
cd /opt
git clone YOUR_REPOSITORY_URL azizon-hr-bot
chown -R azizonbot:azizonbot /opt/azizon-hr-bot
cd /opt/azizon-hr-bot
sudo -u azizonbot python3 -m venv .venv
sudo -u azizonbot /opt/azizon-hr-bot/.venv/bin/pip install --upgrade pip
sudo -u azizonbot /opt/azizon-hr-bot/.venv/bin/pip install -r requirements.txt
nano .env
```

В `.env` вставьте и заполните:

```env
BOT_TOKEN=PASTE_TELEGRAM_BOT_TOKEN_HERE
ADMIN_IDS=PASTE_ADMIN_IDS_HERE
CEO_IDS=PASTE_CEO_IDS_HERE
SUPER_ADMIN_IDS=PASTE_SUPER_ADMIN_IDS_HERE
```

После сохранения `.env`:

```bash
chown azizonbot:azizonbot /opt/azizon-hr-bot/.env
chmod 600 /opt/azizon-hr-bot/.env
sudo -u azizonbot /opt/azizon-hr-bot/.venv/bin/python main.py
```

Если бот запустился, остановите ручной запуск:

```bash
Ctrl + C
```

Создайте systemd service:

```bash
nano /etc/systemd/system/azizon-hr-bot.service
```

Вставьте содержимое из `deploy/azizon-hr-bot.service.example`, затем выполните:

```bash
systemctl daemon-reload
systemctl enable azizon-hr-bot
systemctl start azizon-hr-bot
systemctl status azizon-hr-bot
```

Логи:

```bash
journalctl -u azizon-hr-bot -f
```

Перезапуск после изменений:

```bash
cd /opt/azizon-hr-bot
git pull
sudo -u azizonbot /opt/azizon-hr-bot/.venv/bin/pip install -r requirements.txt
systemctl restart azizon-hr-bot
systemctl status azizon-hr-bot
```

## Альтернативные варианты деплоя

### Render Background Worker

Можно создать Background Worker, указать Python build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
python main.py
```

Переменные `BOT_TOKEN`, `ADMIN_IDS`, `CEO_IDS`, `SUPER_ADMIN_IDS` добавляются в Render Dashboard в разделе Environment.

### Railway

Можно создать Python service из GitHub-репозитория. Railway установит зависимости из `requirements.txt`. Start command:

```bash
python main.py
```

Переменные `BOT_TOKEN`, `ADMIN_IDS`, `CEO_IDS`, `SUPER_ADMIN_IDS` добавляются в Variables.

### PythonAnywhere Always-On Task

На платном тарифе PythonAnywhere можно создать Always-On Task:

```bash
cd /home/YOUR_USERNAME/azizon-hr-bot && /home/YOUR_USERNAME/azizon-hr-bot/.venv/bin/python main.py
```

`.env` создаётся в папке проекта. В нём нужны `BOT_TOKEN`, `ADMIN_IDS`, `CEO_IDS`, `SUPER_ADMIN_IDS`. Always-On Task будет держать polling-процесс запущенным.

## Рекомендация

Для рабочего HR-бота лучше использовать Ubuntu VPS + `systemd`: это самый понятный и надёжный вариант для 24/7, логов, перезапуска и автозапуска после перезагрузки сервера.
