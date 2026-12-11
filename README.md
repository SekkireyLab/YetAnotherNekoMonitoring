<div align="center">
  <img src="https://media1.tenor.com/m/m65_yUALT48AAAAC/anime-nekopara.gif" width="560" height="350" alt="Cute Cat">
</div>

<h1 align="center">YetAnotherNekoMonitoring ( ^..^)ﾉ</h1>

<div align="center">
  <img src="https://img.shields.io/badge/Docker-Compose-blue?style=for-the-badge&logo=docker" alt="Docker">
  <img src="https://img.shields.io/badge/Prometheus-3.16-orange?style=for-the-badge&logo=prometheus" alt="Prometheus">
  <img src="https://img.shields.io/badge/Grafana-13.3-orange?style=for-the-badge&logo=grafana" alt="Grafana">
  <img src="https://img.shields.io/badge/Loki-3.7-yellow?style=for-the-badge&logo=grafana" alt="Loki">
  <img src="https://img.shields.io/badge/Alloy-1.22-purple?style=for-the-badge&logo=grafana" alt="Alloy">
  <img src="https://img.shields.io/badge/Neko-Approved-ff69b4?style=for-the-badge" alt="neko">
</div>

<p align="center">
  A complete self-hosted monitoring and logging stack for a Linux machine:
  metrics, logs, dashboards and alerts in one <code>docker compose up</code>.
  ( ˶^▾^˶ )
</p>

<p align="center">
  <a href="#-whats-inside">What's inside</a> ·
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-telegram-alerts">Telegram alerts</a> ·
  <a href="#-logging">Logging</a> ·
  <a href="#-main-files">Files</a> ·
  <a href="#-troubleshooting">Troubleshooting</a>
</p>

---

## 🚀 What's inside

| Service | What it does | UI |
| --- | --- | --- |
| **Grafana** | Dashboards for metrics and logs (datasources provisioned) | http://localhost:3000 |
| **Prometheus** | Metrics database and alert evaluation | http://localhost:9090 |
| **Alertmanager** | Routes alerts to the Telegram bridge | http://localhost:9093 |
| **Loki** | Log storage | http://localhost:3100 |
| **Grafana Alloy** | Ships Docker container logs to Loki | http://localhost:12345 |
| **node_exporter** | Host CPU, memory, disk, network metrics | http://localhost:9100 |
| **cAdvisor** | Per-container resource metrics | http://localhost:8081 |
| **blackbox** | HTTP/TCP/ICMP probes of endpoints | http://localhost:9115 |
| **smartctl** | Disk health and temperature via SMART | http://localhost:9633 |
| **telegram-bridge** | Alertmanager webhooks → Telegram (proxy-aware) | http://localhost:8082/health |

> The old Graylog/OpenSearch/MongoDB/Filebeat pipeline was replaced by
> **Loki + Alloy**: fewer containers, less RAM, and logs are searchable
> right in Grafana. ( ˶^▾^˶ )

### Architecture

```text
                   ┌────────────┐      ┌──────────────┐
  host metrics ───▶│ Prometheus │─────▶│ Alertmanager │──▶ telegram-bridge ──▶ Telegram
  containers  ────▶│            │      └──────────────┘
  probes      ────▶└─────┬──────┘
                        │
  docker logs ──▶ Alloy ─┼──▶ Loki
                        │
                        ▼
                   ┌──────────┐
                   │ Grafana  │◀── dashboards
                   └──────────┘
```

## 📋 Quick start

### Prerequisites

- Docker Engine with the Compose plugin (`docker compose version`)
- `sudo`, unless your user is in the `docker` group
- ~2 GB RAM free for the stack

### Installation and launch

1. **Clone the repository:**
   ```bash
   git clone https://github.com/SekkireyLab/YetAnotherNekoMonitoring.git
   cd YetAnotherNekoMonitoring
   ```

2. **Create your env file:**
   ```bash
   cp .env.example .env
   # Edit .env: at least set a Grafana password.
   # For Telegram alerts add the bot token, chat id and (optionally) a proxy.
   ```

