<div align="center">

# NeuroGuardian 🧠💙

### Tu ángel de la guarda digital para personas con Alzheimer

*Hecho con amor para abuelos, padres y quienes los cuidan*

</div>

---

## ¿Qué es esto? 🤔

Imagina que tu abuelo tiene un **ángel invisible** que siempre lo cuida:

- 👴 Si se sale del jardín sin querer → te avisa al instante
- 💊 Si olvida tomar su medicina → te manda un recordatorio
- 🆘 Si se siente mal → con solo apretar un botón enorme, te llega una alerta
- 📸 Si no reconoce a alguien → la app le muestra fotos de la familia

**Eso es NeuroGuardian.** Una aplicación que cuida de quienes ya no pueden cuidarse solos.

---

## ¿Cómo funciona? (en sencillo) 🏠

Piensa en ello como un **walkie-talkie mágico** entre dos personas:

### 👴 Para el paciente (la persona con Alzheimer)

La app es **súper sencilla** a propósito:

| Pantalla | Para qué sirve |
|----------|---------------|
| 🏠 **Pantalla principal** | Muestra la hora con letras GIGANTES, saluda, y tiene botones enormes |
| 💊 **Mis medicinas** | Muestra qué pastillas tomar y a qué hora. ¡Solo toca la pastilla para decir "ya la tomé"! |
| 🆘 **Emergencia** | Un botón ROJO gigante. Lo aprietas **sin soltar** y automáticamente avisa al familiar |
| 🖼️ **Mis recuerdos** | Fotos de la familia para ayudar a recordar caras y nombres |

**Cosas importantes:**
- ✅ Los botones son enormes (como del tamaño de tu mano)
- ✅ Las letras son grandes para que se vean bien
- ✅ Colores de alto contraste (nada de letras grises sobre fondo gris)
- ✅ No hay cosas complicadas — una sola acción por pantalla
- ✅ La pantalla no se puede capturar (privacidad total)

### 👩 Para el cuidador (el familiar que vigila)

La app te muestra **todo lo que necesitas saber** en una sola pantalla:

| Qué ves | Para qué sirve |
|---------|---------------|
| 📍 **Dónde está** | La ubicación de tu familiar en tiempo real |
| 🚶 **¿Salió de la zona?** | Si se sale del barrio, te llega una alerta al móvil |
| 💊 **¿Tomó su medicina?** | Ves si ya confirmó o aún no |
| 🆘 **¿Pidió ayuda?** | Si aprieta el botón de emergencia, lo sabes al instante |
| 📊 **Resumen del día** | Cuántas alertas hubo, medicinas tomadas, etc. |

---

## ¿Qué tecnología usa? (para los curiosos) 🔧

Sin usar palabras complicadas:

| Parte | ¿Qué es? | ¿Para qué sirve? |
|-------|----------|-----------------|
| 📱 **App móvil** | Una aplicación en el teléfono | La que usan el paciente y el cuidador |
| 🖥️ **Servidor** | Una computadora especial | Guarda la información y manda alertas |
| 🗄️ **Base de datos** | Un archivador digital | Guarda quién es cada persona, sus medicinas, etc. |
| ⚡ **Redis** | Una libreta de notas rapidísima | Guarda la ubicación por un ratito (5 min) |
| 🧠 **Inteligencia Artificial** | Un cerebro electrónico | Reconoce rostros y voces (todo en el teléfono, nunca se sube a internet) |

### ¿Y los datos del paciente? 🔒

**Máxima seguridad.** Así de simple:

| Dato | ¿A dónde va? |
|-----|-------------|
| 👤 **Nombre del paciente** | Solo al servidor (nunca a nadie más) |
| 📍 **Ubicación** | Se borra solita a los 5 minutos |
| 🧠 **Reconocimiento facial** | **NUNCA** sale del teléfono |
| 💊 **Medicinas** | Solo al servidor |
| 🆘 **Alertas de emergencia** | Al servidor y al cuidador |

Todo va con **candado digital** (HTTPS/WSS) — nadie puede espiar.

---

## ¿Cómo lo pongo en marcha? 🚀

### Para probarlo en tu computadora:

```bash
# 1. Arrancar el servidor
docker compose up --build -d

# 2. Abrir la app en el teléfono
cd frontend_flutter
flutter pub get
flutter run
```

### Para ponerlo en internet de verdad:

El proyecto ya tiene todo listo para funcionar en **internet real**:
- ✅ Servidor preparado para usar HTTPS (candado verde 🔒)
- ✅ Despliegue automático cuando haces cambios
- ✅ Monitoreo 24/7 (si algo falla, te avisa por correo o Slack)
- ✅ Escáner de seguridad automático

---

## ¿Quién hizo esto? 👨‍💻

**Gustavo Lobato Clara** — Un desarrollador que quería ayudar a las familias que cuidan de personas con Alzheimer.

> *"Mi objetivo es que las familias duerman tranquilas sabiendo que su ser querido está siendo vigilado por un ángel digital."*

---

## Licencia 📄

Este proyecto es de **código abierto para uso NO comercial**. 
Puedes usarlo, modificarlo y compartirlo, pero no para ganar dinero con ello.

Para más detalles, lee el archivo [LICENSE](LICENSE).

---

<div align="center">
  <sub>Hecho con ❤️ y ☕ para todas las familias que cuidan de quienes más lo necesitan</sub>
</div>
