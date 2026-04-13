# NeuroGuardian AI 🧠🛡️

Plataforma inteligente de asitencia cognitiva y médica para personas con Alzheimer y familiares/cuidadores. Diseñada para mantener la autonomía del paciente reduciendo la carga y proveyendo monitorización pasiva basada en Edge AI.

## Arquitectura

NeuroGuardian AI utiliza una arquitectura Híbrida Edge/Cloud:
- **Frontend & Edge AI:** Flutter App (iOS/Android) con modelos locales (ONNX/TFLite) procesando voz, reconocimiento facial (familiares) y giroscopio sin latencia.
- **Backend Analytics:** Python (FastAPI + PostgreSQL) para el modelo de datos, geocercas activas (Redis), WebSockets en tiempo real y Auth.
- **Orquestación:** Despliegue empaquetado en Docker.

## Funcionalidades Principales

1. **Memoria Asistida (Edge AI)**: Interfaz accesible con voz que recuerda al paciente dónde está y con quién (Face Rec).
2. **Sistema Anti-Wandering**: Alertas al cuidador cuando el paciente sale del Safe Radius, con geocercas en el lado del servidor.
3. **Control de Medicación**: App avisa y valida la toma correcta de medicamentos en la vista del paciente, usando reconocimiento visual y reglas.
4. **Dashboard Cuidador**: Monitoreo de latidos/pulsaciones e historial de anomalías en una app simple.

## Inicio Rápido (MVP Local)

Para levantar la base completa de la infraestructura backend:

```bash
docker-compose up --build -d
```

Este comando levanta:
1. API (FastAPI) en `http://localhost:8000` (docs en `/docs`)
2. Base de Datos (PostgreSQL)
3. Almacenaje Rápido (Redis) para ubicaciones en tiempo real y sistema WS.

**Para correr el MVP Flutter:**
```bash
cd frontend_flutter
flutter pub get
flutter run
```

## Estructura

- `backend/`: Código de alta concurrencia FastAPI.
- `frontend_flutter/`: App Flutter con doble modo (Caregiver / Patient Mode).
- `ai_models/`: Directorio donde residen pesos de red convertidos a formato móvil lite (TFLite/ONNX).

## Modelo Comercial

SaaS Freemium B2B2C. Aplicable a residencias o suscripción familiar individualizada con encriptación e2e (Cumplimiento GDPR/HIPAA).
