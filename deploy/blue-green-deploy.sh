#!/bin/bash
set -euo pipefail

# Blue-Green Deployment para NeuroGuardian API
# Uso: ./blue-green-deploy.sh <host> <docker_image_tag>
# Ej:  ./blue-green-deploy.sh user@prod-server neuroguardian/api:v1.2.3

HOST="${1:?Error: Host requerido (user@hostname)}"
IMAGE_TAG="${2:?Error: Docker image tag requerido}"
PROJECT_DIR="/opt/neuroguardian"
NGINX_CONF="/etc/nginx/sites-enabled/neuroguardian"
COMPOSE_FILE="docker-compose.yml"
COMPOSE_BLUE="docker-compose.blue.yml"
COMPOSE_GREEN="docker-compose.green.yml"
HEALTH_URL="http://localhost:8000/health"
MAX_RETRIES=12
RETRY_INTERVAL=5

get_active_stack() {
  local active
  active=$(ssh "$HOST" "readlink -f $NGINX_CONF" 2>/dev/null || echo "")
  if echo "$active" | grep -q "blue"; then
    echo "blue"
  else
    echo "green"
  fi
}

get_inactive_stack() {
  local active
  active=$(get_active_stack)
  if [ "$active" = "blue" ]; then
    echo "green"
  else
    echo "blue"
  fi
}

healthcheck() {
  local stack="$1"
  local port="$2"
  echo "[healthcheck] Verificando stack $stack en puerto $port..."
  for i in $(seq 1 $MAX_RETRIES); do
    if curl -sf -o /dev/null "$HEALTH_URL" --connect-to "::localhost:$port"; then
      echo "[healthcheck] Stack $stack responde correctamente"
      return 0
    fi
    echo "[healthcheck] Intento $i/$MAX_RETRIES - esperando..."
    sleep "$RETRY_INTERVAL"
  done
  echo "[healthcheck] ERROR: Stack $stack no responde tras $((MAX_RETRIES * RETRY_INTERVAL))s"
  return 1
}

switch_traffic() {
  local new_stack="$1"
  local new_port="$2"
  echo "[switch] Redirigiendo trafico a stack $new_stack (puerto $new_port)..."
  sed "s/upstream neuroguardian { server [^:]*:[0-9]*; }/upstream neuroguardian { server 127.0.0.1:$new_port; }/" \
    "$PROJECT_DIR/deploy/nginx-blue-green.conf" | \
    ssh "$HOST" "cat > $NGINX_CONF"
  ssh "$HOST" "nginx -s reload"
  echo "[switch] Trafico redirigido a $new_stack"
}

rollback() {
  local old_stack="$1"
  local old_port="$2"
  echo "[rollback] Revirtiendo a stack $old_stack (puerto $old_port)..."
  switch_traffic "$old_stack" "$old_port"
  echo "[rollback] Rollback completado"
}

echo "=== Blue-Green Deploy: NeuroGuardian API ==="
echo "Host: $HOST"
echo "Imagen: $IMAGE_TAG"

ACTIVE=$(get_active_stack)
INACTIVE=$(get_inactive_stack)
echo "[info] Stack activo: $ACTIVE"

BLUE_PORT=8001
GREEN_PORT=8002
ACTIVE_PORT=""
INACTIVE_PORT=""

if [ "$ACTIVE" = "blue" ]; then
  ACTIVE_PORT=$BLUE_PORT
  INACTIVE_PORT=$GREEN_PORT
else
  ACTIVE_PORT=$GREEN_PORT
  INACTIVE_PORT=$BLUE_PORT
fi

echo "[deploy] Desplegando stack $INACTIVE en puerto $INACTIVE_PORT..."

# Publicar imagen y desplegar stack inactivo
ssh "$HOST" "
  docker pull $IMAGE_TAG
  cat > $PROJECT_DIR/$COMPOSE_FILE <<'COMPOSE'
version: '3.8'
services:
  api-${INACTIVE}:
    image: $IMAGE_TAG
    ports:
      - '127.0.0.1:${INACTIVE_PORT}:8000'
    environment:
      - DATABASE_URL=postgresql://neuro_user:\${POSTGRES_PASSWORD}@db:5432/neuroguardian
      - REDIS_URL=redis://redis:6379/0
      - ENVIRONMENT=production
    healthcheck:
      test: ['CMD', 'python', '-c', 'import urllib.request,sys; sys.exit(0 if urllib.request.urlopen(\"http://127.0.0.1:8000/health\").status == 200 else 1)']
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s
    restart: unless-stopped
COMPOSE
  docker compose -p neuroguardian-${INACTIVE} -f $PROJECT_DIR/$COMPOSE_FILE up -d
"

# Healthcheck del stack inactivo
if ! healthcheck "$INACTIVE" "$INACTIVE_PORT"; then
  echo "[error] Healthcheck fallo para stack $INACTIVE"
  ssh "$HOST" "docker compose -p neuroguardian-$INACTIVE -f $PROJECT_DIR/$COMPOSE_FILE down"
  rollback "$ACTIVE" "$ACTIVE_PORT"
  exit 1
fi

# Switch de tráfico al nuevo stack
switch_traffic "$INACTIVE" "$INACTIVE_PORT"

# Healthcheck post-switch
if ! healthcheck "$INACTIVE" "$INACTIVE_PORT"; then
  echo "[error] Healthcheck post-switch fallo"
  rollback "$ACTIVE" "$ACTIVE_PORT"
  exit 1
fi

# Detener stack viejo
echo "[cleanup] Deteniendo stack $ACTIVE (anterior)..."
ssh "$HOST" "docker compose -p neuroguardian-$ACTIVE -f $PROJECT_DIR/$COMPOSE_FILE down" || true

echo ""
echo "=== Deploy completado exitosamente ==="
echo "Stack activo: $INACTIVE (puerto $INACTIVE_PORT)"
