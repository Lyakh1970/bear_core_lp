# Публикация pinguin.bearcloud.one через Caddy

Пошаговая настройка внешнего доступа к Pinguin через домен и HTTPS на Bear Dev Server.

---

## Схема

```
Интернет → pinguin.bearcloud.one (DNS → внешний IP)
         → роутер (port forward 80/443 → 192.168.1.199)
         → bear-core (Caddy)
         → 192.168.1.99:3000 (Pinguin)
```

---

## 1. Поддомен вместо корня домена

Рекомендуется не вешать Pinguin на корень `bearcloud.one`, а использовать поддомен:

- `pinguin.bearcloud.one` — файлообменник (Pinguin)
- Позже: `forum.bearcloud.one`, `cloud.bearcloud.one`, `ai.bearcloud.one` и т.д.

---

## 2. Узнать IP bear-core в LAN

На bear-core:

```bash
ip -br a
```

Использовать IP в сети, куда будет идти проброс (в примерах: **192.168.1.199**).

---

## 3. DNS-запись

Домен bearcloud.one делегирован на **Cloudflare** (ns: kareem.ns.cloudflare.com, zoe.ns.cloudflare.com).  
Запись A создаётся в **Cloudflare**, не у регистратора.

**Cloudflare → bearcloud.one → DNS → Records → Add record:**

| Поле | Значение |
|------|----------|
| Type | A |
| Name | pinguin |
| IPv4 address | Ваш внешний (белый) IP |
| Proxy status | DNS only (серое облако) |

В итоге: `pinguin.bearcloud.one` → внешний IP.

Проверка (с любой машины):

```bash
nslookup pinguin.bearcloud.one
dig +short pinguin.bearcloud.one
```

Должен возвращаться внешний IP.

---

## 4. Проброс портов на роутере

На роутере в сети, где стоит bear-core:

| Внешний | Внутренний | Протокол |
|---------|------------|----------|
| 80  | 192.168.1.199:80  | TCP |
| 443 | 192.168.1.199:443 | TCP |

Без этого Caddy не сможет получить сертификат Let's Encrypt.

---

## 5. Caddyfile для домена

На bear-core:

```bash
sudo nano /etc/caddy/Caddyfile
```

Содержимое (только этот блок, без старого `:80` или `http://IP`):

```caddyfile
pinguin.bearcloud.one {
    reverse_proxy 192.168.1.99:3000
}
```

Сохранить, затем:

```bash
sudo caddy fmt --overwrite /etc/caddy/Caddyfile
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl restart caddy
systemctl status caddy
journalctl -u caddy -n 50 --no-pager
```

В логах ожидается: получение сертификата для `pinguin.bearcloud.one`, сообщения вроде `certificate obtained successfully`.

---

## 6. Проверка

С bear-core:

```bash
curl -I http://pinguin.bearcloud.one   # ожидается 308 redirect на https
curl -I https://pinguin.bearcloud.one  # ожидается HTTP/2 200
```

В браузере: **https://pinguin.bearcloud.one** — должен открываться интерфейс Pinguin по HTTPS.

---

## Возможные проблемы

| Ситуация | Что проверить |
|----------|----------------|
| Сертификат не выдаётся | DNS указывает на внешний IP? Порты 80/443 проброшены на 192.168.1.199? |
| Изнутри LAN не открывается | Hairpin NAT на роутере; можно проверить с мобильного интернета. |
| Нет белого IP / CG-NAT | Прямой проброс не сработает; варианты: VPS, туннель (Tailscale/ZeroTier), DDNS при динамическом IP. |

---

## Закрепление IP (рекомендация)

- **bear-core:** DHCP reservation или статический IP (например 192.168.1.199).  
- **Узел с Pinguin:** то же для 192.168.1.99.

Чтобы при смене адреса не ломалась схема прокси.
