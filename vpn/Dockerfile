FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends wireguard-tools iproute2 iptables curl socat && rm -rf /var/lib/apt/lists/*
COPY start.sh /start.sh
CMD ["sh","/start.sh"]
