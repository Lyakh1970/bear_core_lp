# Документация: Caddy и Bear Dev Server

Материал систематизирован из руководства по установке Caddy и публикации pinguin.bearcloud.one.

---

## Оглавление

| Документ | Содержание |
|----------|-------------|
| [caddy-installation.md](caddy-installation.md) | Установка Caddy (APT), LAN и доменный Caddyfile, проверка, автозапуск |
| [caddy-pinguin-public.md](caddy-pinguin-public.md) | Публикация pinguin.bearcloud.one: DNS, проброс портов, Caddyfile, проверка HTTPS |
| [caddy-troubleshooting.md](caddy-troubleshooting.md) | Устранение неполадок: порт 2019, Docker vs systemd, предупреждения validate |
| [bear-dev-server-network-dns.md](bear-dev-server-network-dns.md) | Сеть и DNS: IP узлов, Cloudflare для bearcloud.one, port forwarding |
| [pingvin-share-client-access.md](pingvin-share-client-access.md) | Доступ для клиентов: reverse share и создание пользователей |
| [caddy-further-use.md](caddy-further-use.md) | Дальнейшее использование Caddy: поддомены, защита, логи, Dev Server |

---

## Связанные документы в проекте

- [BEAR DEV SERVER.md](BEAR%20DEV%20SERVER.md) — решение по распределению данных (SSD/HDD)
- [nvme-raid1-migration.md](nvme-raid1-migration.md) — миграция системы на NVMe RAID1
- [Bear_dev_server_initial state.txt](Bear_dev_server_initial%20state.txt) — снимок начального состояния сервера
- [Caddyfile](../Caddyfile) — текущий конфиг Caddy (pinguin.bearcloud.one с логами и заголовками)
