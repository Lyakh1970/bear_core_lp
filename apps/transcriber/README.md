# Whisper Transcriber

Gradio-приложение для транскрипции аудио/видео через Whisper (medium) с опциональным переводом через OpenAI GPT-4o-mini.

---

## Стек / Архитектура

| Слой | Компонент |
|------|-----------|
| **ОС** | Ubuntu Server |
| **Управление процессом** | systemd service |
| **Окружение Python** | venv (`/opt/whisper-transcriber/venv/`) |
| **Транскрипция** | Whisper (модель medium) |
| **Web UI** | Gradio (порт 7860) |
| **Reverse proxy** | Caddy на bear-core |
| **TLS / DNS** | Cloudflare (DNS only) + Let's Encrypt через Caddy |
| **Перевод** | OpenAI API (GPT-4o-mini) |

```text
Internet
   ↓
Cloudflare (DNS + TLS)
   ↓
Caddy (reverse proxy)
   ↓
Gradio app (UI)
   ↓
Whisper (local transcription)
   ↓
OpenAI API (translation)
```

**Управление:**

```text
systemd service (whisper-transcriber.service)
   ↓
/opt/whisper-transcriber/
   ↓
Python venv + app.py
```

---

## Структура каталогов

```
/opt/whisper-transcriber/
├── app.py                      # основной скрипт
├── .env                        # переменные окружения (OPENAI_API_KEY)
├── venv/                       # Python virtual environment
└── whisper-transcriber.service # копия unit-файла (оригинал в /etc/systemd/system/)
```

---

## Установка

### 1. Создать каталог и venv

```bash
sudo mkdir -p /opt/whisper-transcriber
sudo chown bear:bear /opt/whisper-transcriber
cd /opt/whisper-transcriber
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install openai-whisper gradio openai
```

### 2. Скопировать app.py

```bash
cp /path/to/app.py /opt/whisper-transcriber/app.py
```

### 3. Создать .env с ключом OpenAI

```bash
echo 'OPENAI_API_KEY=sk-YOUR_REAL_KEY' > /opt/whisper-transcriber/.env
```

### 4. Скопировать systemd unit

```bash
sudo cp whisper-transcriber.service /etc/systemd/system/
```

---

## Проверка и запуск

```bash
# Права на .env (только владелец)
sudo chmod 600 /opt/whisper-transcriber/.env
sudo chown bear:bear /opt/whisper-transcriber/.env

# Перечитать unit-файлы и перезапустить сервис
sudo systemctl daemon-reload
sudo systemctl restart whisper-transcriber

# Проверить, что переменная окружения передана
sudo systemctl show whisper-transcriber --property=Environment

# Проверить, что порт 7860 слушается
ss -tulpn | grep 7860

# Проверить ответ приложения
curl http://127.0.0.1:7860
```

---

## Публикация через Caddy (опционально)

Добавить в `/etc/caddy/Caddyfile`:

```caddyfile
transcriber.bearcloud.one {
    reverse_proxy 127.0.0.1:7860
}
```

Затем:

```bash
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

---

## Файлы в репозитории

| Файл | Назначение |
|------|------------|
| `app.py` | Основной скрипт Gradio |
| `requirements.txt` | Зависимости Python |
| `whisper-transcriber.service` | Systemd unit |
| `.env` | Шаблон переменных окружения (**не коммитить с реальным ключом**) |
