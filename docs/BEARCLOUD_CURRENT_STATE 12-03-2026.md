# BEARCLOUD / LP DEV SERVER — текущее рабочее состояние

**Дата снимка:** 12.03.2026

---

## Статус

На текущий момент успешно подняты и опубликованы наружу два сервиса через Caddy на узле **bear-core**:

- **https://pinguin.bearcloud.one** — файлообменник (Pingvin Share)
- **https://cloud.bearcloud.one** — облако (Nextcloud)

Оба сервиса доступны извне по HTTPS и работают через единый reverse proxy на bear-core.

---

## Общая схема

```text
Internet
   │ 80/443
   ▼
[Роутер / NAT]  port forward TCP 80, 443
   │
   ▼
[bear-core]  192.168.1.199  (Caddy)
   ├── pinguin.bearcloud.one  ──►  192.168.1.99:3000   (Pingvin Share)
   └── cloud.bearcloud.one    ──►  192.168.1.99:30027  (Nextcloud)
   │
   ▼
[TrueNAS]  192.168.1.99  (приложения: pingvin-share, nextcloud, zerotier)
```

---

## Узлы

| Узел | Роль | IP в LAN | ПО / версия |
|------|------|----------|-------------|
| **bear-core** | Reverse proxy, TLS termination, публичная точка входа для web-сервисов | 192.168.1.199 | Caddy |
| **TrueNAS** | Хост приложений | 192.168.1.99 | TrueNAS SCALE Fangtooth 25.04 |

**Приложения на TrueNAS:** pingvin-share, nextcloud, zerotier.

---

## DNS

- **Зона:** bearcloud.one делегирована на **Cloudflare**.
- **Записи A (DNS only):**

| Домен | Внешний IP |
|-------|------------|
| pinguin.bearcloud.one | 88.12.44.105 |
| cloud.bearcloud.one   | 88.12.44.105 |

---

## NAT / Port forwarding

На роутере настроены пробросы на bear-core:

- TCP **80**  → 192.168.1.199:80
- TCP **443** → 192.168.1.199:443

Единая внешняя точка входа для всех web-сервисов.

---

## Caddy

**Назначение:** единый reverse proxy на bear-core для внутренних сервисов.

**Сервис:** `caddy.service` — active (running)

**Поведение:**

- автоматическое получение TLS-сертификатов (Let's Encrypt);
- автоматический редирект HTTP → HTTPS.

**Рабочий Caddyfile** (фрагмент):

```caddyfile
pinguin.bearcloud.one {
    reverse_proxy 192.168.1.99:3000
}

cloud.bearcloud.one {
    reverse_proxy 192.168.1.99:30027
}
```

---

## Pingvin Share

| Параметр | Значение |
|----------|----------|
| Локальный backend | 192.168.1.99:3000 |
| Публичный URL | https://pinguin.bearcloud.one |
| Назначение | Внешняя загрузка и раздача файлов, быстрый файлообмен, reverse share / upload-link |

---

## Nextcloud

### Доступ

| Тип | Адрес |
|-----|--------|
| Локальный (web GUI) | http://192.168.1.99:30027 |
| Публичный | https://cloud.bearcloud.one |

**Важно:** фактический порт приложения TrueNAS — **30027** (изначально ожидался 9001). Фактический published port для Web GUI нужно проверять в TrueNAS Apps.

**Состояние:** вход в web UI, загрузка файлов, reverse proxy через Caddy и HTTPS работают корректно.

### Storage layout (на пуле BEARLOGA_HDD)

| Путь | Назначение |
|------|-------------|
| /mnt/BEARLOGA_HDD/nextcloud/appdata | Служебные данные приложения |
| /mnt/BEARLOGA_HDD/nextcloud/userdata | Пользовательские файлы Nextcloud |
| /mnt/BEARLOGA_HDD/nextcloud/pgdata | Данные PostgreSQL |
| /mnt/BEARLOGA_HDD/nextcloud/pgbackup | Резервные копии БД |

**Итоговая схема в TrueNAS App:**

- **Nextcloud AppData Storage** — Host Path: `/mnt/BEARLOGA_HDD/nextcloud/appdata`
- **Nextcloud User Data Storage** — Host Path: `/mnt/BEARLOGA_HDD/nextcloud/userdata`
- **Nextcloud Postgres Data Storage** — Host Path: `/mnt/BEARLOGA_HDD/nextcloud/pgdata`

**Рекомендуемая настройка:** Automatic Permissions — включено; Enable ACL — выключено (если нет отдельной необходимости).

**Подтверждение записи:** файл, загруженный через Nextcloud, найден по пути  
`/mnt/BEARLOGA_HDD/nextcloud/userdata/admin/files/...` — данные пишутся в пользовательский dataset, storage mapping корректен.

### config.php (внутри контейнера)

- Файл: `/var/www/html/config/config.php`
- Ключевые параметры для работы за reverse proxy: `trusted_domains`, `trusted_proxies`, `overwritehost`, `overwriteprotocol`, `overwrite.cli.url`
- Доверенный домен: **cloud.bearcloud.one**; доверенный прокси: **192.168.1.199**; внешний хост и протокол: cloud.bearcloud.one, https.

---

## Lessons learned

1. **Не публиковать Nextcloud напрямую наружу** — правильная схема: интернет → Caddy → внутренний app port; не делать прямой проброс порта Nextcloud.

2. **Сначала локальный запуск, потом proxy** — поднять app локально → проверить web UI и storage → убедиться, что файлы пишутся в нужный dataset → только потом подключать Caddy и внешний домен.

3. **Порт TrueNAS App может отличаться от ожидаемого** — фактический published port для Web GUI нужно смотреть в TrueNAS Apps (ожидался 9001, фактически 30027).

4. **Host Path предпочтительнее ixVolume** для контролируемого хранения в ZFS — при первой установке Nextcloud на ixVolume файлы не попадали в пользовательский dataset; после перехода на Host Path данные пишутся в явные пути в `/mnt/BEARLOGA_HDD/nextcloud/...`.

---

## Карта сервисов

| Public URL | Backend (LAN) | Назначение |
|------------|----------------|------------|
| https://pinguin.bearcloud.one | 192.168.1.99:3000 | Файлообменник (Pingvin Share) |
| https://cloud.bearcloud.one | 192.168.1.99:30027 | Nextcloud |

Reverse proxy: Caddy на 192.168.1.199.

---

## Что делать дальше

| Приоритет | Задача |
|-----------|--------|
| **1** | Зафиксировать конфигурацию: Caddyfile, копия Nextcloud config.php, карта доменов/портов/backend-адресов |
| **2** | Настроить снапшоты и стратегию резервного копирования: userdata, pgdata, при необходимости appdata |
| **3** | Проверить upload limits и поведение на больших файлах |
| **4** | Привести Caddy к production-виду: access logs, compression, security headers; при необходимости auth / IP restrictions для отдельных сервисов |

---

## Примечание по секретам

В ходе настройки использовались реальные пароли Redis/PostgreSQL и внутренние секреты Nextcloud. После фиксации рабочей конфигурации рекомендуется:

- заменить пароли Redis и БД;
- при необходимости провести ротацию прочих секретов;
- не коммитить реальные значения в репозиторий.
