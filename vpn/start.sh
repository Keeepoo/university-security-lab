#!/bin/sh
set -eu
if [ "$ROLE" = server ]; then
  wg-quick up /config/server.conf
  iptables -A INPUT -i lo -j ACCEPT
  iptables -A INPUT ! -i server -p tcp -m multiport --dports 8000,8080 -j REJECT
else
  wg-quick up /config/client.conf
  socat TCP-LISTEN:8000,fork,reuseaddr TCP:10.77.0.1:8000 &
  socat TCP-LISTEN:8080,fork,reuseaddr TCP:10.77.0.1:8080 &
fi
exec sleep infinity
