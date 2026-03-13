# Caddy на Bear Dev Server — установка и базовая настройка

Официальная установка через APT-репозиторий Caddy на Ubuntu/Debian (bear-core-lp).

---

## Что должно быть в итоге

- **Caddy** принимает запросы на домен (например `pinguin.bearcloud.one`) или на локальный IP.
- Проксирует их на внутренний сервис (например `http://192.168.1.99:3000`).
- При использовании домена — автоматически получает и обновляет HTTPS-сертификаты (Let's Encrypt), если DNS и порты 80/443 настроены.

---

## Предварительные условия

1. bear-core постоянно включён и доступен в сети.
2. Для публичного HTTPS: домен указывает на внешний IP сети, где стоит bear-core.
3. На роутере проброшены TCP 80 и 443 на IP bear-core.

Без этого Caddy не сможет пройти HTTP-проверку и выдать публичный сертификат. Для начала можно поднять только LAN-доступ, а публичный HTTPS сделать вторым этапом.

---

## Установка (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install -y debian-keyring debian-archive-keyring apt-transport-https curl

curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' \
  | sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg

curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' \
  | sudo tee /etc/apt/sources.list.d/caddy-stable.list > /dev/null

sudo apt update
sudo apt install -y caddy
```

Проверка:

```bash
caddy version
systemctl status caddy
```

---

## Конфигурация

- Файл: `/etc/caddy/Caddyfile`
- Редактирование: `sudo nano /etc/caddy/Caddyfile`

### Вариант 1 — только LAN (тест без домена)

```caddyfile
http://192.168.1.199 {
    reverse_proxy 192.168.1.99:3000
}
```

Где `192.168.1.199` — IP bear-core в LAN, `192.168.1.99:3000` — Pinguin.  
Проверка в браузере: `http://192.168.1.199`.

### Вариант 2 — публичный домен с HTTPS

После настройки DNS и проброса портов:

```caddyfile
pinguin.bearcloud.one {
    reverse_proxy 192.168.1.99:3000
}
```

Caddy сам получит сертификат и включит редирект HTTP → HTTPS.

---

## Проверка и применение конфига

```bash
sudo caddy validate --config /etc/caddy/Caddyfile
sudo caddy fmt --overwrite /etc/caddy/Caddyfile   # опционально: форматирование
sudo systemctl reload caddy
# или при необходимости:
sudo systemctl restart caddy
```

Логи:

```bash
journalctl -u caddy -f
journalctl -u caddy -n 50 --no-pager
```

---

## Проверка доступности бэкенда

Перед настройкой прокси убедиться, что с bear-core до Pinguin есть связность:

```bash
curl -I http://192.168.1.99:3000
# или
curl http://192.168.1.99:3000
```

Если ответ есть — reverse proxy будет работать.

---

## Автозапуск

```bash
sudo systemctl enable caddy
sudo systemctl is-enabled caddy
```

---

## Рекомендуемый порядок (два этапа)

| Этап | Действия |
|------|----------|
| **1** | Установить Caddy → проверить `curl http://192.168.1.99:3000` → поднять LAN-прокси на `http://IP_bear-core` |
| **2** | Создать DNS pinguin.bearcloud.one → направить на внешний IP → проброс 80/443 → переключить Caddyfile на домен → проверить https://pinguin.bearcloud.one |

См. также: [Публикация pinguin.bearcloud.one](caddy-pinguin-public.md), [Устранение неполадок Caddy](caddy-troubleshooting.md).
