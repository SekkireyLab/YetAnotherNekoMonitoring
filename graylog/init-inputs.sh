#!/bin/sh
# Create the Graylog inputs once its API is reachable.
set -e

api=http://graylog:9000/api/system
auth="$GRAYLOG_ADMIN_USER:$GRAYLOG_ROOT_PASSWORD_PLAIN"

echo "Waiting for Graylog API to be available..."
until curl -sSf -u "$auth" "$api" >/dev/null; do
    sleep 2
done

create_input() { # title type configuration
    title=$1
    type=$2
    configuration=$3

    if curl -s -u "$auth" "$api/inputs" | grep -q "$title"; then
        echo "Input '$title' already exists"
        return 0
    fi

    echo "Creating input '$title'..."
    curl -sS -u "$auth" -H "Content-Type: application/json" \
        -H "X-Requested-By: moe-ssh" -X POST \
        -d "{\"title\":\"$title\",\"type\":\"$type\",\"global\":true,\"configuration\":$configuration}" \
        "$api/inputs" >/dev/null
}

# Filebeat ships Docker logs here (Beats protocol).
create_input 'Beats' 'org.graylog.plugins.beats.Beats2Input' \
    '{"bind_address":"0.0.0.0","port":5044}'

# GELF UDP stays available for other log shippers (Docker gelf driver, etc.).
create_input 'GELF UDP' 'org.graylog2.inputs.gelf.udp.GELFUDPInput' \
    '{"bind_address":"0.0.0.0","port":12201,"recv_buffer_size":262144,"tcp_keepalive":true}'

echo "Graylog inputs are ready."
