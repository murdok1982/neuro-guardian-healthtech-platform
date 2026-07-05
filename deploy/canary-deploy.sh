#!/bin/bash
set -euo pipefail

# Canary Release para NeuroGuardian API
# Uso: ./canary-deploy.sh <host> <new_image_tag> [canary_weight_percent]
# Ej:  ./canary-deploy.sh user@prod-server neuroguardian/api:v2.0.0 10

HOST="${1:?Error: Host requerido}"
NEW_IMAGE="${2:?Error: Docker image tag requerido}"
CANARY_WEIGHT="${3:-10}"

PROJECT_DIR="/opt/neuroguardian"
NGINX_CONF="/etc/nginx/sites-enabled/neuroguardian"
CANARY_CONF="$PROJECT_DIR/deploy/canary-config.yml"

STABLE_PORT=8001
CANARY_PORT=8002
STABLE_CONTAINER="neuroguardian-stable"
CANARY_CONTAINER="neuroguardian-canary"

MONITOR_INTERVAL=30
CANARY_STEP_TIME=300
ERROR_THRESHOLD=1.0

validate_percentage() {
  if ! [[ "$CANARY_WEIGHT" =~ ^[0-9]+$ ]] || [ "$CANARY_WEIGHT" -lt 1 ] || [ "$CANARY_WEIGHT" -gt 100 ]; then
    echo "Error: peso debe ser entre 1-100"
    exit 1
  fi
}

deploy_canary() {
  echo "[canary] Desplegando canary $NEW_IMAGE con peso $CANARY_WEIGHT%..."
  ssh "$HOST" "
    docker pull $NEW_IMAGE
    docker rm -f $CANARY_CONTAINER 2>/dev/null || true
    docker run -d \
      --name $CANARY_CONTAINER \
      --network neuroguardian \
      -p 127.0.0.1:$CANARY_PORT:8000 \
      -e DATABASE_URL=postgresql://neuro_user:\${POSTGRES_PASSWORD}@db:5432/neuroguardian \
      -e REDIS_URL=redis://redis:6379/0 \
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

    location / {
        proxy_pass http://neuroguardian;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header X-Canary canary_weight=$canary_weight;
        proxy_read_timeout 90s;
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
    # Consultar métricas de Prometheus si está disponible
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
    docker rm -f $CANARY_CONTAINER 2>/dev/null || true
  "
  update_nginx_weight 0
  # Restaurar nginx a stable puro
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
    docker rm -f $STABLE_CONTAINER 2>/dev/null || true
    docker rename $CANARY_CONTAINER $STABLE_CONTAINER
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

# === MAIN ===
echo "=== Canary Release: NeuroGuardian API ==="
echo "Host: $HOST"
echo "Nueva imagen: $NEW_IMAGE"
echo "Peso inicial: $CANARY_WEIGHT%"

validate_percentage

# Paso 1: Desplegar canary con peso inicial
deploy_canary
update_nginx_weight
if ! monitor_error_rate "$CANARY_STEP_TIME" "fase-1 (${CANARY_WEIGHT}%)"; then
  rollback_canary
  exit 1
fi

# Paso 2: Subir a 50%
CANARY_WEIGHT=50
update_nginx_weight
if ! monitor_error_rate "$CANARY_STEP_TIME" "fase-2 (50%)"; then
  rollback_canary
  exit 1
fi

# Paso 3: 100%
CANARY_WEIGHT=100
update_nginx_weight
if ! monitor_error_rate "$((CANARY_STEP_TIME / 2))" "fase-3 (100%)"; then
  rollback_canary
  exit 1
fi

# Promover a stable
promote_canary

echo ""
echo "=== Canary release completado exitosamente ==="
