# BEARCLOUD — Roadmap сервисов

Перспективные сервисы для публикации через Caddy на bear-core.

---

## Текущие (в продакшене)

| Домен | Назначение | Backend |
|-------|------------|---------|
| pinguin.bearcloud.one | Файлообменник | 192.168.1.99:3000 (Pingvin Share) |
| cloud.bearcloud.one | Облако | 192.168.1.99:30027 (Nextcloud) |

---

## В разработке

| Домен | Назначение | Стек |
|-------|------------|------|
| **scribe.bearcloud.one** | Транскрипция аудио/видео | Whisper + Gradio + OpenAI |

---

## Перспективные

| Домен | Назначение | Возможный стек |
|-------|------------|----------------|
| **vision.bearcloud.one** | Анализ изображений | LLaVA / GPT-4o Vision / local vision model + Gradio |
| **search.bearcloud.one** | Персональный поиск по знаниям | Embeddings + vector DB (Qdrant / Chroma) + LLM |
| **doc.bearcloud.one** | OCR документов + индексация | Tesseract / PaddleOCR + embeddings + search |

---

## Инфраструктурные сервисы

| Сервис | Назначение | Стек |
|--------|------------|------|
| **Fleet DNS Control** | Централизованный DNS-контроль для флота | Cloudflare Gateway (Zero Trust) + OPNsense |

См. [fleet-dns-control.md](fleet-dns-control.md) — архитектура, политики, VLAN, аналитика.

---

## Общая архитектура

Все сервисы публикуются через единый reverse proxy (Caddy на bear-core):

```text
*.bearcloud.one
      │
      ▼
[Cloudflare DNS] → внешний IP
      │
      ▼
[Роутер] port forward 80/443
      │
      ▼
[bear-core] Caddy
      ├── scribe.bearcloud.one   →  127.0.0.1:7860   (whisper-transcriber)
      ├── vision.bearcloud.one   →  127.0.0.1:78XX   (TBD)
      ├── search.bearcloud.one   →  127.0.0.1:78XX   (TBD)
      ├── doc.bearcloud.one      →  127.0.0.1:78XX   (TBD)
      ├── pinguin.bearcloud.one  →  192.168.1.99:3000
      └── cloud.bearcloud.one    →  192.168.1.99:30027
```

---

## Примечания

- Для каждого нового сервиса: создать A-запись в Cloudflare, добавить блок в Caddyfile, reload Caddy.
- AI-сервисы (scribe, vision, search, doc) могут работать на bear-core локально или на отдельном GPU-узле.
- При необходимости — ограничение доступа через basic auth / IP whitelist в Caddy.
