# Bear Dev Server — сеть и DNS

Справочник по IP, DNS и пробросу портов для bear-core-lp и публикации сервисов через bearcloud.one.

---

## Роли и адреса (по состоянию на настройку)

| Узел | Назначение | Пример IP | Примечание |
|------|------------|-----------|------------|
| **bear-core (bear-core-lp)** | Caddy, reverse proxy, точка входа | 192.168.1.199 | Использовать интерфейс в нужной подсети (не Wi‑Fi другой сети) |
| **Pinguin** | Файлообменник | 192.168.1.99:3000 | Бэкенд за Caddy |

Узнать текущие адреса bear-core:

```bash
ip -br a
```

Для прокси и проброса портов использовать IP в той же подсети, что и Pinguin (например 192.168.1.x).

---

## Домен bearcloud.one

- **Регистратор:** Dynadot (или другой) — держит домен.
- **DNS (авторитетные NS):** Cloudflare  
  - kareem.ns.cloudflare.com  
  - zoe.ns.cloudflare.com  

Все записи (A, AAAA, CNAME, MX, TXT) для bearcloud.one создаются в **панели Cloudflare**, не у регистратора.

В Dynadot в разделе «DNS Settings» задаются **Name Servers** (уже указаны Cloudflare). Записи типа A добавляются в **Cloudflare → DNS → Records**.

---

## Добавление поддомена (пример: pinguin)

В **Cloudflare → bearcloud.one → DNS → Add record:**

| Поле | Значение |
|------|----------|
| Type | A |
| Name | pinguin (или другой поддомен) |
| IPv4 address | Внешний (белый) IP сети, где стоит bear-core |
| Proxy status | DNS only (серое облако) для прямого доступа к серверу |

Проверка:

```bash
dig +short pinguin.bearcloud.one
nslookup pinguin.bearcloud.one
```

---

## Проброс портов на роутере

Для доступа к Caddy на bear-core из интернета на роутере настраивается port forwarding:

| Название (пример) | Внешний порт | Внутренний адрес:порт | Протокол |
|-------------------|--------------|------------------------|----------|
| BEARCLOUD | 80 | 192.168.1.199:80 | TCP |
| BEARCLOUD_S | 443 | 192.168.1.199:443 | TCP |

Итоговая цепочка: `pinguin.bearcloud.one` → внешний IP → роутер (80/443) → 192.168.1.199 (bear-core, Caddy) → внутренние сервисы.

---

## Ограничения

- **Нет белого IP / CG-NAT:** прямой проброс портов не сработает; нужен VPS, туннель (Tailscale, ZeroTier) или иная схема выноса.
- **Динамический внешний IP:** обновлять A-запись вручную или настроить DDNS и при необходимости скрипт обновления в Cloudflare.

См. также: [Публикация pinguin.bearcloud.one](caddy-pinguin-public.md).
