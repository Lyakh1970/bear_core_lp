# Bear Dev Server (Bear_Core_LP)

**Location:** Las Palmas  
**Purpose:** Self-hosted infrastructure node for personal cloud and AI services.

---

## Public Services

| Service | URL | Description |
|---------|-----|-------------|
| **Nextcloud** | cloud.bearcloud.one | Personal cloud storage |
| **Pinguin** | pinguin.bearcloud.one | File sharing (Pingvin Share) |
| **Scribe** | scribe.bearcloud.one | Whisper transcription service |

---

## Stack

- **OS:** Ubuntu 24.04 LTS
- **Reverse Proxy:** Caddy (automatic HTTPS)
- **DNS:** Cloudflare (DNS + proxy)
- **Storage:** TrueNAS SCALE (Nextcloud backend)
- **AI Services:** Python microservices (Whisper, OpenAI API)
- **Process Management:** systemd services

---

## Documentation

| Document | Description |
|----------|-------------|
| [docs/architecture.md](docs/architecture.md) | System architecture diagram |
| [docs/caddy.md](docs/caddy.md) | Caddy reverse proxy configuration |
| [docs/cloudflare.md](docs/cloudflare.md) | Cloudflare DNS setup |
| [docs/network.md](docs/network.md) | Network configuration |
| [docs/whisper-transcriber.md](docs/whisper-transcriber.md) | Transcription service |
| [docs/nvme-raid1-migration.md](docs/nvme-raid1-migration.md) | NVMe RAID1 setup |
| [docs/bearcloud-services-roadmap.md](docs/bearcloud-services-roadmap.md) | Future services roadmap |

---

## Applications

| App | Path | Description |
|-----|------|-------------|
| [Whisper Transcriber](apps/transcriber/) | `/opt/whisper-transcriber` | Audio/video transcription + translation |

---

## Quick Links

- **Server hostname:** `bear-core-lp`
- **LAN IP:** `192.168.1.199`
- **Public IP:** `88.12.44.105`
- **Domain:** `bearcloud.one`
