# YetAnotherNekoMonitoring

Self-hosted monitoring and logging stack for a single Linux machine, built
around Grafana, Prometheus, Alertmanager, Loki and Grafana Alloy.

## Stack

| Service            | What it does                                                        | UI                            |
| ------------------ | ------------------------------------------------------------------- | ----------------------------- |
| **Grafana**        | Dashboards for metrics and logs (datasources provisioned)            | http://localhost:3000         |
| **Prometheus**     | Metrics database and alert evaluation                               | http://localhost:9090         |
| **Alertmanager**   | Routes alerts to the Telegram bridge                                | http://localhost:9093         |
| **Loki**           | Log storage                                                         | http://localhost:3100         |
| **Grafana Alloy**  | Ships Docker container logs to Loki                                  | http://localhost:12345        |
| **node_exporter**  | Host CPU, memory, disk, network metrics                              | http://localhost:9100         |
| **cAdvisor**       | Per-container resource metrics                                      | http://localhost:8081         |
| **blackbox**       | HTTP/TCP/ICMP probes of endpoints                                   | http://localhost:9115         |
| **smartctl**       | Disk health and temperature via SMART                               | http://localhost:9633         |
| **telegram-bridge**| Receives Alertmanager webhooks, sends them to Telegram (proxy-aware) | http://localhost:8082/health  |

The old Graylog/OpenSearch/MongoDB/Filebeat pipeline was replaced by
Loki + Alloy: fewer containers, less RAM, and logs are searchable right in
Grafana.

## Requirements

- Docker Engine with the Compose plugin
- `sudo` (for the Docker socket if you are not in the `docker` group)
- `smartctl-exporter` needs `privileged: true` to read `/dev` disks

## Quick start

```sh
git clone https://github.com/SekkireyLab/YetAnotherNekoMonitoring.git
cd YetAnotherNekoMonitoring
cp .env.example .env
# edit .env: Grafana password and, if you want Telegram alerts, bot token,
# chat id and an optional proxy
sudo docker compose up -d
```

Then open Grafana at http://localhost:3000.

## Telegram alerts

1. Create a bot with [@BotFather](https://t.me/BotFather) and get its token.
2. Get your chat id from [@userinfobot](https://t.me/userinfobot).
3. Put `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` and (optionally)
   `TELEGRAM_PROXY` into `.env`. The proxy must be an HTTP or SOCKS5 proxy,
   e.g. `http://proxy:3128` or `socks5h://proxy:1080`; an MTProto proxy does
   not work for the Bot API.
4. `sudo docker compose up -d` and test with the command below.

Alertmanager sends webhooks to `telegram-bridge`, which posts each alert to
Telegram (🔥 firing, ✅ resolved) and logs it either way:

```sh
sudo docker compose logs -f telegram-bridge
```

## Alerting

Rules live in `prometheus/alert-rules.yml`:

- `InstanceDown` — a scrape target is down;
- `HighCpuLoad` / `HighMemoryUsage` — above 85% / 90% for 10 minutes;
- `DiskSpaceLow` — less than 15% free on a filesystem;
- `ContainerDown` — a container disappeared for more than 5 minutes;
- `HighCpuTemperature` — a sensor above 90°C;
- `EndpointDown` — a blackbox probe fails;
- `DiskHealthFailing` / `DiskTemperatureHigh` — SMART health and disk heat.

Edit `alertmanager/config.yml` to change the receiver.

## Logging

Alloy tails Docker container logs through the Docker socket and pushes them
to Loki. In Grafana, open **Explore** → datasource **Loki** and query, e.g.:

```logql
{container="prometheus"}
{job="docker"} |= "error"
```

## Probes

Endpoints checked by blackbox are listed in `prometheus/prometheus.yml`
(`blackbox_http` job). Add any URL, including external sites, there.

## Main files

- `docker-compose.yml`: all services, ports and volumes
- `.env.example`: template for `.env`
- `prometheus/prometheus.yml`: scrape targets
- `prometheus/alert-rules.yml`: alerting rules
- `prometheus/blackbox.yml`: probe modules
- `alertmanager/config.yml`: routing and receivers
- `loki/loki.yml`: Loki single-binary config with filesystem storage
- `alloy/config.alloy`: Docker log collection
- `telegram-bridge/app.py`: Alertmanager webhook → Telegram
- `grafana/provisioning/`: datasources and dashboard provider
- `grafana/dashboards/`: provisioned dashboards
- `.github/workflows/validate.yml`: CI validation

## Customization

- **Ports**: edit the `ports:` sections in `docker-compose.yml`.
- **Retention**: Prometheus `--storage.tsdb.retention.time`, Loki
  `limits_config.retention_period`.
- **Data**: everything persists in named volumes; wipe with
  `sudo docker compose down -v`.

## Troubleshooting

- **Grafana has no data**: check `sudo docker compose ps` and
  `sudo docker compose logs prometheus loki`.
- **No Telegram messages**: check `sudo docker compose logs telegram-bridge`;
  an empty token/chat id is reported as `Telegram is not configured`.
  Test the proxy on the host first: `curl -x <proxy> https://api.telegram.org`.
- **Port already in use**: change the host port in `docker-compose.yml`.
- **Disk metrics missing**: `smartctl-exporter` needs root and access to
  `/dev`.
