# Manual de Usuario — Sistema de Posgrado UTN FRLP

Guía operativa completa del **Sistema de Gestión Académica de Posgrado (UTN FRLP)** para instalación, acceso por roles y uso de los módulos **Core**, **MOD-B (Gestión Docente)**, **MOD-C (Seguimiento de Graduación y CPR)** y **MOD-D (Panel de Conducción)**.

---

## Tabla de Contenidos

1. [Instalación y puesta en marcha](#1-instalación-y-puesta-en-marcha)
2. [Roles, permisos y credenciales](#2-roles-permisos-y-credenciales)
3. [Flujo del Aspirante (Módulo Core)](#3-flujo-del-aspirante-módulo-core)
4. [Flujo de Coordinación — Legajos y Cohortes (Módulo Core)](#4-flujo-de-coordinación--legajos-y-cohortes-módulo-core)
5. [Módulo B — Gestión Docente y Seminarios](#5-módulo-b--gestión-docente-y-seminarios)
6. [Módulo C — Seguimiento de Graduación y Portal CPR](#6-módulo-c--seguimiento-de-graduación-y-portal-cpr)
7. [Módulo D — Panel de Conducción y Reportes](#7-módulo-d--panel-de-conducción-y-reportes)
8. [Notificaciones por correo y tareas automáticas](#8-notificaciones-por-correo-y-tareas-automáticas)

---

## 1. Instalación y puesta en marcha

### Requisitos previos

* **Git** 2.x o superior
* **Docker Desktop** (incluye Docker Engine y Docker Compose v2)
* *(Opcional, solo para desarrollo/tests fuera de Docker)*: **Node.js 22+**, **pnpm 10** y **Python 3.12+**

### Levantar el entorno completo con Docker Compose

```bash
# 1. Clonar el repositorio
git clone https://github.com/JoakoLP/postgrados_frlp.git
cd postgrados_frlp

# 2. Crear el archivo de variables de entorno a partir del ejemplo
cp .env.example .env      # Linux / macOS / Git Bash
# Copy-Item .env.example .env   # Windows PowerShell

# 3. Construir y levantar todos los servicios
docker compose up -d --build
```

Al iniciar el contenedor `backend`, su punto de entrada ejecuta automáticamente:
1. `alembic upgrade head` (aplica todas las migraciones en PostgreSQL 16).
2. `python -m scripts.seed` (en modo `development`, carga de forma idempotente usuarios de prueba, cohortes 2024–2027, legajos en distintos estados, PDFs de ejemplo, seminarios, asistencias, notas, trabajos finales, avances de tesis y semáforos).

### URLs de los servicios

| Servicio | URL | Propósito |
|---|---|---|
| **Aplicación Web (Frontend)** | `http://localhost:3000` | Interfaz principal para aspirantes, docentes, coordinación y CPR |
| **API REST / Swagger UI** | `http://localhost:8000/api/docs` | Documentación interactiva OpenAPI del backend FastAPI |
| **MailHog (Bandeja SMTP)** | `http://localhost:8025` | Visualización de todos los correos emitidos en desarrollo |
| **PostgreSQL 16** | `localhost:5432` | Base de datos `postgrado_dev` (usuario `postgrado_user`) |

### Verificación rápida del entorno

```bash
# Verificar estado de contenedores (db y backend deben figurar healthy)
docker compose ps

# Ejecutar suite de tests de backend (123 tests, cobertura ≥70%)
docker compose exec backend pytest --cov=src --cov-fail-under=70

# Ejecutar lint, tests (22 pruebas) y build de frontend
docker compose exec frontend pnpm run lint
docker compose exec frontend pnpm test
docker compose exec frontend pnpm run build
```

### Configuración de correo: MailHog local vs. envío real (SMTP)

El destino de los correos se controla exclusivamente mediante las variables `SMTP_*` del archivo local `.env` (excluido de Git):

#### Modo A — MailHog local (por defecto en desarrollo y CI, sin envíos externos)

Todos los correos quedan capturados en la bandeja web `http://localhost:8025`:

```dotenv
SMTP_HOST=mailhog
SMTP_PORT=1025
SMTP_USER=
SMTP_PASSWORD=
SMTP_STARTTLS=false
SMTP_USE_SSL=false
EMAIL_FROM=noreply@posgrado.frlp.utn.edu.ar
FRONTEND_URL=http://localhost:3000
```

#### Modo B — Envío real a casillas externas (Gmail / SMTP institucional)

Para que los correos lleguen a casillas reales, reemplace las variables `SMTP_*` en `.env`:

```dotenv
# Ejemplo con Gmail (requiere verificación en 2 pasos + Contraseña de aplicación)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu-cuenta@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
SMTP_STARTTLS=true
SMTP_USE_SSL=false
EMAIL_FROM=tu-cuenta@gmail.com
FRONTEND_URL=http://localhost:3000
```

*(Si su proveedor utiliza SSL directo en puerto `465`, configure `SMTP_PORT=465`, `SMTP_STARTTLS=false` y `SMTP_USE_SSL=true`).*

#### Aplicar cambios y verificar qué modo está activo

Cada vez que modifique `.env`, recree el contenedor `backend` con `up -d` (un `restart` simple no relee `.env`):

```bash
# 1. Aplicar las nuevas variables de .env en backend
docker compose up -d backend

# 2. Comprobar qué servidor SMTP tiene activo el backend (sin exponer contraseñas)
docker compose exec backend python -c "from src.core.config import settings; print(settings.smtp_host, settings.smtp_port, 'STARTTLS=', settings.smtp_starttls, 'SSL=', settings.smtp_use_ssl)"

# 3. Enviar un correo de prueba al destino configurado
docker compose exec backend python -m scripts.probar_smtp --destinatario destino@ejemplo.com

# Opcional: crear un usuario administrativo con correo real
docker compose exec backend python -m scripts.crear_usuario usuario@ejemplo.com COORDINADOR
```

> **Nota para Windows 11 + Docker Desktop (WSL2):** si al abrir `http://localhost:3000` el navegador queda cargando indefinidamente por reenvío IPv6 (`[::1]`), configure `networkingMode=mirrored` en `%USERPROFILE%\.wslconfig` (sección `[wsl2]`), ejecute `wsl --shutdown` y reinicie Docker Desktop.

---

## 2. Roles, permisos y credenciales

El sistema implementa control de acceso basado en roles (**RBAC**) con autenticación JWT + rotación de refresh tokens para el personal interno, código de seguimiento para aspirantes y enlace temporal segregado por seminario para docentes.

| Rol / Perfil | Mecanismo de acceso | Rutas habilitadas | Acciones principales |
|---|---|---|---|
| **Aspirante / Estudiante** | Público + Código de acceso recibido por correo | `/inscripcion`, `/seguimiento` | Preinscribirse, subir/reemplazar PDFs, consultar estado y seminarios, confirmar subsanación de legajo observado |
| **Docente** | Enlace temporal con token en fragmento `#token=...` | `/docente/seminarios/:id` | Registrar clases, cargar asistencia y calificaciones (manual o Excel), exportar planilla |
| **COORDINADOR** | Login (`/login`) con JWT | `/coordinador/legajos`, `/coordinador/gestion-docente`, `/coordinador/graduacion`, `/coordinador/panel` | Revisar y aprobar/observar/rechazar/matricular/graduar legajos, gestionar cohortes, administrar seminarios y enlaces docentes, gestionar semáforos/alertas y consultar estadísticas |
| **CPR** | Login (`/login`) con JWT | `/cpr/trabajos-finales` | Buscar estudiantes activos/graduados por selector o DNI, registrar/editar Trabajos Finales (TFI/Tesis) y cargar Avances de Tesis |
| **ADMIN** | Login (`/login`) con JWT | Vistas de coordinación y administración | Acceso administrativo general y supervisión |

### Credenciales de desarrollo (cargadas por `scripts.seed`)

| Rol | Email | Contraseña |
|---|---|---|
| **COORDINADOR** | `admin@fenix.test` | `Admin1234!` |
| **CPR** | `cpr@fenix.test` | `Cpr1234!` |
| **ADMIN** | `sistema@fenix.test` | `Sistema1234!` |

### Inicio de sesión del personal

Desde la barra superior, haga clic en **Iniciar sesión** (`/login`) e ingrese su email y contraseña institucional. Tras autenticarse, la barra superior habilita automáticamente los enlaces correspondientes a su rol (**Gestión de coordinación** o **Trabajos Finales (CPR)**).

![Inicio de sesión del personal](manual/capturas/03-login.png)

### Recuperación de contraseña (`¿Olvidaste tu contraseña?`)

Si un usuario del personal (`COORDINADOR`, `CPR` o `ADMIN`) olvida su contraseña:

1. En `/login`, haga clic en **¿Olvidaste tu contraseña?** (accede a `/recuperar-contrasena`).
2. Ingrese el correo electrónico de la cuenta y pulse **Enviar código de recuperación**. Por seguridad (prevención de enumeración de cuentas), el sistema siempre muestra una confirmación genérica, pero solo envía el correo si existe una cuenta activa asociada.

![Solicitud de recuperación de contraseña](manual/capturas/03b-recuperar-contrasena.png)

3. En su casilla recibirá un correo con un **botón/enlace directo** (`/restablecer-contrasena?email=...&codigo=...`) y un **código corto de un solo uso válido por 30 minutos**.
4. Al abrir el enlace (o ingresar el código manualmente), defina y confirme la nueva contraseña (mínimo 8 caracteres incluyendo letras y números) y presione **Cambiar contraseña**. Al completarse, se invalidan el código y todas las sesiones previas activas.

![Restablecimiento de contraseña con código y nueva clave](manual/capturas/03c-restablecer-contrasena.png)

---

## 3. Flujo del Aspirante (Módulo Core)

### 3.1 Preinscripción online (`/inscripcion`)

El formulario público guía al aspirante en **3 pasos** y guarda automáticamente un **borrador local** en el navegador (válido por 30 días, indexado por email) para retomar la carga sin perder datos.

* **Paso 1 — Datos Personales:** selección de cohorte activa (si existen inscripciones abiertas; de lo contrario se muestra el aviso con la fecha de próxima apertura), elección de **1 o hasta 2 carreras** (`Especialización`, `Maestría`, `Doctorado`), DNI/Pasaporte (único por cohorte), nombre, apellido, emails, teléfonos y opción **¿Solicitaste beca?** (`30%` o `100%`).
* **Paso 2 — Domicilio y Formación Académica:** domicilio, ciudad, provincia, país, título de grado, título de posgrado (opcional), cómo conoció la oferta y carta de motivación.
* **Paso 3 — Documentación en PDF:** carga de archivos obligatorios con **vista previa integrada** antes de enviar:
  * Formulario de preinscripción firmado (`FORM_INSCRIPCION`)
  * DNI / Pasaporte (`DNI`)
  * Copia de título de grado (`TITULO`)
  * Partida de nacimiento (`PARTIDA`)
  * Constancia de CUIT/CUIL (`CUIT`)
  * Título de posgrado (`TITULO_POSGRADO`, si declaró título de posgrado)
  * Formulario de beca (`FORM_BECA`, si solicitó beca)

Cada archivo se valida en servidor verificando **firma real PDF (magic bytes `%PDF`)**, tamaño máximo de **5 MB**, cálculo de checksum **SHA-256** y almacenamiento fuera del directorio público.

Al confirmar el envío, el sistema muestra en pantalla y envía por correo (visible en MailHog en `http://localhost:8025`) un **código corto de seguimiento** (ej. `A7K3-9M2P`).

![Formulario de Preinscripción de Aspirante](manual/capturas/01-inscripcion-aspirante.png)

### 3.2 Portal de Seguimiento y Subsanación (`/seguimiento`)

Ingresando a **Seguimiento de inscripción** desde la barra superior (o mediante el enlace enviado por correo):

1. **Consultar estado de inscripción:** ingrese su **Email o DNI** junto con el **Código de acceso** recibido por correo y haga clic en **Consultar legajo**.
   * Muestra el estado actual del legajo, estado documental (`INCOMPLETO`, `COMPLETO`, `VALIDADO`), documentos ya cargados (con descarga autenticada) y listado de documentos faltantes.
   * Si ya es estudiante matriculado, también muestra el detalle de sus seminarios cursados, asistencia y calificaciones.
2. **Subir o reemplazar documentación:** seleccione el tipo de documento, adjunte el PDF y envíelo para actualizar su legajo.
3. **Confirmar corrección de legajo observado:** si coordinación marcó el legajo como `Observado`, el aspirante recibe un **código de corrección de un solo uso válido por 72 horas**. Tras subir/reemplazar los PDFs solicitados, ingrese ese código en la sección inferior y pulse **Confirmar corrección** para devolver el legajo al estado `Pendiente` y habilitar una nueva revisión.

![Portal de Seguimiento y Subsanación para el Aspirante](manual/capturas/02-seguimiento-aspirante.png)

---

## 4. Flujo de Coordinación — Legajos y Cohortes (Módulo Core)

Al iniciar sesión como `COORDINADOR` o `ADMIN`, el menú lateral izquierdo da acceso a las cuatro áreas de gestión. La vista inicial es **Gestión de Legajos** (`/coordinador/legajos`).

![Gestión de Legajos — Panel de Coordinación](manual/capturas/04-coordinador-legajos.png)

### 4.1 Búsqueda, filtros y exportación

* **Buscador:** permite buscar por **DNI exacto** (7–8 dígitos) o por **Apellido** (a partir de 3 caracteres).
* **Filtros combinables:** `Estado`, `Cohorte`, `Carrera` y `Beca`.
* **Exportar Excel:** descarga un archivo `.xlsx` con los legajos filtrados (incluyendo columna `Fecha de inscripción` y hoja `Metadatos` con fecha y criterios aplicados).
* **Detalle de legajo:** haciendo clic en **Detalle** se abre la ficha completa del aspirante/estudiante con todos los PDFs adjuntos disponibles para **descarga autenticada** (nunca expuestos por URL pública).

### 4.2 Gestión de cohortes

Desde el botón **Gestionar Cohortes e Inscripción** (arriba a la derecha):
* Crear nuevas cohortes indicando año, nombre, fecha de inicio y estado inicial de inscripción.
* Abrir o cerrar el período de inscripción de cada cohorte.
* Definir la **fecha de próxima apertura** para informar automáticamente a los aspirantes cuando no haya cohortes abiertas.

### 4.3 Workflow de estados del legajo

Desde el selector **Cambiar estado...** de cada fila, coordinación ejecuta las transiciones habilitadas según el estado actual:

| Estado actual | Acciones disponibles | Resultado / Efecto automático |
|---|---|---|
| `Pendiente` | **Pasar a En Revisión** (`REVISAR`) | Marca el legajo bajo evaluación de coordinación |
| `En Revisión` | **Aprobar legajo** (`APROBAR`) | Pasa a `Completado`, genera el número de legajo (`AA-001-NNN`) y envía email de aprobación (reserva válida por 30 días) |
| `En Revisión` | **Observar legajo** (`OBSERVAR`) | Solicita motivo obligatorio, pasa a `Observado` y envía email con código de corrección de 72 hs |
| `En Revisión` | **Rechazar legajo** (`RECHAZAR`) | Pasa a `Rechazado` |
| `Completado` | **Matricular (Activo)** (`MATRICULAR`) | Pasa a `Activo`, habilitando la cursada de seminarios y el seguimiento de graduación |
| `Activo` / `En Riesgo` | **Graduar** (`GRADUAR`) | Pasa a `Graduado` y registra el evento de auditoría utilizado para el cálculo de tiempo promedio de graduación |
| `Activo` / `En Riesgo` | **Dar de baja** (`DAR_DE_BAJA`) | Pasa a `Baja` |

> Si un legajo permanece en `Completado` durante más de **30 días** sin matricularse, la tarea diaria automática lo pasa a estado `Vencido` y notifica por correo a los coordinadores activos.

---

## 5. Módulo B — Gestión Docente y Seminarios

### 5.1 Administración de seminarios por Coordinación (`/coordinador/gestion-docente`)

Desde **Gestión Docente** en el menú lateral, el coordinador administra los seminarios dictados en cada cohorte:

1. **Crear seminario (`+ Nuevo Seminario`):** cargue cohorte, nombre del seminario, fecha de fin de cuatrimestre, nombre y email del docente, carrera (opcional) y si es **obligatorio** en el plan de la carrera.
2. **Clasificación en el plan y fecha límite de notas:** para el seminario seleccionado se puede actualizar la carrera/obligatoriedad (**Actualizar Plan**) y definir la **Fecha límite de notas** (**Guardar Límite**). Cuando falten **≤ 48 horas** para esa fecha con notas pendientes, el sistema envía recordatorios automáticos al docente.
3. **Inscribir estudiantes activos:** en el panel derecho se listan los estudiantes `Activo` de la cohorte para inscribirlos por lote al seminario.
4. **Generar enlace docente:** el botón **Generar enlace y abrir planilla** crea un enlace temporal con token opaco exclusivo para ese seminario (con expiración automática al fin del cuatrimestre, o futura de 7 días si se trata de un seminario histórico) listo para copiar y compartir con el docente.

![Gestión Docente y Seminarios — Vista de Coordinación](manual/capturas/05-coordinador-gestion-docente.png)

### 5.2 Portal Docente (`/docente/seminarios/:id`)

El docente accede directamente abriendo el enlace recibido (`/docente/seminarios/{id}#token={token}`), sin necesidad de usuario ni contraseña (el token solo otorga permisos sobre ese seminario específico — BR-007). Si abre la URL sin el fragmento `#token=...`, la pantalla ofrece un campo para pegarlo manualmente.

Dentro de la planilla del seminario el docente puede:
* **Registrar clases (`+ Registrar clase`):** agrega una nueva columna de fecha a la planilla (también es posible editar fechas existentes).
* **Marcar asistencia:** tildar o destildar la presencia de cada estudiante en cada clase. El sistema recalcula automáticamente el **% de asistencia** (excluyendo clases con fecha futura).
* **Cargar calificaciones (manual o masiva):**
  * **Manual:** ingresar una nota entre `1.0` y `10.0` y hacer clic en **Guardar**.
  * **Masiva (`Importar notas (.xlsx)`):** subir una planilla Excel para actualizar notas en bloque.
* **Condición automática:** el sistema determina automáticamente la condición académica de cada estudiante (`Aprobado`, `Desaprobado`, `Libre` o `En curso`) según la nota y el porcentaje mínimo de asistencia.
* **Exportar Excel:** descarga la planilla completa del seminario con asistencia, notas, condición y hoja `Metadatos`.

![Portal Docente — Planilla de Seminario](manual/capturas/06-portal-docente.png)

---

## 6. Módulo C — Seguimiento de Graduación y Portal CPR

### 6.1 Seguimiento de Graduación y Alertas de Riesgo (`/coordinador/graduacion`)

Desde **Seguimiento de Graduación** en el menú lateral, coordinación supervisa el avance hacia la graduación de los estudiantes activos:

1. **Planes de seminarios por cohorte:** seleccione una cohorte y una carrera (`Especialización`, `Maestría` o `Doctorado`) y haga clic en **Confirmar Plan** para habilitar el cálculo de semáforos basado en los seminarios obligatorios de esa cohorte.
2. **Coordinadores asignados por carrera (Destinatarios de Alertas):** asigne uno o más coordinadores por carrera (o cree un nuevo usuario coordinador desde `+ Nuevo Coordinador`) que recibirán por correo las alertas de riesgo académico.
3. **Recalcular semáforos y enviar alertas:** el botón superior ejecuta inmediatamente el motor de cálculo (que también corre automáticamente todos los días a las 02:00 hs) evaluando el plazo transcurrido de la carrera, seminarios obligatorios adeudados, aprobación de Trabajo Final por CPR y días sin avance:
   * 🟢 **VERDE:** cursada y avances al día (también puede asignarse manualmente desde la consulta individual dejando constancia).
   * 🟡 **AMARILLO:** superó umbral intermedio de plazo sin TFI/director o con demora de avance.
   * 🔴 **ROJO:** superó umbral crítico de plazo con seminarios obligatorios adeudados o sin aprobación de CPR.
4. **Alertas de Riesgo Académico (Semáforo Rojo):** lista todos los estudiantes en rojo con seminarios adeudados, días sin avance, días en rojo, motivo detallado, botón **Ver semáforo** y botón **Exportar Excel**.
5. **Consultar estudiante activo:** selector inferior para inspeccionar el semáforo y los trabajos finales registrados para un estudiante puntual.

![Seguimiento de Graduación y Alertas de Riesgo — Vista de Coordinación](manual/capturas/07-coordinador-graduacion.png)

### 6.2 Portal CPR — Trabajos Finales y Avances (`/cpr/trabajos-finales`)

Exclusivo para usuarios con rol **`CPR`** (Comisión de Posgrado Regional, regla BR-004; los intentos de acceso no autorizados quedan registrados en auditoría).

1. **Seleccionar estudiante:** elija un estudiante `Activo` o `Graduado` desde el desplegable **Seleccionar Estudiante Activo / Graduado** o búsquelo ingresando su número en **DNI del estudiante** y presionando **Buscar Trabajos**.
2. **Registrar o editar Trabajo Final:** complete tipo (`TFI`, `Maestría` o `Doctorado`), fecha de aprobación CPR, título, director/a, email del director/a, codirector/a (opcional) y número de resolución, y pulse **Registrar Trabajo Final**. Los trabajos cargados aparecen debajo con la opción **Editar**.
3. **Registrar Avance de Tesis:** seleccione la carrera, fecha y descripción del avance, y haga clic en **Registrar Avance**. El historial de avances del legajo se actualiza inmediatamente debajo e impacta en el cálculo de días sin avance del semáforo de graduación.

![Gestión CPR — Trabajos Finales y Avances de Tesis](manual/capturas/08-cpr-trabajos-finales.png)

---

## 7. Módulo D — Panel de Conducción y Reportes

Desde **Panel de Conducción** (`/coordinador/panel`), coordinación y dirección visualizan métricas consolidadas filtrables por **Cohorte** y **Carrera**:

* **5 KPIs globales:** `Total Inscriptos`, `Tasa de Retención`, `Prom. Graduación` (en días), `En Riesgo (Rojo)` y `Desgranamiento`.
* **Gráfico evolutivo:** curva de inscriptos por cohorte (Chart.js).
* **Tabla de desglose por cohorte:** cantidad de inscriptos, activos, graduados, retención y desgranamiento por cada cohorte.
* **Exportar:** descarga el reporte consolidado en formato Excel (`.xlsx`) respetando los filtros aplicados.

![Panel de Conducción — Estadísticas y Reportes Académicos](manual/capturas/09-panel-conduccion.png)

*(Sección abierta a ampliación de detalles técnicos de reportes y endpoints de MOD-D en coordinación con el responsable del módulo).*

---

## 8. Notificaciones por correo y tareas automáticas

Los correos del sistema pueden entregarse a **casillas reales** configurando credenciales SMTP en `.env` (STARTTLS en puerto `587` o SSL en puerto `465`), o inspeccionarse localmente en **MailHog** (`http://localhost:8025`) con la configuración por defecto de desarrollo:

| Evento / Tarea | Disparador | Destinatario | Contenido principal |
|---|---|---|---|
| **Recuperación de contraseña** | Solicitud en `/recuperar-contrasena` (solo cuentas activas) | Usuario interno (`COORDINADOR`/`CPR`/`ADMIN`) | Enlace directo a `/restablecer-contrasena` y código de un solo uso válido por 30 min |
| **Confirmación de preinscripción** | Envío de formulario `/inscripcion` | Aspirante | Enlace directo a `/seguimiento` y código corto de seguimiento |
| **Legajo observado** | Transición `OBSERVAR` por coordinación | Aspirante | Motivo de la observación y código de corrección válido 72 hs |
| **Legajo aprobado** | Transición `APROBAR` por coordinación | Aspirante | Número de legajo (`AA-001-NNN`) e instrucciones de matriculación |
| **Vencimiento de reservas (30 días)** | Tarea diaria automática (03:00 hs) | Coordinadores activos | Listado de legajos vencidos tras 30 días en `Completado` |
| **Recordatorios docentes** | Tarea diaria automática (08:00 hs) | Docentes de seminarios | Aviso de carga de notas pendientes (≤ 48 hs del límite) y falta de registro de asistencia (> 14 días) |
| **Alertas de riesgo académico** | Tarea diaria automática (02:00 hs) o recálculo manual | Coordinadores asignados por carrera | Estudiantes con semáforo en **ROJO** y motivo del riesgo |
