<div align="center">
  <img src="https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge" alt="Status Badge"/>
  <img src="https://img.shields.io/badge/License-Non--Commercial-blue?style=for-the-badge" alt="License"/>
  <img src="https://img.shields.io/badge/Platform-Flutter_|_FastAPI-blueviolet?style=for-the-badge" alt="Stack"/>

  <h1>🧠 NeuroGuardian AI 🛡️</h1>
  <p><em>Plataforma inteligente de asistencia cognitiva y médica para personas con Alzheimer y sus cuidadores, basada en Edge AI.</em></p>
</div>

<br>

## 📝 Descripción del Proyecto

NeuroGuardian AI diseña un ecosistema que ayuda a mantener la autonomía del paciente reduciendo la carga sobre los familiares y profesionales. Utilizando **Edge AI** para procesamiento sin latencia en el móvil y un backend seguro con **FastAPI** para análisis en tiempo real. 

### 🎯 Objetivos Principales

- **Fomentar la autonomía:** Otorgar mayor independencia a personas con neurodivergencias.
- **Reducir la carga de cuidado:** Proveer a los cuidadores sistemas automáticos (anti-wandering, medicación).
- **Procesamiento de datos seguro:** Mantener datos biométricos sensibles localmente (100% On-Device).

---

## 🗺️ Mapa Mental del Sistema

```mermaid
mindmap
  root((NeuroGuardian AI))
    Aplicación Móvil (Flutter)
      Modo Paciente
        Recordatorio Visual
        UI Accesible y Grande
        Face ID On-Device
      Modo Cuidador
        Dashboard en Vivo
        Alertas de Wandering
        Configuración de Zonas
    Backend (FastAPI)
      Websockets
      Base de Datos (PostgreSQL)
      Cache en Memoria (Redis)
    Seguridad
      Cumplimiento HIPAA / GDPR
      Roles de Seguridad con JWT
      Biometría No Persistente
```

---

## 🏗️ Arquitectura de Solución Híbrida

La plataforma se despliega como un entorno coordinado entre cliente pesado con inteligencia propia (Edge AI) y Microservicios ligeros.

```mermaid
flowchart TB
    subgraph Edge[Dispositivo Móvil - Flutter]
        UI[Patient UI & Caregiver UI]
        AI[Modelos Edge AI <br/> TFLite/ONNX]
    end

    subgraph Backend[Servidores en la Nube]
        API[FastAPI Router Auth & Ops]
        WS[WebSocket Geofencing]
        DB[(PostgreSQL 15)]
        Cache[(Redis 7)]
    end

    UI -- REST/JSON --> API
    UI -- Realtime Geofencing --> WS
    AI -.-> UI
    
    API <--> DB
    API <--> Cache
    WS <--> Cache
```

1. **Memoria Asistida (Edge AI):** Modelos locales procesan rostro y reconcomiento vocal sin depender de conexión permanente.
2. **Sistema Anti-Wandering:** WS Server y Redis monitoreando la latitud y longitud.
3. **Control de Medicación:** Notificaciones asíncronas y confirmaciones visuales.
4. **Dashboard de Resumen:** Sistema para el cuidador que ayuda a prever problemas tomando como base el histórico del paciente.

---

## ⚙️ Configuración y Despliegue

### Requisitos Previos
- **Docker & Docker Compose** (para Backend y Base de datos)
- **Flutter SDK** (para compilar la aplicación móvil y ejecutar el entorno de Dart)

### 1. Iniciar Infraestructura Backend

```bash
# Levantar los contenedores de DB y Caché
docker-compose up --build -d
```

Verifica el funcionamiento de la API visitando los docs generados desde el contenedor: `http://localhost:8000/docs`.

### 2. Ejecutar Cliente Flutter

```bash
cd frontend_flutter
flutter pub get
flutter run
```

---

## 🛡️ Aspectos de Seguridad y Privacidad

- **Cumplimiento y Anonimato:** Los datos críticos médicos o biométricos de los pacientes no traspasan los límites del teléfono (nunca se envían al servidor).
- **Protección de Tráfico:** Todas las comunicaciones requerirán el uso de un certificado de TLS vigente (HTTPS / WSS).
- **Acceso Role-Based (RBAC):** Validaciones por JWT, un paciente no puede visualizar el perfil del cuidador y el dashboard principal protege con Auth.

---

## 📄 Licencia

Este proyecto se distribuye bajo una **Licencia de Código Abierto para Uso No Comercial**. Permite copiar, usar y modificar su contenido de manera orientada a fines no lucrativos. 

Para consultar todos los detalles, restricciones sobre explotación y consideraciones de los derechos de autor de **Gustavo Lobato Clara**, puedes consultar el archivo de [LICENSE](LICENSE).
