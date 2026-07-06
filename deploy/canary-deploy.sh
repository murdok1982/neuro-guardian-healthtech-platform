#!/bin/bash
set -euo pipefail

HOST="${1:?Error: Host requerido}"
NEW_IMAGE="${2:?Error: Docker image tag requerido}"
CANARY_WEIGHT="${3:-10}"

PROJECT_DIR="/opt/neuroguardian"
NGINX_CONF="/etc/nginx/sites-enabled/neuroguardian"
COMPOSE_FILE="$PROJECT_DIR/docker-compose.yml"
ENV_FILE="$PROJECT_DIR/.env"

STABLE_PORT=8001
CANARY_PORT=8002

MONITOR_INTERVAL=30
CANARY_STEP_TIME=300
ERROR_THRESHOLD=1.0

validate_percentage() {
  if ! [[ "$CANARY_WEIGHT" =~ ^[0-9]+$ ]] || [ "$CANARY_WEIGHT" -lt 1 ] || [ "$CANARY_WEIGHT" -gt 100 ]; then
    echo "Error: peso debe ser entre 1-100"
    exit 1
  fi
}

healthcheck_service() {
  local port="$1"
  local label="$2"
  echo "[healthcheck] Verificando $label en puerto $port..."
  for i in $(seq 1 10); do
    if curl -sf -o /dev/null "http://localhost:$port/health" --connect-to "::localhost:$port"; then
      echo "[healthcheck] $label responde correctamente"
      return 0
    fi
    echo "[healthcheck] Intento $i/10 - esperando..."
    sleep 5
  done
  echo "[healthcheck] ERROR: $label no responde"
  return 1
}

deploy_canary() {
  echo "[canary] Desplegando canary $NEW_IMAGE con peso $CANARY_WEIGHT%..."
  ssh "$HOST" "
    docker pull $NEW_IMAGE
    docker compose -f $COMPOSE_FILE --env-file $ENV_FILE run -d \
      --name neuroguardian-canary \
      --network neuroguardian_default \
      -p 127.0.0.1:$CANARY_PORT:8000 \
      -e ALLOWED_ORIGINS=\${ALLOWED_ORIGINS} \
      -e DATABASE_URL=\${DATABASE_URL} \
      -e REDIS_URL=\${REDIS_URL} \
      -e SECRET_KEY=\${SECRET_KEY} \
      -e ENVIRONMENT=production \
      $NEW_IMAGE
  "
}

update_nginx_weight() {
  local stable_weight=$((100 - CANARY_WEIGHT))
  local canary_weight=$CANARY_WEIGHT
  echo "[nginx] Actualizando pesos: stable=${stable_weight}%, canary=${canary_weight}%..."

  ssh "$HOST" "cat > $NGINX_CONF" <<NGINX
upstream neuroguardian {
    server 127.0.0.1:$STABLE_PORT weight=$stable_weight;
    server 127.0.0.1:$CANARY_PORT weight=$canary_weight;
}

server {
    listen 80;
    server_name neuroguardian.com api.neuroguardian.com;
    return 301 https://\$host\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name neuroguardian.com api.neuroguardian.com;

    ssl_certificate /etc/nginx/certs/fullchain.pem;
    ssl_certificate_key /etc/nginx/certs/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options nosniff always;
    add_header X-Frame-Options DENY always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self' ws: wss:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'" always;
    add_header Referrer-Policy strict-origin-when-cross-origin always;
    add_header Permissions-Policy "geolocation=(self), microphone=()" always;

    location / {
        proxy_pass http://neuroguardian;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header X-Canary canary_weight=$canary_weight;
        proxy_read_timeout 60s;
        proxy_connect_timeout 10s;
    }

    location /ws/ {
        proxy_pass http://neuroguardian;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_read_timeout 60s;
        proxy_connect_timeout 10s;
    }
}
NGINX
  ssh "$HOST" "nginx -s reload"
}

monitor_error_rate() {
  local duration="$1"
  local label="$2"
  echo "[monitor] Monitoreando error rate por $duration segundos ($label)..."

  local end_time=$((SECONDS + duration))
  local errors=0
  local total=0

  while [ $SECONDS -lt $end_time ]; do
    sleep "$MONITOR_INTERVAL"
    local error_rate
    error_rate=$(ssh "$HOST" "
      curl -sf http://localhost:9090/api/v1/query \
        --data-urlencode 'query=rate(http_requests_total{status=~\"5..\"}[1m]) / rate(http_requests_total[1m]) * 100' 2>/dev/null \
      | python3 -c \"import sys,json; d=json.load(sys.stdin); print(d['data']['result'][0]['value'][1] if d['data']['result'] else '0')\" 2>/dev/null || echo '0'
    ")
    echo "[monitor] Error rate actual: ${error_rate}% (umbral: ${ERROR_THRESHOLD}%)"

    if (( $(echo "$error_rate > $ERROR_THRESHOLD" | bc -l 2>/dev/null || echo "0") )); then
      echo "[alerta] Error rate supero umbral: ${error_rate}% > ${ERROR_THRESHOLD}%"
      return 1
    fi
  done
  echo "[monitor] Periodo $label completado sin errores"
  return 0
}

rollback_canary() {
  echo "[rollback] Revirtiendo canary..."
  ssh "$HOST" "
    docker compose -f $COMPOSE_FILE rm -sf neuroguardian-canary 2>/dev/null || true
  "
  ssh "$HOST" "cat > $NGINX_CONF" <<NGINX
upstream neuroguardian {
    server 127.0.0.1:$STABLE_PORT;
}
NGINX
  ssh "$HOST" "nginx -s reload"
  echo "[rollback] Canary revertido. Solo stable recibiendo trafico."
}

promote_canary() {
  echo "[promote] Promoviendo canary a stable..."
  ssh "$HOST" "
    docker compose -f $COMPOSE_FILE rm -sf neuroguardian-stable 2>/dev/null || true
  "
  update_nginx_weight 0
  ssh "$HOST" "cat > $NGINX_CONF" <<NGINX
upstream neuroguardian {
    server 127.0.0.1:$STABLE_PORT;
}
NGINX
  ssh "$HOST" "nginx -s reload"
  echo "[promote] Canary promovido a stable exitosamente"
}

echo "=== Canary Release: NeuroGuardian API ==="
echo "Host: $HOST"
echo "Nueva imagen: $NEW_IMAGE"
echo "Peso inicial: $CANARY_WEIGHT%"

validate_percentage

if ! healthcheck_service "$STABLE_PORT" "stable"; then
  echo "[error] Stack stable no disponible. Abortando."
  exit 1
fi

deploy_canary
if ! healthcheck_service "$CANARY_PORT" "canary"; then
  echo "[error] Canary no saludable. Ejecutando rollback automático."
  rollback_canary
  exit 1
fi

update_nginx_weight
if ! monitor_error_rate "$CANARY_STEP_TIME" "fase-1 (${CANARY_WEIGHT}%)"; then
  rollback_canary
  exit 1
fi

CANARY_WEIGHT=50
update_nginx_weight
if ! monitor_error_rate "$CANARY_STEP_TIME" "fase-2 (50%)"; then
  rollback_canary
  exit 1
fi

CANARY_WEIGHT=100
update_nginx_weight
if ! monitor_error_rate "$((CANARY_STEP_TIME / 2))" "fase-3 (100%)"; then
  rollback_canary
  exit 1
fi

promote_canary

echo ""
echo "=== Canary release completado exitosamente ==="
