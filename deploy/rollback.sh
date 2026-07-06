#!/bin/bash
set -euo pipefail

HOST="${1:?Error: Host requerido (user@hostname)}"
PROJECT_DIR="/opt/neuroguardian"
NGINX_CONF="/etc/nginx/sites-enabled/neuroguardian"
COMPOSE_FILE="$PROJECT_DIR/docker-compose.yml"
ENV_FILE="$PROJECT_DIR/.env"
PROMETHEUS_URL="http://localhost:9090"
SLACK_WEBHOOK="${SLACK_WEBHOOK_URL:-}"
ERROR_THRESHOLD=5.0
CHECK_INTERVAL=30
MONITOR_TIMEOUT=3600

LATEST_TAG_FILE="$PROJECT_DIR/.latest-stable-tag"
LAST_DEPLOY_LOG="$PROJECT_DIR/.last-deploy.log"

log() { echo "[$(date +%Y-%m-%dT%H:%M:%S)] $*"; }

error() { log "ERROR: $*"; }

notify_slack() {
  if [ -n "$SLACK_WEBHOOK" ]; then
    local message="$1"
    curl -sf -X POST -H "Content-Type: application/json" \
      -d "{\"text\":\"🚨 NeuroGuardian Rollback: $message\"}" \
      "$SLACK_WEBHOOK" 2>/dev/null || true
  fi
}

notify_teams() {
  local webhook="${TEAMS_WEBHOOK_URL:-}"
  if [ -n "$webhook" ]; then
    local message="$1"
    curl -sf -X POST -H "Content-Type: application/json" \
      -d "{\"title\":\"NeuroGuardian Rollback\",\"text\":\"$message\"}" \
      "$webhook" 2>/dev/null || true
  fi
}

get_current_error_rate() {
  local error_rate
  error_rate=$(ssh "$HOST" "
    curl -sf '$PROMETHEUS_URL/api/v1/query' --data-urlencode \
      'query=rate(http_requests_total{status=~\"5..\"}[2m]) / rate(http_requests_total[2m]) * 100' 2>/dev/null \
    | python3 -c \"import sys,json; d=json.load(sys.stdin); print(d['data']['result'][0]['value'][1] if d['data']['result'] else '0')\"" 2>/dev/null || echo "0"
  )
  echo "$error_rate"
}

get_latest_stable_tag() {
  if ssh "$HOST" "[ -f $LATEST_TAG_FILE ]"; then
    ssh "$HOST" "cat $LATEST_TAG_FILE"
  else
    echo ""
  fi
}

perform_rollback() {
  local previous_tag
  previous_tag=$(get_latest_stable_tag)

  if [ -z "$previous_tag" ]; then
    error "No hay tag anterior registrado. No se puede hacer rollback."
    notify_slack "Rollback fallido: no hay tag anterior disponible"
    return 1
  fi

  log "Iniciando rollback a imagen: $previous_tag"

  local active_port
  active_port=$(ssh "$HOST" "
    grep -oP 'server\s+127\.0\.0\.1:\K[0-9]+' $NGINX_CONF | head -1
  ")

  local inactive_port
  if [ "$active_port" = "8001" ]; then
    inactive_port=8002
  else
    inactive_port=8001
  fi

  local stack_name
  if [ "$inactive_port" = "8002" ]; then
    stack_name="green"
  else
    stack_name="blue"
  fi

  log "Desplegando stack $stack_name (puerto $inactive_port) con imagen $previous_tag..."

  ssh "$HOST" "
    docker pull $previous_tag
    sed 's|image: .*|image: $previous_tag|' $COMPOSE_FILE > $PROJECT_DIR/docker-compose.rollback.yml
    docker compose -p neuroguardian-rollback -f $PROJECT_DIR/docker-compose.rollback.yml up -d
  "

  sleep 10
  if ! curl -sf -o /dev/null "http://localhost:$inactive_port/health" --connect-to "::localhost:$inactive_port"; then
    error "Rollback: healthcheck fallo para stack $stack_name"
    notify_slack "Rollback: healthcheck fallo al desplegar $previous_tag"
    ssh "$HOST" "docker compose -p neuroguardian-rollback -f $PROJECT_DIR/docker-compose.rollback.yml down" || true
    return 1
  fi

  log "Redirigiendo trafico a stack $stack_name..."
  sed "s/upstream neuroguardian { server [^:]*:[0-9]*; }/upstream neuroguardian { server 127.0.0.1:$inactive_port; }/" \
    "$PROJECT_DIR/deploy/nginx-blue-green.conf" | \
    ssh "$HOST" "cat > $NGINX_CONF"
  ssh "$HOST" "nginx -s reload"

  local current_container
  current_container=$(ssh "$HOST" "docker ps --filter name=neuroguardian --format '{{.Names}}' | head -1" 2>/dev/null || echo "")
  if [ -n "$current_container" ]; then
    old_stack_name=$(ssh "$HOST" "docker inspect $current_container --format '{{.Name}}' | sed 's|/||'")
    ssh "$HOST" "docker compose -p $old_stack_name -f $COMPOSE_FILE down" || true
  fi

  log "Rollback completado a $previous_tag"
  notify_slack "Rollback completado a $previous_tag"
  return 0
}

log "=== Rollback Monitor iniciado ==="
log "Host: $HOST"
log "Umbral de error: ${ERROR_THRESHOLD}%"
log "Intervalo de chequeo: ${CHECK_INTERVAL}s"
log "Timeout: ${MONITOR_TIMEOUT}s"

ERROR_COUNT=0
MAX_ERRORS=3
START_TIME=$SECONDS

while [ $((SECONDS - START_TIME)) -lt $MONITOR_TIMEOUT ]; do
  ERROR_RATE=$(get_current_error_rate)
  log "Error rate actual: ${ERROR_RATE}%"

  if (( $(echo "$ERROR_RATE > $ERROR_THRESHOLD" | bc -l 2>/dev/null || echo "0") )); then
    ERROR_COUNT=$((ERROR_COUNT + 1))
    log "ALERTA: Error rate ${ERROR_RATE}% supera umbral ${ERROR_THRESHOLD}% (conteo: $ERROR_COUNT/$MAX_ERRORS)"

    if [ "$ERROR_COUNT" -ge "$MAX_ERRORS" ]; then
      log "CRITICO: $MAX_ERRORS chequeos consecutivos fallidos. Ejecutando rollback..."
      notify_slack "CRITICO: Error rate ${ERROR_RATE}% por $MAX_ERRORS chequeos. Ejecutando rollback."
      notify_teams "Rollback automático iniciado — error rate: ${ERROR_RATE}%"

      if perform_rollback; then
        log "Rollback exitoso. Reiniciando monitoreo."
        ERROR_COUNT=0
      else
        error "Rollback fallido. Notificando..."
        notify_slack "URGENTE: Rollback fallido. Se requiere intervencion manual."
        sleep 60
      fi
    fi
  else
    ERROR_COUNT=0
  fi

  sleep "$CHECK_INTERVAL"
done

log "Monitor finalizado por timeout (${MONITOR_TIMEOUT}s)"
