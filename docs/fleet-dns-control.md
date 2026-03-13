# Fleet DNS Control — Cloudflare Gateway

Централизованный DNS-контроль для флота судов через Cloudflare Zero Trust.

---

## Зачем

- **Контроль трафика** — блокировка стриминга, торрентов, нежелательного контента.
- **Экономия канала** — 1 пользователь Netflix ≈ 3–7 GB/час; 10 человек вечером = 50–70 GB.
- **Аналитика** — кто, с какого судна, какой домен запрашивал.
- **Единая политика** — управление с одного dashboard для всего флота.

---

## Архитектура

```text
Crew devices
      ↓
OPNsense (ship firewall)
      ↓
Cloudflare Gateway DNS
      ↓
Internet
```

**Блокировка обхода:**

```text
BLOCK:
  8.8.8.8
  1.1.1.1
  9.9.9.9
  любой внешний DNS

ALLOW:
  только Cloudflare Gateway DNS
```

---

## Cloudflare Gateway (Zero Trust DNS)

**Что делает:**

- DNS filtering
- Category filtering (streaming, porn, gambling, torrents)
- Logging
- Policy engine

**DNS-серверы Gateway:**

- `172.64.36.1`
- `172.64.36.2`
- или custom (настраивается в Cloudflare Zero Trust dashboard)

---

## Пример политики

```text
BLOCK:
  - streaming (Netflix, YouTube, Twitch, Spotify, Disney+, Prime Video, TikTok)
  - porn
  - gambling
  - torrents

ALLOW:
  - everything else
```

Лучше блокировать **категории**, а не отдельные домены — CDN-домены часто меняются.

---

## Настройка на судне (OPNsense)

### 1. DHCP выдаёт DNS Gateway

```text
OPNsense DHCP → выдаёт клиентам:
  DNS: 172.64.36.1, 172.64.36.2
```

### 2. Firewall: блокировка внешнего DNS

```text
Firewall rule:
  BLOCK  LAN → ANY  port 53  (except DNS server)
```

Или redirect:

```text
NAT redirect:
  53 → Cloudflare Gateway DNS
```

Тогда любой запрос на `8.8.8.8:53` или `1.1.1.1:53` перенаправляется на твой DNS.

---

## VLAN-политики (продвинутый сценарий)

| VLAN | Назначение | Политика |
|------|------------|----------|
| VLAN10 | Bridge / Officers | Без фильтрации |
| VLAN20 | Crew | Streaming blocked |
| VLAN30 | IoT / Cameras | Только whitelist |

Разные VLAN → разные DNS Gateway locations/policies в Cloudflare.

---

## Аналитика (Cloudflare Dashboard)

Cloudflare Gateway показывает:

- **Top domains** — самые популярные запросы
- **Top users** — кто больше всего трафика генерирует
- **Top blocked** — что блокируется

Пример записи:

```text
crew_iphone → netflix.com → BLOCKED
```

---

## Ограничения

DNS-фильтрация решает ~90% задач, но не всё:

- **DoH / DoT** — зашифрованный DNS может обходить фильтр (блокировать на firewall)
- **IP-based access** — если приложение знает IP напрямую
- **VPN** — пользователь с VPN обходит фильтр

Для полного контроля может понадобиться:

- L7 firewall
- SNI filtering
- DPI (deep packet inspection)

---

## Итоговая схема для флота

```text
Crew device
     ↓
Ship firewall (OPNsense)
     ├── block external DNS (8.8.8.8, 1.1.1.1, 9.9.9.9)
     └── use Cloudflare Gateway DNS
     ↓
Cloudflare Zero Trust
     ↓
Internet
```

**Преимущества:**

- Централизованно
- Легко менять политики
- Работает на всех судах
- Логируется и анализируется

---

## Связанные ресурсы

- [Cloudflare Zero Trust](https://www.cloudflare.com/zero-trust/)
- [Gateway DNS Filtering](https://developers.cloudflare.com/cloudflare-one/policies/gateway/)
- [OPNsense DNS redirect](https://docs.opnsense.org/)
