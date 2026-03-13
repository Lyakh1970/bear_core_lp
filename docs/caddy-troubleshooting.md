# Caddy — устранение неполадок (Bear Dev Server)

Типичные проблемы при запуске Caddy на bear-core-lp и их решение.

---

## Ошибка: «listen tcp 127.0.0.1:2019: bind: address already in use»

Caddy по умолчанию слушает admin API на `127.0.0.1:2019`. Если порт занят, systemd-сервис не стартует.

### Шаг 1. Кто занял порт 2019

```bash
sudo ss -ltnp | grep 2019
ps aux | grep caddy
```

Если виден процесс `caddy run --config /etc/caddy/Caddyfile --adapter caddyfile`, но **без** `--environ` — это не systemd-сервис, а другой запуск (часто контейнер).

### Шаг 2. Caddy в Docker

Если в `pstree` видно что-то вроде:

```
systemd,1
└─containerd-shim,...
  └─caddy,<PID> run --config /etc/caddy/Caddyfile --adapter caddyfile
```

значит Caddy запущен **внутри Docker-контейнера**. Он и держит порт 2019. Два Caddy (хостовый и в контейнере) одновременно работать не должны.

**Решение:** использовать один Caddy. Рекомендуется оставить Caddy на хосте (systemd), контейнерный — остановить.

```bash
sudo docker ps --format "table {{.ID}}\t{{.Image}}\t{{.Names}}\t{{.Ports}}"
sudo docker stop caddy
sudo docker inspect -f '{{.Name}} restart={{.HostConfig.RestartPolicy.Name}}' caddy
sudo docker update --restart=no caddy
# при необходимости удалить контейнер:
# sudo docker rm caddy
```

После этого проверить:

```bash
ps aux | grep caddy
sudo ss -ltnp | grep 2019
```

Порт 2019 должен быть свободен. Затем привести в порядок `/etc/caddy/Caddyfile` и запустить хостовый Caddy:

```bash
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl start caddy
systemctl status caddy
```

### Шаг 3. Ручной процесс (не Docker)

Если Caddy запущен вручную (не из контейнера), а не через systemd:

```bash
sudo pkill caddy
sleep 2
sudo ss -ltnp | grep 2019
ps aux | grep caddy
```

Если порт свободен:

```bash
sudo systemctl start caddy
systemctl status caddy
```

Выяснить, откуда запускался ручной процесс: `history | grep caddy`, проверка cron, пользовательских systemd units.

---

## Caddyfile не применяется

- Убедиться, что редактируется именно `/etc/caddy/Caddyfile`.
- После правок: сохранить файл (в nano: Ctrl+O, Enter, Ctrl+X).
- Проверить содержимое: `sudo cat /etc/caddy/Caddyfile`.
- В Caddyfile не должно оставаться дефолтного блока `:80 { ... }` вместе с новым — только нужный блок (домен или `http://IP`).
- После изменений: `sudo caddy validate --config /etc/caddy/Caddyfile`, затем `sudo systemctl reload caddy` или `sudo systemctl restart caddy`.

---

## Предупреждения при validate

| Предупреждение | Пояснение |
|----------------|-----------|
| `Caddyfile input is not formatted` | Не ошибка. Привести к стилю: `sudo caddy fmt --overwrite /etc/caddy/Caddyfile`. |
| `no automatic HTTPS will be applied` | Нормально для конфига `http://192.168.1.199 { ... }` — локальный тест без TLS. Для домена (например `pinguin.bearcloud.one`) automatic HTTPS включится. |

Конфиг при этом может быть валидным (Valid configuration).

---

## Итоговая последовательность при конфликте порта 2019

1. Найти процесс на 2019: `sudo ss -ltnp | grep 2019`, `ps aux | grep caddy`.
2. Если это контейнер — `sudo docker stop caddy`, `sudo docker update --restart=no caddy`.
3. Если ручной процесс — `sudo pkill caddy`, убедиться, что порт свободен.
4. Привести в порядок `/etc/caddy/Caddyfile` (один блок сайта).
5. `sudo caddy validate --config /etc/caddy/Caddyfile`.
6. `sudo systemctl start caddy`, `systemctl status caddy`.

См. также: [Установка Caddy](caddy-installation.md), [Публикация pinguin.bearcloud.one](caddy-pinguin-public.md).
