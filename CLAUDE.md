# NeuroGuardian AI — Contexto de Proyecto

> El equipo de agentes, estándares globales y protocolos están definidos en `~/.claude/CLAUDE.md`.
> Este archivo solo contiene el contexto específico de NeuroGuardian.

---

## Stack de Este Proyecto

| Capa | Tecnología |
|---|---|
| **Backend** | Python 3.11 + FastAPI + SQLAlchemy + Alembic |
| **App Móvil** | Flutter (Dart) — dual mode: Patient / Caregiver |
| **Edge AI** | TFLite + ONNX (on-device, sin datos al servidor) |
| **BD principal** | PostgreSQL 15 (Docker) |
| **Caché / WS** | Redis 7 (Docker) |
| **Contenedores** | Docker Compose |
| **Cumplimiento** | GDPR + HIPAA (datos médicos PHI) |

## Levantamiento Rápido
```bash
# Backend completo (API + DB + Redis)
docker compose up --build -d

# Flutter
cd frontend_flutter && flutter pub get && flutter run
```

---

## Estructura del Proyecto
```
backend/
  app/
    api/          ← Routers: auth.py, patient.py, caregiver.py, medication.py
    core/         ← config.py, database.py, security.py (JWT + bcrypt)
    models/       ← SQLAlchemy ORM
    schemas/      ← Pydantic I/O schemas: patient, caregiver, medication, user
  Dockerfile
  requirements.txt

frontend_flutter/
  lib/
    main.dart
    screens/
      role_selection_screen.dart
      patient/patient_home_screen.dart
      caregiver/caregiver_dashboard_screen.dart

docker-compose.yml  ← api:8000 + postgres:5432 + redis:6379
```

---

## Contexto del Dominio (para todos los agentes)

### Usuarios
- **Paciente**: persona con Alzheimer. UI ultra-simplificada, fuente grande (20sp+), botones XXL, voz. No debe perderse en la app.
- **Cuidador**: familiar o profesional. Dashboard con alertas, historial, ubicación del paciente.

### Features Críticas (MVP en progreso)
| Feature | Estado | Agente responsable |
|---|---|---|
| Anti-Wandering (geocerca) | WS implementado, geocerca pendiente | Backend |
| Control de Medicación | Schemas OK, lógica de validación visual pendiente | Backend + Frontend |
| Memoria Asistida (Face Rec) | Pendiente — Edge AI on-device | Frontend |
| Dashboard Cuidador | Pantalla base OK, datos reales pendientes | Frontend + Backend |

### Reglas de Negocio Clave
1. El reconocimiento facial corre **100% on-device** — los vectores faciales nunca van al servidor
2. La ubicación GPS se actualiza en Redis con TTL 5 min (datos efímeros, no persistir)
3. El sistema de geocerca verifica si el paciente salió del `safe_radius` (en metros) definido por el cuidador
4. Alertas de medicación: si el paciente no confirma en 30 min → notificación push al cuidador
5. El paciente no puede ver el dashboard del cuidador, y viceversa (roles separados en JWT)

### Variables de Entorno Necesarias (ver `.env.example` si existe)
```env
DATABASE_URL=postgresql://neuro_user:CHANGE_ME@db:5432/neuroguardian
REDIS_URL=redis://redis:6379/0
SECRET_KEY=<32+ bytes hex — generar con openssl rand -hex 32>
POSTGRES_PASSWORD=CHANGE_ME
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:8000"]
```

---

## Reglas Específicas de Este Proyecto

- **Nunca** loguear nombre, diagnóstico, ubicación o medicación del paciente
- Toda migración de BD via Alembic — no `create_all()` en producción
- WebSocket `/ws/patient/{id}/location`: JWT validado antes de `accept()` (ya implementado)
- El `patient_id` en rutas siempre verificar contra el `caregiver_id` del token JWT
- Tests: `backend/tests/` con pytest + httpx AsyncClient
- Documentación API disponible en `http://localhost:8000/docs` (Swagger auto-generado)

---

## Agente de Seguridad — Puntos Críticos de Este Proyecto

1. **Ruta `/ws/patient/{id}/location`**: verifica que el cuidador en el JWT es el cuidador asignado al paciente
2. **Endpoint de medicación**: doble verificación de ownership (caregiver → patient → medication)
3. **Datos biométricos** (Face Rec): nunca serializar ni enviar al backend, solo hashes/embeddings locales
4. **Redis**: las claves de ubicación deben tener TTL, nunca persistir indefinidamente
