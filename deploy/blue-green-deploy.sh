#!/bin/bash
set -euo pipefail

HOST="${1:?Error: Host requerido (user@hostname)}"
IMAGE_TAG="${2:?Error: Docker image tag requerido}"
PROJECT_DIR="/opt/neuroguardian"
NGINX_CONF="/etc/nginx/sites-enabled/neuroguardian"
COMPOSE_FILE="docker-compose.yml"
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

healthcheck_dependencies() {
  local stack="$1"
  echo "[healthcheck] Verificando dependencias (DB y Redis)..."
  ssh "$HOST" "docker compose -p neuroguardian-${stack} exec -T db pg_isready -U neuro_user -d neuroguardian" 2>/dev/null || {
    echo "[healthcheck] DB no disponible para stack $stack"
    return 1
  }
  ssh "$HOST" "docker compose -p neuroguardian-${stack} exec -T redis redis-cli ping" 2>/dev/null || {
    echo "[healthcheck] Redis no disponible para stack $stack"
    return 1
  }
  echo "[healthcheck] Dependencias OK para stack $stack"
  return 0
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

# Desplegar stack inactivo usando el docker-compose.yml base con tag modificado
ssh "$HOST" "docker pull $IMAGE_TAG"
ssh "$HOST" "sed 's|image: .*|image: $IMAGE_TAG|' $PROJECT_DIR/$COMPOSE_FILE > $PROJECT_DIR/docker-compose.${INACTIVE}.yml"
ssh "$HOST" "docker compose -p neuroguardian-${INACTIVE} -f $PROJECT_DIR/docker-compose.${INACTIVE}.yml up -d"

# Verificar dependencias (BD, Redis)
if ! healthcheck_dependencies "$INACTIVE"; then
  echo "[error] Dependencias no disponibles para stack $INACTIVE"
  ssh "$HOST" "docker compose -p neuroguardian-$INACTIVE -f $PROJECT_DIR/docker-compose.${INACTIVE}.yml down"
  rollback "$ACTIVE" "$ACTIVE_PORT"
  exit 1
fi

# Healthcheck del stack inactivo
if ! healthcheck "$INACTIVE" "$INACTIVE_PORT"; then
  echo "[error] Healthcheck fallo para stack $INACTIVE"
  ssh "$HOST" "docker compose -p neuroguardian-$INACTIVE -f $PROJECT_DIR/docker-compose.${INACTIVE}.yml down"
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
ssh "$HOST" "docker compose -p neuroguardian-$ACTIVE -f $PROJECT_DIR/docker-compose.${ACTIVE}.yml down" || true

echo ""
echo "=== Deploy completado exitosamente ==="
echo "Stack activo: $INACTIVE (puerto $INACTIVE_PORT)"
