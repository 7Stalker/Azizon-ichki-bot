# Установка AZIZON HR Bot на внутренний Ubuntu-сервер

Короткая инструкция для IT-специалиста AZIZON.

## 1. Установите системные пакеты

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
```

## 2. Разместите проект

Распакуйте архив в каталог:

```text
/opt/azizon-hr-bot
```

Пример:

```bash
sudo mkdir -p /opt/azizon-hr-bot
sudo unzip azizon_hr_bot_delivery.zip -d /opt/azizon-hr-bot
cd /opt/azizon-hr-bot
```

Если ZIP содержит верхнюю папку `delivery`, перенесите её содержимое в `/opt/azizon-hr-bot`.

## 3. Создайте виртуальное окружение

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Настройте переменные

```bash
cp .env.example .env
nano .env
```

Заполните:

```env
BOT_TOKEN=
ADMIN_IDS=
CEO_IDS=
SUPER_ADMIN_IDS=
```

- `BOT_TOKEN` выдаёт `@BotFather`.
- Telegram ID можно узнать через `/my_id` после запуска бота.
- Несколько ID указываются через запятую.
- `ADMIN` получает обращения и отвечает сотрудникам.
- `CEO` смотрит недельные отчёты.
- `SUPER_ADMIN` управляет ролями и статистикой, но не получает обращения, если отдельно не добавлен как `ADMIN`.

Защитите файл:

```bash
chmod 600 .env
```

## 5. Проверьте ручной запуск

```bash
python -m compileall .
python main.py
```

При успешном запуске появится `Start polling`. Проверьте `/start`, затем остановите процесс через `Ctrl + C`.

## 6. Настройте systemd

Создайте системного пользователя и назначьте владельца:

```bash
sudo adduser --system --group --home /opt/azizon-hr-bot azizonbot
sudo chown -R azizonbot:azizonbot /opt/azizon-hr-bot
```

Скопируйте пример service:

```bash
sudo cp deploy/azizon-hr-bot.service.example /etc/systemd/system/azizon-hr-bot.service
sudo systemctl daemon-reload
sudo systemctl enable --now azizon-hr-bot
```

Проверьте:

```bash
sudo systemctl status azizon-hr-bot
sudo journalctl -u azizon-hr-bot -f
```

## 7. Обновление и перезапуск

После замены файлов или изменения `.env`:

```bash
cd /opt/azizon-hr-bot
sudo -u azizonbot .venv/bin/pip install -r requirements.txt
sudo systemctl restart azizon-hr-bot
sudo systemctl status azizon-hr-bot
```

## 8. Резервная копия SQLite

База хранится в:

```text
storage/bot.db
```

Безопасная ручная копия:

```bash
sudo systemctl stop azizon-hr-bot
cp storage/bot.db storage/bot-$(date +%F-%H%M).db
sudo systemctl start azizon-hr-bot
```

Полная документация и описание команд находятся в `README.md`.
