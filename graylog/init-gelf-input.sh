#!/bin/sh
# Create the GELF UDP input in Graylog once its API is reachable.
set -e

echo "Waiting for Graylog API to be available..."
until curl -sSf -u "$GRAYLOG_ADMIN_USER:$GRAYLOG_ROOT_PASSWORD_PLAIN" \
    http://graylog:9000/api/system | grep -q server_id; do
    sleep 2
done

echo "Creating GELF UDP input..."
curl -s -u "$GRAYLOG_ADMIN_USER:$GRAYLOG_ROOT_PASSWORD_PLAIN" \
    -H "Content-Type: application/json" -X POST \
    -d '{"title":"GELF UDP","type":"org.graylog2.inputs.gelf.udp.GELFUDPInput","global":true,"configuration":{"bind_address":"0.0.0.0","port":12201,"recv_buffer_size":262144,"tcp_keepalive":true}}' \
    http://graylog:9000/api/system/inputs
echo "Graylog input created."
