# Architecture

System architecture overview for Bear Dev Server.

---

## High-Level Diagram

```text
                    Internet
                       │
                       ▼
              ┌─────────────────┐
              │   Cloudflare    │
              │   (DNS only)    │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │     Router      │
              │  port forward   │
              │    80 / 443     │
              └────────┬────────┘
                       │
                       ▼
              ┌─────────────────┐
              │     Caddy       │
              │  reverse proxy  │
              │  192.168.1.199  │
              └────────┬────────┘
                       │
         ┌─────────────┼─────────────┐
         │             │             │
         ▼             ▼             ▼
   ┌──────────┐  ┌──────────┐  ┌──────────┐
   │ Pinguin  │  │Nextcloud │  │  Scribe  │
   │  :3000   │  │  :30027  │  │  :7860   │
   └──────────┘  └──────────┘  └──────────┘
        │             │             │
        └──────┬──────┘             │
               │                    │
        ┌──────▼──────┐      ┌──────▼──────┐
        │   TrueNAS   │      │  bear-core  │
        │192.168.1.99 │      │  (local)    │
        └─────────────┘      └─────────────┘
```

---

## Components

### Entry Layer

| Component | Role |
|-----------|------|
| **Cloudflare** | DNS resolution (DNS only mode) |
| **Router** | NAT, port forwarding 80/443 |
| **Caddy** | Reverse proxy, TLS termination, routing |

### Application Layer

| Service | Host | Port | Technology |
|---------|------|------|------------|
| **Pinguin** | TrueNAS | 3000 | Pingvin Share (Docker) |
| **Nextcloud** | TrueNAS | 30027 | Nextcloud (TrueNAS App) |
| **Scribe** | bear-core | 7860 | Whisper + Gradio (systemd) |

### Storage Layer

| Component | Location | Purpose |
|-----------|----------|---------|
| **BEARLOGA_HDD** | TrueNAS | Nextcloud user data, media |
| **NVMe RAID1** | bear-core | OS, Docker, services |

---

## Data Flow

```text
User request: https://cloud.bearcloud.one
       │
       ▼
DNS: cloud.bearcloud.one → 88.12.44.105
       │
       ▼
Router: 443 → 192.168.1.199:443
       │
       ▼
Caddy: cloud.bearcloud.one → 192.168.1.99:30027
       │
       ▼
Nextcloud: serves response
```

---

## Service Matrix

| Domain | Backend | Host | Managed By |
|--------|---------|------|------------|
| pinguin.bearcloud.one | 192.168.1.99:3000 | TrueNAS | Docker |
| cloud.bearcloud.one | 192.168.1.99:30027 | TrueNAS | TrueNAS Apps |
| scribe.bearcloud.one | 127.0.0.1:7860 | bear-core | systemd |

---

## Security Boundaries

```text
┌─────────────────────────────────────────────┐
│                  INTERNET                   │
└─────────────────────┬───────────────────────┘
                      │ only 80/443
                      ▼
┌─────────────────────────────────────────────┐
│              ROUTER / FIREWALL              │
└─────────────────────┬───────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────┐
│                    LAN                      │
│  ┌─────────────┐       ┌─────────────┐     │
│  │  bear-core  │       │   TrueNAS   │     │
│  │   (Caddy)   │◄─────►│  (storage)  │     │
│  └─────────────┘       └─────────────┘     │
└─────────────────────────────────────────────┘
```

- Only Caddy is exposed to the internet
- Internal services not directly accessible
- TLS terminates at Caddy

---

## Future Services (Roadmap)

| Domain | Purpose |
|--------|---------|
| vision.bearcloud.one | Image analysis |
| search.bearcloud.one | Knowledge search |
| doc.bearcloud.one | Document OCR |

See [bearcloud-services-roadmap.md](bearcloud-services-roadmap.md) for details.