3. **Start the stack:**
   ```bash
   sudo docker compose up -d
   ```

4. **Open Grafana** at http://localhost:3000 and log in with the credentials from `.env`.

5. **Check status:**
   ```bash
   sudo docker compose ps
   ```

6. **Stop everything:**
   ```bash
   sudo docker compose down        # keeps data
   sudo docker compose down -v     # wipes volumes too ( ‾▿‾)⊃━☆
   ```

## 📨 Telegram alerts

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy its token.
2. Get your chat id from [@userinfobot](https://t.me/userinfobot).
3. Put them into `.env`:
   ```ini
   TELEGRAM_BOT_TOKEN=123456:ABC...
   TELEGRAM_CHAT_ID=123456789
   TELEGRAM_PROXY=            # optional: http://proxy:3128 or socks5h://proxy:1080
   ```
   > ⚠️ The Bot API is plain HTTPS, so an **MTProto** proxy does not work for
   > it. Use an HTTP or SOCKS5 proxy, or route MTProto on the Telegram client
   > side instead.

4. Restart and watch:
   ```bash
   sudo docker compose up -d
   sudo docker compose logs -f telegram-bridge
   ```

Every alert is posted as 🔥 firing / ✅ resolved and is also written to the
bridge log, so you can see it even without Telegram configured.

## 🚨 Alerting

Rules live in `prometheus/alert-rules.yml`:

- `InstanceDown` — a scrape target is down;
- `HighCpuLoad` / `HighMemoryUsage` — above 85% / 90% for 10 minutes;
- `DiskSpaceLow` — less than 15% free on a filesystem;
- `ContainerDown` — a container disappeared for more than 5 minutes;
- `HighCpuTemperature` — a sensor above 90°C;
- `EndpointDown` — a blackbox probe fails;
- `DiskHealthFailing` / `DiskTemperatureHigh` — SMART health and disk heat.

Change the receiver in `alertmanager/config.yml` if you want something
else than the bundled Telegram bridge.

## 📝 Logging

Alloy tails Docker container logs through the Docker socket and pushes them
to Loki. In Grafana open **Explore** → datasource **Loki** and query:

```logql
{container="prometheus"}
{job="docker"} |= "error"
```

## 🔍 Probes

Endpoints checked by blackbox are listed in `prometheus/prometheus.yml`
(the `blackbox_http` job). Add any URL there, including external sites.

## 📁 Main files

- `docker-compose.yml` — all services, ports and volumes
- `.env.example` — template for `.env`
- `prometheus/prometheus.yml` — scrape targets
- `prometheus/alert-rules.yml` — alerting rules
- `prometheus/blackbox.yml` — probe modules
- `alertmanager/config.yml` — routing and receivers
- `loki/loki.yml` — Loki single-binary config with filesystem storage
- `alloy/config.alloy` — Docker log collection
- `telegram-bridge/app.py` — Alertmanager webhook → Telegram
- `grafana/provisioning/` — datasources and dashboard provider
- `grafana/dashboards/` — provisioned dashboards (host, Docker containers, S.M.A.R.T. disks, HTTP probes, Loki logs)
- `.github/workflows/validate.yml` — CI validation

## ⚙️ Customization

- **Ports**: edit the `ports:` sections in `docker-compose.yml`.
- **Retention**: Prometheus `--storage.tsdb.retention.time`, Loki
  `limits_config.retention_period`.
- **Data**: everything persists in named volumes; wipe with
  `sudo docker compose down -v`.

## 🔧 Troubleshooting

- **Grafana has no data** → check `sudo docker compose ps` and
  `sudo docker compose logs prometheus loki`.
- **No Telegram messages** → check `sudo docker compose logs telegram-bridge`;
  an empty token/chat id is reported as `Telegram is not configured`.
  Test the proxy on the host first: `curl -x <proxy> https://api.telegram.org`.
- **Port already in use** → change the host port in `docker-compose.yml`.
- **Disk metrics missing** → `smartctl-exporter` needs root and access to
  `/dev`.

---

<p align="center">
  made with ♥ and too much caffeine · ( ^..^)ﾉ
</p>
