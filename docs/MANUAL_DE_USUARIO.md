# Manual de Usuario — Sistema de Posgrado UTN FRLP

> **Grupo 6 · Desarrollo de Software 2026 · UTN Facultad Regional La Plata**
>
> Este manual explica cómo **levantar, usar y probar** el sistema completo: el **Core** (inscripción y legajo) y los módulos **B** (carga académica), **C** (seguimiento de graduación) y **D** (estadísticas).

---

## Índice

1. [Qué es el sistema y cómo se organiza](#1-qué-es-el-sistema-y-cómo-se-organiza)
2. [Puesta en marcha: levantar y bajar el sistema](#2-puesta-en-marcha-levantar-y-bajar-el-sistema)
3. [Cuentas y accesos](#3-cuentas-y-accesos)
4. [El correo simulado (MailHog)](#4-el-correo-simulado-mailhog)
5. [Recorrido completo paso a paso (de aspirante a graduado)](#5-recorrido-completo-paso-a-paso-de-aspirante-a-graduado)
6. [Referencia de pantallas, menús y botones](#6-referencia-de-pantallas-menús-y-botones)
7. [Core: inscripción, legajo y workflow](#7-core-inscripción-legajo-y-workflow)
8. [Módulo B: carga académica](#8-módulo-b-carga-académica)
9. [Módulo C: seguimiento de graduación](#9-módulo-c-seguimiento-de-graduación)
10. [Módulo D: estadísticas y reportes](#10-módulo-d-estadísticas-y-reportes)
11. [Tests automáticos](#11-tests-automáticos)
12. [Solución de problemas](#12-solución-de-problemas)

---

## 1. Qué es el sistema y cómo se organiza

El **Sistema de Posgrado** reemplaza el trabajo manual de la Secretaría de Posgrado (planillas Excel, carpetas físicas y correos) por una plataforma web que **sigue al estudiante desde que se inscribe hasta que se gradúa**.

### 1.1 Los cuatro módulos

| Módulo | Qué resuelve | Quién lo usa |
|---|---|---|
| **Core** — Inscripción y legajo | El aspirante completa un formulario de 4 pasos **sin crear cuenta**, adjunta sus PDFs, y la coordinación lo revisa, lo aprueba y lo matricula. | Aspirante, Coordinación, Dirección |
| **Módulo B** — Carga académica | Seminarios por carrera, inscripción de estudiantes a seminarios, notas finales y "Mi avance" del alumno. | Coordinación, Docente, Alumno |
| **Módulo C** — Seguimiento de graduación | Registro del TFI/Tesis (solo CPR), **semáforo de riesgo** (verde/amarillo/rojo), listado de estudiantes en riesgo y graduación automática. | CPR, Coordinación, Dirección |
| **Módulo D** — Estadísticas | Tablero con inscriptos, activos, graduados, bajas, en riesgo, retención, desgranamiento y tiempo de graduación, por cohorte y por tipo de carrera, con exportación a Excel. | Coordinación, Dirección |

### 1.2 La idea que une todo: un solo legajo

Hay **un legajo por estudiante y carrera**. El Core lo crea; el Módulo B le suma seminarios y notas; el Módulo C le suma el trabajo final y el semáforo; el Módulo D lo cuenta. Todos leen la misma tabla `legajos`, por eso los módulos se conectan sin duplicar datos.

```mermaid
flowchart LR
    A[Aspirante<br/>sin cuenta] -->|Wizard 4 pasos + PDFs| C1[CORE<br/>Legajo]
    C1 -->|Coordinación revisa,<br/>aprueba y matricula| ACT[Legajo ACTIVO]
    ACT -->|Se inscribe a seminarios<br/>Docente carga notas| B[MÓDULO B]
    B -->|Seminarios aprobados| C[MÓDULO C<br/>TFI/Tesis + Semáforo]
    C -->|TFI aprobado en CPR<br/>y sin deudas| G[GRADUADO]
    D[MÓDULO D<br/>Estadísticas] -.->|solo lee| C1
    D -.-> B
    D -.-> C
```

### 1.3 Los actores

| Actor | ¿Tiene usuario? | Cómo entra | Qué hace |
|---|---|---|---|
| **Aspirante / Alumno** | **No** | Con su **link personal** (`/tramite/<token>`) que recibe por email | Se inscribe, sube PDFs, consulta su trámite y, ya matriculado, su avance académico |
| **Coordinación** (cuenta *admin*) | Sí | Login | Opera todo: revisa legajos, abre/cierra inscripción, crea seminarios, fija VERDE manual |
| **Dirección de Posgrado** | Sí | Login | **Solo lectura**: ve todo, exporta, pero no cambia nada |
| **Docente** | Sí | Login | Ve **solo sus** seminarios y carga las notas finales |
| **CPR** (Comisión de Posgrado Regional) | Sí | Login | **Único** rol que registra o edita el TFI / Tesis |

### 1.4 Tecnología (para quien necesite saberlo)

| Pieza | Tecnología | Dirección local |
|---|---|---|
| Frontend (pantallas) | Expo / React Native Web, servido por nginx | http://localhost:8081 |
| Backend (reglas, permisos, API) | FastAPI (Python) con Clean Architecture | http://localhost:8000 |
| Documentación de la API | Swagger | http://localhost:8000/api/docs |
| Base de datos | PostgreSQL 16 | localhost:5432 |
| Correo de prueba | MailHog | http://localhost:8025 |

Todo se levanta con **un solo comando de Docker**.

---

## 2. Puesta en marcha: levantar y bajar el sistema

### 2.1 Requisitos previos

- **Git**.
- **Docker Desktop** instalado y **abierto** (esperá a que diga *Engine running*).
- Puertos libres en la computadora: **8081**, **8000**, **8025**, **1025** y **5432**.

### 2.2 Primera vez: clonar y levantar

Desde una terminal (PowerShell en Windows, Terminal en macOS/Linux):

```bash
# 1. Clonar el repositorio y entrar a la carpeta
git clone https://github.com/Bebedor22/postgrados_frlp.git
cd postgrados_frlp

# 2. Posicionarte en la rama que querés probar (por ejemplo main, o backend)
git checkout main

# 3. Crear tu archivo de configuración a partir del ejemplo
cp .env.example .env              # En PowerShell: Copy-Item .env.example .env

# 4. Levantar TODO: base de datos, backend, frontend y MailHog
docker compose up -d --build
```

> **Importante:** abrí el archivo `.env` y cambiá `JWT_SECRET` por un texto largo cualquiera (mínimo 32 caracteres). Podés generar uno con `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

La **primera vez tarda unos minutos**: descarga las imágenes, instala dependencias y compila el frontend. Al terminar, el backend **aplica solo las migraciones de la base y carga los datos de demostración** (si la base está vacía).

### 2.3 Verificar que quedó funcionando

```bash
docker compose ps
```

Tienen que aparecer **4 contenedores**:

| Contenedor | Qué es | Estado esperado |
|---|---|---|
| `postgrado-db` | Base de datos | *healthy* |
| `postgrado-backend` | API | *healthy* |
| `postgrado-frontend` | Pantallas | *running* |
| `postgrado-mailhog` | Correo de prueba | *running* |

Después abrí en el navegador:

| Qué | URL |
|---|---|
| **Aplicación** | http://localhost:8081 |
| Swagger (documentación de la API) | http://localhost:8000/api/docs |
| Estado del backend | http://localhost:8000/api/v1/health |
| Bandeja de correo simulado (MailHog) | http://localhost:8025 |

✅ **Criterio de éxito:** en http://localhost:8081 aparece la pantalla *"Inscripción a carreras de posgrado"*, y con `admin@fenix.test` / `Admin1234!` se entra al portal de conducción con los aspirantes de demostración.

### 2.4 Datos de demostración que se cargan solos

Con la base vacía, al arrancar se crean:

- **4 usuarios** de prueba (ver [sección 3](#3-cuentas-y-accesos)).
- **3 carreras**: Maestría en Ingeniería en Sistemas de Información (2 años), Especialización en Ingeniería Gerencial (1 año) y Doctorado en Ingeniería (4 años).
- **2 cohortes**: *Cohorte 2026* (inscripción **cerrada**) y *Cohorte 2027* (inscripción **abierta**).
- **7 seminarios** (todos asignados al docente `docente@fenix.test`).
- **16 aspirantes ficticios** en la Cohorte 2027, repartidos en todos los estados del workflow:

| Estado | Aspirantes de demo |
|---|---|
| Borrador | Vega (solo hizo el paso inicial) · Torres (completó hasta el paso 2) |
| Pendiente de revisión | Rodríguez · Gómez · Sosa · Herrera · Acosta |
| En revisión | Molina · Castro |
| Observado | Ríos · Ortiz |
| Aprobado (Completado) | Fernández |
| Activo | Medina · Romero |
| Graduado | Benítez |
| Rechazado | Silva |

Además, para que el semáforo y las estadísticas tengan datos:

- **Romero** (Maestría): 900 días de cursada y seminarios sin aprobar → semáforo **ROJO**.
- **Medina** (Especialización): 500 días de cursada y sin TFI → semáforo **AMARILLO**.
- **Benítez** (Doctorado): seminarios aprobados y tesis aprobada por el CPR → **GRADUADO**.

> Los datos de demo **no se vuelven a cargar** si la base ya tiene información: así nunca se pisa lo que hiciste durante una prueba.

### 2.5 Links personales de los aspirantes de demo

Los aspirantes no tienen usuario: entran con un link. Los links de **Ríos** (observado), **Torres** (a medio completar), **Romero** (semáforo rojo) y **Benítez** (graduado) se imprimen **una sola vez**, cuando se cargan los datos:

```bash
docker compose logs backend
```

Para filtrarlos más rápido:

```bash
docker compose logs backend | grep tramite                 # macOS / Linux
docker compose logs backend | Select-String tramite        # PowerShell
```

Cada link tiene la forma `http://localhost:8081/tramite/<token-largo>`.

### 2.6 Bajar el sistema y comandos del día a día

| Quiero… | Comando | ¿Qué pasa con los datos? |
|---|---|---|
| **Arrancar** todo (ya construido) | `docker compose up -d` | Se conservan |
| **Actualizar** después de un `git pull` | `docker compose up -d --build` | Se conservan |
| **Apagar** conservando todo | `docker compose down` | ✅ Se conservan (base y PDFs) |
| **Pausar** sin quitar los contenedores | `docker compose stop` | ✅ Se conservan |
| **Empezar de cero** (base limpia + demo nueva) | `docker compose down -v` y luego `docker compose up -d --build` | ⚠️ **Se borran la base y los PDFs** |
| Ver logs del backend en vivo | `docker compose logs -f backend` | — |
| Ver el estado de los contenedores | `docker compose ps` | — |
| Recompilar solo el frontend | `docker compose up -d --build frontend` | — |
| Recargar los datos de demo a mano | `docker compose exec backend python -m scripts.seed` | No duplica lo que ya existe |
| Entrar a la base con `psql` | `docker exec -it postgrado-db psql -U postgrado_user -d postgrado_dev` | — |

> 💡 **Antes de cada demostración o prueba completa**, empezá de cero con `docker compose down -v` + `docker compose up -d --build`: así los datos de demo están intactos.

### 2.7 Variables del archivo `.env` que conviene conocer

| Variable | Para qué sirve | Valor por defecto |
|---|---|---|
| `JWT_SECRET` | Firma de las sesiones. **Cambiarla.** | (de ejemplo) |
| `JWT_EXPIRACION_MINUTOS` | Duración de la sesión | `480` (8 horas) |
| `PUERTO_DB` | Puerto de Postgres en tu PC. Poné `5433` si ya tenés un Postgres instalado | `5432` |
| `DATOS_DEMO` | `si`: carga los datos de demo con la base vacía · `no`: base vacía | `si` |
| `EMAIL_MODO` | `smtp`: los mails llegan a MailHog · `simulado`: solo quedan en el log | `smtp` |
| `EMAIL_COORDINACION` | Casilla que recibe las alertas (riesgo rojo, reservas vencidas) | `coordinacion@posgrado.frlp.utn.edu.ar` |
| `MAX_FILE_SIZE_MB` | Tamaño máximo de cada PDF | `5` |

> ⚠️ Si arrancás con `DATOS_DEMO=no` **no se crean usuarios**. En ese caso creá los cuatro de prueba con:
> `docker compose exec backend python -m scripts.crear_usuarios_iniciales`
> y luego cargá carreras y cohortes desde Swagger (`POST /carreras`, `POST /cohortes`).

### 2.8 Desarrollar el frontend con recarga automática (opcional)

El contenedor sirve la versión **compilada**: no se actualiza solo al editar archivos. Para programar:

```bash
docker compose stop frontend      # libera el puerto 8081
cd apps/frontend
npm install                        # solo la primera vez
npx expo start --web
```

Al terminar, `docker compose up -d --build frontend` vuelve a compilar el contenedor con tus cambios. El **backend sí se recarga solo** al cambiar archivos de `apps/backend`.

---

## 3. Cuentas y accesos

### 3.1 Cuentas de prueba

Se crean solas junto con los datos de demo. **No usarlas en producción.**

| Rol | Email | Contraseña | Entra a | Pantalla de inicio |
|---|---|---|---|---|
| **Coordinación** (admin) | `admin@fenix.test` | `Admin1234!` | Portal de Conducción | `/conduccion` |
| **Dirección de Posgrado** | `direccion@fenix.test` | `Direccion1234!` | Portal de Conducción (solo lectura) | `/conduccion` |
| **Docente** | `docente@fenix.test` | `Docente1234!` | Portal Docente | `/docente/misCursos` |
| **CPR** | `cpr@fenix.test` | `Cpr1234!` | Portal CPR | `/cpr` |

> **El aspirante y el alumno NO tienen cuenta.** Su "credencial" es el **token secreto de su link personal** (`/tramite/<token>`), que llega por email al iniciar la inscripción. En la base solo se guarda el *hash* del token, igual que con las contraseñas.

### 3.2 Cómo iniciar y cerrar sesión

1. Abrí http://localhost:8081 y tocá **"Iniciar sesión (personal de posgrado)"** (o entrá directo a `/login`).
2. Completá **Email** y **Contraseña** y presioná **Ingresar**.
3. El sistema te lleva solo al portal que corresponde a tu rol.
4. Para salir, usá **"Cerrar sesión"** en la barra superior de cualquier portal.

Detalles de la pantalla de login:

| Elemento | Qué hace |
|---|---|
| Campos **Email** / **Contraseña** | Si falta alguno: *"Por favor, completá todos los campos."* Si son incorrectos, el backend responde con error de credenciales. |
| Botón **Ingresar** | Inicia sesión. Mientras trabaja muestra *"Ingresando..."*. |
| Selector **"Selecciona tu rol"** | Es **solo visual**: el rol real lo define la cuenta con la que entrás. No cambia nada. |
| **"¿Olvidaste tu contraseña?"** | Todavía no tiene función. |
| **"¿No tenés cuenta? Comenzar inscripción"** | Lleva al formulario público de inscripción. |

La sesión dura **8 horas**. Si vence, el sistema te manda de nuevo al login. Si un portal detecta que no estás logueado o que tu rol no corresponde, te redirige a `/login`.

### 3.3 Qué puede hacer cada rol

El rol viaja dentro del token del login y **cada endpoint lo controla en el backend**: si el rol no corresponde, responde **403** aunque alguien arme el pedido a mano. Un pedido sin sesión recibe **401**.

| Acción | Coord. | Dirección | Docente | CPR | Aspirante (link) |
|---|:-:|:-:|:-:|:-:|:-:|
| **CORE** | | | | | |
| Inscribirse, subir PDFs, ver su trámite | — | — | — | — | ✅ |
| Abrir / cerrar la inscripción de una cohorte | ✅ | — | — | — | — |
| Ver bandeja, legajos, PDFs y exportar a Excel | ✅ | ✅ | — | — | — |
| Revisar, observar, aprobar, rechazar, matricular, dar de baja, graduar | ✅ | — | — | — | — |
| **MÓDULO B** | | | | | |
| Crear seminarios e inscribir legajos | ✅ | — | — | — | — |
| Ver seminarios | ✅ | ✅ | ✅ (solo los suyos) | — | — |
| Cargar notas finales | ✅ | — | ✅ (solo los suyos) | — | — |
| Ver "Mi avance" | — | — | — | — | ✅ |
| **MÓDULO C** | | | | | |
| Registrar / editar TFI o Tesis | — | — | — | ✅ | — |
| Ver semáforo y estudiantes en riesgo | ✅ | ✅ | — | — | — |
| Fijar o restaurar VERDE manual | ✅ | — | — | — | — |
| **MÓDULO D** | | | | | |
| Ver estadísticas y exportar Excel | ✅ | ✅ | — | — | — |

> **Dirección supervisa pero no opera:** ve todo y no cambia nada. Los botones de acción directamente no se muestran (aparece *"Vista de solo lectura (Dirección de Posgrado)"*).

---

## 4. El correo simulado (MailHog)

### 4.1 Qué es y para qué sirve

El sistema envía emails reales en cada paso del trámite (link de seguimiento, observaciones, aprobación, etc.). En desarrollo **esos mails no salen a Internet**: se envían a **MailHog**, un servidor de correo falso que los **atrapa y los muestra** en una bandeja web. Así podés ver exactamente qué recibiría cada persona, sin necesidad de una casilla real.

- **Dónde se ven:** http://localhost:8025
- **Cómo funciona:** el backend manda el mail por SMTP al contenedor `mailhog` (puerto 1025). MailHog lo guarda y lo lista. **No lo entrega a nadie.**
- **Cuándo se envía:** siempre **después** de que los datos se guardaron en la base (nunca sale un mail de algo que no se grabó), y en segundo plano (el usuario no espera al servidor de correo).

### 4.2 Cómo usar MailHog

1. Abrí http://localhost:8025. Los mensajes aparecen ordenados del más nuevo al más viejo.
2. Hacé clic en un mensaje para leerlo. El campo **To** muestra el destinatario (el email que cargó el aspirante).
3. Para el trámite del aspirante, el mail clave es **"Tu inscripción al posgrado: link de seguimiento"**: contiene el link personal. **Copialo y pegalo en el navegador** para simular que el aspirante entra desde su casilla.
4. Si querés vaciar la bandeja, MailHog tiene un botón para borrar los mensajes.

> **Si MailHog está vacío:** revisá que en tu `.env` figure `EMAIL_MODO=smtp` (no `simulado`) y reiniciá con `docker compose up -d`. Los datos de demo cargados por el seed **no generan mails** (se crean sin notificaciones); solo los generan las acciones que hagas vos desde la aplicación.

### 4.3 Qué mails llegan y cuándo

| Cuándo ocurre | Asunto del mail | Para quién |
|---|---|---|
| El aspirante presiona **Comenzar** en el inicio | *Tu inscripción al posgrado: link de seguimiento* | Aspirante |
| El aspirante presiona **Enviar Inscripción** | *Recibimos tu inscripción* | Aspirante |
| La coordinación **Observa** el legajo | *Tu inscripción tiene observaciones* (incluye el texto escrito por la coordinación) | Aspirante |
| La coordinación **Aprueba** | *Tu inscripción fue aprobada* (con el N° de legajo y la fecha límite de reserva) | Aspirante |
| La coordinación **Rechaza** | *Resultado de tu inscripción* (con el motivo) | Aspirante |
| La coordinación **Matricula** | *¡Bienvenido/a al posgrado!* | Alumno |
| Se **gradúa** (a mano o automático) | *¡Felicitaciones por tu graduación!* | Alumno |
| La coordinación da de **Baja** | *Baja de tu legajo* (con el motivo) | Alumno |
| Pasan **30 días** sin matricularse (automático, 3:00) | *Venció la reserva de tu vacante* | Aspirante |
| Pasan **30 días** sin matricularse (automático, 3:00) | *Reservas de vacante vencidas: N* | Coordinación (`EMAIL_COORDINACION`) |
| Un legajo **pasa a ROJO** en el recálculo del semáforo | *Alerta de riesgo: <legajo> (<apellido, nombre>)* | Coordinación (`EMAIL_COORDINACION`) |

> Los avisos a la coordinación llegan a la casilla `coordinacion@posgrado.frlp.utn.edu.ar` (configurable). En MailHog los vas a ver igual, porque atrapa **todos** los mails.

---

## 5. Recorrido completo paso a paso (de aspirante a graduado)

Este es el **recorrido típico** que cubre los cuatro módulos. Está armado para que lo ejecutes tal cual, sin datos previos: creamos un aspirante nuevo y lo llevamos hasta graduarlo.

> 💡 **Consejo:** para el camino más corto elegí la **Especialización en Ingeniería Gerencial**: tiene **un solo seminario obligatorio** (`GPR-001`). Con la Maestría o el Doctorado hay que aprobar más seminarios antes de graduar.

### 5.0 Preparación

1. Levantá el sistema con base limpia: `docker compose down -v` y `docker compose up -d --build`.
2. Dejá abiertas **tres pestañas**: la aplicación (http://localhost:8081), MailHog (http://localhost:8025) y Swagger (http://localhost:8000/api/docs).
3. Preparate para usar **dos navegadores/ventanas separados**: una **normal** para el personal (coordinación, docente, CPR) y una de **incógnito** para el aspirante. Así la sesión del personal no se mezcla con el trámite del aspirante (el navegador recuerda el link del aspirante).

```mermaid
sequenceDiagram
    autonumber
    participant A as Aspirante (incógnito)
    participant M as MailHog
    participant C as Coordinación
    participant D as Docente
    participant S as Swagger
    participant P as CPR
    A->>A: Etapa 1 · Completa el wizard y sube 5 PDFs
    A->>M: Envía inscripción (mail de link y de recepción)
    C->>C: Etapa 2 · Tomar para revisión
    C->>A: Observar (opcional, llega por mail)
    A->>C: Corrige y reenvía
    C->>C: Aprobar (N° de legajo) → Matricular (ACTIVO)
    C->>S: Etapa 3 · Inscribir al alumno en el seminario
    D->>D: Carga la nota final (≥ 4 aprueba)
    P->>P: Etapa 4 · Registra el TFI con fecha de aprobación CPR
    P-->>A: Graduación automática (mail de felicitaciones)
    A->>A: Etapa 5 · Ve "Mi avance" · Dirección ve las estadísticas
```

---

### Etapa 1 — El aspirante se inscribe (Core)

**Quién:** el aspirante, desde la ventana de **incógnito**. No necesita cuenta.

1. Entrá a http://localhost:8081 y presioná **"Comenzar inscripción"**.
2. **Pantalla inicial** (*Comenzar inscripción*):
   - Elegí la **carrera** (por ejemplo *Especialización en Ingeniería Gerencial*). Si hay una sola cohorte abierta se elige sola.
   - Elegí el **tipo de documento** (DNI o Pasaporte) y escribí el número. DNI: **7 u 8 números, sin puntos**. Para probar usá uno que no exista, por ejemplo `30111222`.
   - Completá **Nombre(s)**, **Apellido(s)** y **Email**. Usá un email cualquiera (por ejemplo `prueba@mail.com`): el mail llega a MailHog, no a esa casilla.
   - Presioná **"Comenzar ›"**.
3. Al instante, en **MailHog** aparece el mail *"Tu inscripción al posgrado: link de seguimiento"*. Ese link es la llave del trámite.
4. **Paso 1 de 4 — Datos Personales:** Nacionalidad, **Fecha de nacimiento** (formato `DD/MM/AAAA`; mientras escribís se agregan las barras), Género (opcional). Nombre, apellido y documento ya vienen cargados (el documento no se edita). → **"Siguiente ›"**.
5. **Paso 2 de 4 — Contacto y Residencia:** Teléfono celular, Correo electrónico, País, Provincia, Localidad, Calle, Número, Código postal. Opcionales: teléfono fijo, correo alternativo, piso/depto. → **"Siguiente ›"**.
6. **Paso 3 de 4 — Antecedentes y Motivaciones:** Título de grado, Institución, Año de graduación (4 dígitos), **¿Posee otro título de posgrado?** (si respondés *Sí*, hay que indicar cuál y se pedirá su copia en PDF), **¿Por qué desea realizar esta carrera?** (**mínimo 50 caracteres**, máximo 500; un contador te muestra cuántos llevás), ¿Trabaja en el área? y **¿Cómo conoció la oferta académica?**. → **"Siguiente ›"**.
7. **Paso 4 de 4 — Documentación y Archivos:**
   - Para cada documento presioná **"Seleccionar PDF"** y elegí un archivo. **Cualquier PDF sirve** para probar. Se sube apenas lo elegís.
   - Los **5 obligatorios** (marcados con `*`): Formulario de preinscripción firmado · Copia del DNI o pasaporte · Copia del título de grado · Partida de nacimiento · Constancia de CUIT/CUIL.
   - *(Opcional)* tildá **"Deseo solicitar una beca para esta carrera"** y elegí **30 %** o **100 %**: se agrega el documento "Formulario de beca firmado" como obligatorio.
8. Presioná **"Enviar Inscripción ✓"**. Si falta algo, aparece la lista de lo que falta (por paso y por documento). Si está todo, el trámite pasa a **"Enviada, pendiente de revisión"** y se abre la pantalla *Estado de tu inscripción*.
9. En MailHog llega *"Recibimos tu inscripción"*.

**Qué probar de paso (validaciones):**

| Probá… | Resultado esperado |
|---|---|
| Avanzar con un campo obligatorio vacío | No deja avanzar; el campo se marca en rojo con *"Este campo es obligatorio"* |
| Un DNI con letras o puntos | *"El DNI tiene 7 u 8 números, sin puntos"* |
| Motivación de menos de 50 caracteres | *"Escribí al menos 50 caracteres"* |
| Subir un archivo que **no** es PDF (por ejemplo un `.jpg` o un `.txt` renombrado a `.pdf`) | *"Solo se aceptan archivos en formato PDF"* |
| Subir un PDF de más de 5 MB | *"El archivo es demasiado grande. Máximo permitido: 5MB"* |
| Enviar sin los 5 documentos | Lista de faltantes y los documentos en rojo con *"Falta adjuntar este documento"* |
| Volver con **"‹ Anterior"** | Guarda lo escrito sin exigir los obligatorios |
| Cerrar el navegador a mitad y volver con el link | El formulario conserva lo ya guardado (se guarda paso a paso) |

---

### Etapa 2 — La coordinación revisa, aprueba y matricula (Core)

**Quién:** Coordinación (`admin@fenix.test`), en la ventana **normal**.

1. Entrá a `/login` con `admin@fenix.test` / `Admin1234!`. Llegás a **"Inscriptos y legajos"** (bandeja de la *Cohorte 2027*).
2. En el buscador escribí el apellido o el DNI del aspirante (`30111222`). La búsqueda se aplica sola 0,4 segundos después de dejar de escribir (hace falta al menos 2 caracteres). Hacé clic en la fila.
3. Se abre el **legajo**. Revisá los datos del formulario y, en la tarjeta **Documentación**, abrí un PDF con **"Ver"** (se abre en otra pestaña).
4. Presioná **"Tomar para revisión"** → el estado pasa a **En revisión**.
5. *(Camino opcional: observación)*
   1. Presioná **"Observar"**. Aparece un cuadro: *"¿Qué tiene que corregir el aspirante?"*.
   2. Escribí un comentario de **al menos 10 caracteres** (hay un contador) y presioná **"Enviar observación"**. El legajo queda **Observado**.
   3. En **MailHog** llega *"Tu inscripción tiene observaciones"* con el texto.
   4. **Volvé a la ventana del aspirante** y recargá su trámite: ve el recuadro naranja **"Observación de la coordinación"** y el botón **"Corregir y reenviar ›"**. Corrige lo pedido, llega al paso 4 y presiona **"Enviar Inscripción ✓"** otra vez.
   5. El legajo vuelve a **Pendiente**. En la coordinación, repetí **"Tomar para revisión"**.
6. Presioná **"Aprobar"**. Aparece el mensaje *"Legajo aprobado. Número de legajo asignado: 27-001-0NN"* (formato `AA-CCC-NNN`: año de la cohorte, número de cohorte, secuencial). El estado pasa a **Aprobada (Completado)** y la vacante queda **reservada 30 días**. En MailHog: *"Tu inscripción fue aprobada"*.
7. Presioná **"Matricular"** → *"El aspirante pasó a estudiante activo"*. Estado **Estudiante activo**. En MailHog: *"¡Bienvenido/a al posgrado!"*.

> Si en lugar de aprobar presionás **"Rechazar"** (solo desde *En revisión*) o **"Dar de baja"** (desde *Aprobado* o *Activo*), el sistema pide un motivo de al menos 10 caracteres y avisa por mail.

**Alternativa — exportar:** en la bandeja podés filtrar (por estado, carrera y beca) y presionar **"Exportar Excel"** para bajar el listado en `.xlsx`.

---

### Etapa 3 — El estudiante cursa: seminarios y notas (Módulo B)

Un legajo **ACTIVO** ya puede cursar. Hay tres pasos: *existir el seminario*, *inscribir al alumno* y *cargar la nota*.

#### 3.1 Ver o crear el seminario (Coordinación)

1. En el menú lateral entrá a **"Seminarios"**. Ya existen los de la demo (por ejemplo `GPR-001 · Gerencia de Proyectos`, obligatorio de la Especialización).
2. Si querés uno propio: **"+ Nuevo seminario"** → elegí la **Carrera**, completá **Nombre**, **Código** (se guarda en mayúsculas), **Horas cátedra**, el **Email del docente** y marcá o no **"Seminario obligatorio"** → **"Guardar"**.
   - ⚠️ El **email del docente** debe ser exactamente el de su cuenta (por ejemplo `docente@fenix.test`): es lo que permite que el docente **vea** ese seminario.

#### 3.2 Inscribir al alumno en el seminario

> ⚠️ **Hoy esta acción no tiene botón en la interfaz.** El backend la implementa y valida (solo legajos **ACTIVOS** y **de la misma carrera** del seminario); se ejecuta desde **Swagger**.

1. En la ventana de la coordinación, abrí el legajo del alumno y copiá su **id** desde la barra de direcciones: `.../conduccion/legajo/<ESTE-ES-EL-ID>`.
2. En Swagger (http://localhost:8000/api/docs) iniciá sesión: `POST /api/v1/auth/login` con `admin@fenix.test` / `Admin1234!`, copiá el `access_token` y presioná **Authorize**.
3. Con `GET /api/v1/seminarios/` copiá el `id` del seminario `GPR-001`.
4. Ejecutá `POST /api/v1/seminarios/{seminario_id}/estudiantes` con el cuerpo:
   ```json
   { "legajo_id": "<id-del-legajo>" }
   ```
   Respuesta esperada: **201** con estado `CURSANDO`.
5. Errores posibles: **422** si el legajo no está ACTIVO o el seminario es de otra carrera · **409** si ya estaba inscripto.

#### 3.3 El docente carga la nota final

1. En **otra ventana**, entrá con `docente@fenix.test` / `Docente1234!`. Llegás a **"Mis cursos"**.
2. En la tarjeta de `GPR-001` ves *"1 estudiantes · 0/1 notas cargadas"*. Presioná **"Gestionar >"**.
3. En la tabla, en la fila del alumno, escribí la **Nota final** (de **1 a 10**, con un decimal; por ejemplo `8`).
4. Presioná **"💾 Guardar notas finales"**. Aparece *"1 nota(s) guardada(s). El progreso y el semáforo ya están actualizados."* y el estado del alumno pasa a **APROBADO** (con nota **≥ 4** aprueba; con menos, **DESAPROBADO**).
5. Podés corregir una nota volviendo a guardar otro valor.

---

### Etapa 4 — El CPR registra el TFI y el alumno se gradúa (Módulo C)

**Quién:** CPR (`cpr@fenix.test`).

1. Entrá con `cpr@fenix.test` / `Cpr1234!`. Llegás a **"Gestión de Tesis y Trabajos Finales"**.
2. Buscá al alumno por apellido, nombre, documento o número de legajo. Solo aparecen legajos para cargar tesis (el CPR **no** ve la bandeja completa).
3. Presioná **"Registrar TFI ›"**.
4. Completá el formulario **"Datos del trabajo final"**:
   - **Tipo:** `TFI` o `TESIS`.
   - **Título** (mínimo 3 caracteres), **Director/a**, **Email del director/a**.
   - *(Opcional)* **Codirector/a** y **Número de resolución**.
   - **Fecha de aprobación CPR** en formato **`AAAA-MM-DD`** (por ejemplo `2026-11-20`).
5. Presioná **"Guardar trabajo final"**.
6. **Si el alumno está ACTIVO, tiene fecha CPR y no adeuda ningún seminario obligatorio, se gradúa solo.** En MailHog llega *"¡Felicitaciones por tu graduación!"*. Si falta algo (por ejemplo, un seminario sin aprobar), el trabajo queda guardado pero **no** se gradúa; se graduará apenas se cumpla la condición al volver a guardar.

**Condiciones para la graduación automática (todas juntas):**

| # | Condición |
|---|---|
| 1 | El legajo está **ACTIVO** |
| 2 | El TFI/Tesis tiene **fecha de aprobación CPR** |
| 3 | La carrera tiene **al menos un** seminario obligatorio |
| 4 | **No adeuda** seminarios obligatorios (todos aprobados) |

> La coordinación también puede graduar **a mano** con el botón **"Graduar"** en el legajo (solo si está ACTIVO).

---

### Etapa 5 — Resultados: el alumno, la coordinación y la Dirección

1. **El alumno:** en la ventana de incógnito abrí su link `/tramite/<token>`. Ahora el estado dice **"Graduado"** y aparece **"Ver mi avance académico ›"**. En **"Mi Avance"** ve sus seminarios, nota, semáforo, TFI y alertas.
2. **La coordinación:** en **"Semáforo"** y **"En riesgo"** revisa la situación de todos los estudiantes activos.
3. **La Dirección:** entrá con `direccion@fenix.test` / `Direccion1234!` → **"Estadísticas"**. Ahora hay **un graduado más** y el *tiempo promedio de graduación* se actualiza. Probá el filtro por tipo de carrera y **"Exportar Excel"**. Comprobá que **no hay botones de acción** en ninguna pantalla.

**Resumen del recorrido:**

| Etapa | Rol | Estado del legajo antes → después | Módulo |
|---|---|---|---|
| 1 | Aspirante | *(nuevo)* → Borrador → **Pendiente** | Core |
| 2 | Coordinación | Pendiente → En revisión → *(Observado → Pendiente)* → **Aprobado** → **Activo** | Core |
| 3 | Coordinación + Docente | Activo (se inscribe y aprueba el seminario) | B |
| 4 | CPR | Activo → **Graduado** | C |
| 5 | Dirección / Coordinación | Lectura y exportación | D |

---

## 6. Referencia de pantallas, menús y botones

### 6.1 Mapa de navegación

```mermaid
flowchart TD
    HOME["/ · Inicio"] --> WIZ["/wizard/inicio"]
    HOME --> LOGIN["/login"]
    HOME -->|si ya empezó en este navegador| TRAM
    WIZ --> S1["/wizard/step-1"] --> S2["/wizard/step-2"] --> S3["/wizard/step-3"] --> S4["/wizard/step-4"]
    S4 --> TRAM["/tramite/[token]"]
    TRAM -->|si es ACTIVO o GRADUADO| AV["/alumno/miAvance"]
    LOGIN -->|Coordinación / Dirección| COND["/conduccion · Bandeja"]
    LOGIN -->|Docente| DOC["/docente/misCursos"]
    LOGIN -->|CPR| CPR["/cpr"]
    COND --> LEG["/conduccion/legajo/[id]"]
    COND --> SEM["/conduccion/seminarios"]
    COND --> SF["/conduccion/semaforo"]
    COND --> RIE["/conduccion/en-riesgo"]
    COND --> EST["/conduccion/estadisticas"]
    DOC --> DSEM["/docente/seminario/[id]"]
    CPR --> TF["/cpr/trabajo-final/[legajoId]"]
```

> **Ventanas angostas:** cuando el ancho de la ventana es menor a ~860 px, el portal de conducción **oculta el menú lateral**. Si no ves el menú, agrandá la ventana del navegador (o navegá escribiendo la ruta).

---

### 6.2 Pantallas públicas (aspirante / alumno — sin login)

#### Inicio — `/`

| Botón | Qué hace |
|---|---|
| **Comenzar inscripción** | Abre el formulario inicial del wizard. |
| **Ver mi inscripción** | Aparece **solo si** en este navegador ya empezaste una inscripción: te lleva a tu trámite. |
| **Iniciar sesión (personal de posgrado)** | Va al login del personal. |

#### Comenzar inscripción — `/wizard/inicio`

Crea el legajo en estado **Borrador** y genera el link personal.

| Campo / botón | Detalle |
|---|---|
| **Carrera a inscribirse** * | Lista de carreras activas con su tipo y duración (ej.: *Maestría · 2 años*). |
| **Cohorte** | Solo se pregunta si hay más de una cohorte con inscripción abierta; si hay una sola, se muestra fija. |
| **Tipo de documento** | DNI o Pasaporte. |
| **Número de documento** * | DNI: 7 u 8 dígitos sin puntos · Pasaporte: 6 a 12 letras o números. |
| **Nombre(s)**, **Apellido(s)**, **Email** * | Obligatorios; el email debe tener formato válido. |
| **Comenzar ›** | Crea el trámite, envía el mail con el link y pasa al paso 1. |
| **Cancelar inscripción** | Vuelve al inicio (**no borra** lo ya guardado: el link sigue funcionando). |

Mensajes que pueden aparecer:

| Mensaje | Causa |
|---|---|
| **"Inscripción no disponible"** — *"En este momento no hay cohortes con la inscripción abierta."* | La coordinación cerró la inscripción de la cohorte (BR-009). |
| *"Ya existe una inscripción con ese documento a esta carrera en la cohorte"* | Ese documento ya se inscribió a la misma carrera en la misma cohorte. |
| *"Se permite inscribirse a 2 carreras como máximo por cohorte (BR-001)"* | Intento de inscribirse a una tercera carrera en la misma cohorte. |
| *"Revisá los campos marcados en rojo para poder continuar."* | Hay campos con error en el formulario. |

#### Wizard — pasos 1 a 4

Arriba hay un **indicador de 4 pasos**: *Datos Personales → Contacto y Residencia → Antecedentes y Motivaciones → Documentación y Archivos*. Los campos obligatorios llevan un asterisco rojo `*`. **Cada paso se guarda en el servidor** al avanzar o retroceder; si se corta la conexión, no se pierde lo escrito.

| Paso | Campos | Obligatorios |
|---|---|---|
| **1 · Datos Personales** | Nombre(s), Apellido(s), Documento (solo lectura), Nacionalidad, Fecha de nacimiento (`DD/MM/AAAA`), Género (Femenino / Masculino / No binario / Prefiero no decirlo), ¿Posee discapacidad? (*casilla informativa, no se guarda*) | Nombre, Apellido, Nacionalidad, Fecha de nacimiento (anterior a hoy) |
| **2 · Contacto y Residencia** | Teléfono celular, Teléfono fijo, Correo electrónico, Correo alternativo, País, Provincia, Localidad, Calle, Número, Piso/Depto, Código postal | Todos salvo teléfono fijo, correo alternativo y piso/depto |
| **3 · Antecedentes y Motivaciones** | Título de grado, Institución, Año de graduación, Carrera (solo lectura), ¿Otro título de posgrado? (Sí/No + título), Motivación (50–500 caracteres), ¿Trabaja en el área?, ¿Cómo conoció la oferta? (Sitio web de la facultad / Otros sitios web / Egresados de la UTN FRLP / Comentarios de colegas / Otros + detalle) | Título de grado, Institución, Año (1950 a hoy), Motivación (≥ 50 car.), Cómo conoció (y el detalle si elige *Otros*) |
| **4 · Documentación y Archivos** | Lista de documentos PDF, Solicitud de beca | Los 5 documentos base; Formulario de beca si pidió beca; Título de posgrado si declaró uno |

Botones del wizard:

| Botón | Qué hace |
|---|---|
| **Siguiente ›** | Valida el paso, lo guarda y avanza. |
| **‹ Anterior** | Guarda lo escrito (sin exigir obligatorios) y retrocede. |
| **Seleccionar PDF / Reemplazar** | Abre el selector de archivos; sube el PDF al instante. Subir otro del mismo tipo **reemplaza** el anterior. |
| **Ver** | Abre el PDF subido en otra pestaña. |
| **Quitar** | Elimina el PDF (solo mientras el trámite se puede editar). |
| **Deseo solicitar una beca…** | Activa la beca; hay que elegir **Beca parcial (30%)** o **Beca completa (100%)** y subir el *Formulario de beca firmado*. |
| **Enviar Inscripción ✓** | Controla que el formulario y los PDFs obligatorios estén completos y envía (Borrador → **Pendiente**). Si falta algo, lista qué. |
| **Cancelar inscripción** | Vuelve al inicio sin borrar nada. |

> La carga de archivos funciona desde el **navegador web**. En una versión nativa/móvil aparece el aviso *"La carga de archivos está disponible desde el navegador (versión web)"*.

**Documentos del legajo (RF-CORE-002):**

| Documento | ¿Obligatorio? |
|---|---|
| Formulario de preinscripción firmado | Sí |
| Copia del DNI o pasaporte | Sí |
| Copia del título de grado | Sí |
| Partida de nacimiento | Sí |
| Constancia de CUIT/CUIL | Sí |
| Título de posgrado | Solo si declaró otro título de posgrado |
| Formulario de beca firmado | Solo si solicita beca |

Reglas del archivo: **solo PDF**, hasta **5 MB**, no vacío. El sistema valida el **contenido real** (que empiece con la firma `%PDF-`), no la extensión. Cada archivo se guarda con un nombre interno aleatorio y con un **checksum SHA-256** que se verifica en cada descarga.

#### Estado de tu inscripción — `/tramite/<token>`

Es la pantalla del aspirante para seguir su trámite. Se entra **con el link personal** (queda recordado en ese navegador).

| Bloque | Qué muestra |
|---|---|
| **Estado** | Estado actual en color, apellido y nombre, y N° de legajo (provisorio hasta que se apruebe). |
| **Ver mi avance académico ›** | Solo si el estado es *Estudiante activo* o *Graduado*. |
| **Observación de la coordinación** | Recuadro naranja con el texto, si el legajo está *Observado*. |
| **Carga del formulario** | Barra de porcentaje y, si se puede editar, la lista **"Te falta completar"**. |
| **Documentación** | Los documentos presentados y faltantes (con **Ver**). |
| **Historial** | Cada cambio de estado con fecha, hora y comentario. |
| **Tu link de seguimiento** | El link personal, para guardarlo. |

| Botón | Qué hace |
|---|---|
| **Volver al inicio** | Va a `/`. |
| **Continuar inscripción ›** | Si el trámite está en *Borrador*: retoma en el primer paso incompleto. |
| **Corregir y reenviar ›** | Si está *Observado*: abre el wizard para corregir; luego **Enviar Inscripción ✓** lo devuelve a *Pendiente*. |

**Estados que ve el aspirante:**

| Estado interno | Texto en pantalla |
|---|---|
| BORRADOR | Borrador |
| PENDIENTE | Enviada, pendiente de revisión |
| EN_REVISION | En revisión |
| OBSERVADO | Observada: requiere correcciones |
| COMPLETADO | Aprobada |
| ACTIVO | Estudiante activo |
| RECHAZADO | Rechazada |
| VENCIDO | Reserva de vacante vencida |
| BAJA | Baja |
| GRADUADO | Graduado |

#### Mi Avance — `/alumno/miAvance`

Portal del alumno (barra lateral: **Mi Avance**; *Estado de trámite* e *Inscripción* figuran como "Próximamente"). Se identifica con el token del trámite guardado en el navegador; **no pide login**. Si no hay token muestra *"Para ver tu avance abrí el link de inscripción que te enviamos por email"*.

| Bloque | Qué muestra |
|---|---|
| **Cabecera** | N° de legajo, estado, "Seminarios obligatorios: X de Y aprobados", círculo del **semáforo** (Verde/Amarillo/Rojo) y **% de avance** de seminarios. |
| **Pestaña Resumen / Seminarios** | Tabla: Código, Seminario, Horas, Tipo (Obligatorio/Optativo), Nota y Estado (CURSANDO / APROBADO / DESAPROBADO). |
| **Pestaña TFI / Tesis** | Tipo, título, director y fecha de aprobación CPR (o *Pendiente*). |
| **Pestaña Alertas** | Avisos automáticos: semáforo distinto de verde, seminarios adeudados, trabajo final sin registrar. |

---

### 6.3 Portal de Conducción (Coordinación y Dirección)

**Barra superior:** *🎓 Sistema de Gestión de Posgrado* · nombre y rol del usuario (*Coordinación* o *Dirección de Posgrado*) · **Cerrar sesión**.

**Menú lateral — "Portal de Conducción / GESTIÓN ACADÉMICA":**

| Opción | Ruta | Módulo |
|---|---|---|
| 📋 **Inscriptos y legajos** | `/conduccion` | Core |
| 🕮 **Seminarios** | `/conduccion/seminarios` | B |
| 🚦 **Semáforo** | `/conduccion/semaforo` | C |
| ⚠️ **En riesgo** | `/conduccion/en-riesgo` | C |
| 📊 **Estadísticas** | `/conduccion/estadisticas` | D |

#### 6.3.1 Inscriptos y legajos (bandeja) — Core

| Elemento | Qué hace |
|---|---|
| **Tarjeta "Cohorte"** | Botones con cada cohorte (la abierta lleva "· abierta"); al elegir una se actualiza todo. Muestra *"Inscripción abierta/cerrada · N legajos en <cohorte>"*. |
| **Abrir inscripción / Cerrar inscripción** | **Solo Coordinación** (BR-009). Cierra o reabre la inscripción pública de esa cohorte. Con la inscripción cerrada nadie nuevo puede inscribirse. A la Dirección le muestra *"Solo la coordinación abre o cierra la inscripción"*. |
| **Tarjetas de resumen por estado** | Contadores: En carga, Pendientes, En revisión, Observados, Aprobados, Activos, Rechazados, Vencidos, Bajas. **Al tocar una, filtra la lista** (tocarla otra vez quita el filtro). |
| **Buscador** | Por apellido, nombre, documento, email o N° de legajo (mínimo 2 caracteres). |
| **Filtros** | *Estado* (Todos / cada estado) · *Carrera* (Todas / cada carrera) · *Beca* (Con y sin beca / Con beca / Sin beca). Se combinan. |
| **Exportar Excel** | Descarga `legajos_<cohorte>.xlsx` con **lo que está filtrado** (máximo 500 filas). Deshabilitado si no hay resultados. |
| **Listado** | Columnas Aspirante (apellido, nombre, email, N° legajo), Documento, Carrera, Estado y Beca (`30%`, `100%` o `—`). Paginado de **15 en 15** con *"N legajos · página X de Y"* y los botones **‹ Anterior** / **Siguiente ›**. Clic en una fila abre el legajo. |
| *Nota sobre graduados* | Los chips de estado no incluyen *Graduado*: para encontrar a un graduado usá el buscador (o mirá el conteo en **Estadísticas**). |

#### 6.3.2 Legajo — `/conduccion/legajo/<id>`

Botón **"‹ Volver a la lista"** arriba a la derecha.

**Tarjeta de estado y acciones** (la coordinación ve los botones que corresponden al estado; la Dirección ve *"Vista de solo lectura"*):

| Estado actual | Botones disponibles | Qué hacen |
|---|---|---|
| **Pendiente** | **Tomar para revisión** · **Observar** | Pasa a *En revisión* · pide comentario y pasa a *Observado* |
| **En revisión** | **Aprobar** · **Observar** · **Rechazar** | Asigna N° de legajo y reserva 30 días · pide comentario y pasa a *Observado* · pide motivo y pasa a *Rechazado* |
| **Aprobado (Completado)** | **Matricular** · **Dar de baja** | Pasa a *Activo* · pide motivo y pasa a *Baja* |
| **Activo** | **Graduar** · **Dar de baja** | Pasa a *Graduado* · pide motivo y pasa a *Baja* |
| Observado / Rechazado / Vencido / Baja / Graduado | *(ninguno)* | Observado espera la corrección del aspirante; los demás son estados finales |

- **Observar / Rechazar / Dar de baja** abren un cuadro de texto: el botón de confirmación (**Enviar observación**, **Confirmar rechazo**, **Confirmar baja**) se habilita con **al menos 10 caracteres**. También hay **Cancelar**.
- La tarjeta muestra el **% completo del formulario** y, si corresponde, *"Reserva de vacante hasta el dd/mm/aaaa"*.
- Si una acción no corresponde al estado, el backend responde con un error de transición (409) y el cambio no se guarda.

**Tarjeta "Seguimiento de graduación (Módulo C)"** (solo si el legajo es *Activo* o *Graduado*): semáforo con seminarios aprobados/obligatorios, días en ese color, botón **Fijar VERDE / Restaurar cálculo** (solo Coordinación) y los datos del **Trabajo Final / Tesis** (tipo, título, director, fecha CPR y resolución) o *"Sin trabajo final registrado (lo carga el CPR)"*.

**Tarjetas de datos:** Datos personales · Contacto y residencia · Antecedentes y motivaciones · Beca. A la derecha: **Documentación** (con *Ver* para abrir cada PDF y el aviso *"Faltan N documentos obligatorios"*) e **Historial** de estados con comentarios.

#### 6.3.3 Seminarios — Módulo B

| Elemento | Qué hace |
|---|---|
| **+ Nuevo seminario** (solo Coordinación) | Abre el formulario: carrera, Nombre, Código, Horas cátedra (32 por defecto), Email del docente (opcional), casilla *Seminario obligatorio*; **Guardar** lo crea (*"Seminario creado."*). Si el código ya existe, el sistema avisa que ya existe un seminario con ese código. |
| Filtros **Todas** / **Solo obligatorios** | Filtran el catálogo. |
| **Cada tarjeta** | `CÓDIGO · Nombre`, carrera, horas, *Obligatorio/Optativo*, **cantidad de inscriptos** y *"Docente: email / sin asignar"*. |

#### 6.3.4 Semáforo — Módulo C

| Elemento | Qué hace |
|---|---|
| **Contadores ROJO / AMARILLO / VERDE** | Cantidad de estudiantes activos en cada color. |
| **Filtros Todos / ROJO / AMARILLO / VERDE** | Filtran la lista. |
| **Cada fila** | `N° legajo · Apellido, Nombre` (clic abre el legajo), carrera, *X/Y obligatorios*, adeudados, *TFI registrado / sin TFI*, días en ese color y la **insignia** del semáforo. |
| **Fijar VERDE / Restaurar cálculo** (solo Coordinación) | Fija el color en VERDE a mano (el recálculo diario **no lo pisa**) o vuelve al cálculo automático. |

#### 6.3.5 En riesgo — Módulo C

Lista a los estudiantes en **ROJO**, **ordenados por criticidad** (más días en riesgo primero), con carrera, fecha de inscripción, *"Adeuda X de Y seminarios obligatorios · N días en ROJO"* y *con/sin fecha CPR*. Botones: **⬇ Exportar Excel** (`estudiantes-en-riesgo.xlsx`) y, solo para la Coordinación, **Fijar VERDE / Restaurar** por fila.

#### 6.3.6 Estadísticas — Módulo D

Ver el detalle completo en la [sección 10](#10-módulo-d-estadísticas-y-reportes).

---

### 6.4 Portal Docente

**Barra lateral — "Portal Docente":** *Gestión Académica*: 🕮 **Mis Cursos** · 📋 **Planilla de Carga** · 🔔 Notificaciones *(próximamente)* · *RRHH:* Recibos de Sueldo *(próximamente)*.

| Pantalla | Qué muestra y qué se hace |
|---|---|
| **Mis cursos** — `/docente/misCursos` | Una tarjeta por seminario **donde figura tu email**: nombre, código, carrera, horas, cantidad de estudiantes, *"X/Y notas cargadas"* (verde si están todas) y Obligatorio/Optativo. Botón **"Gestionar >"**. Si no tenés seminarios: *"No tenés seminarios asignados. Conducción debe asignarte uno al crear el seminario."* |
| **Seminario** — `/docente/seminario/<id>` | Tabla de inscriptos: **Legajo, Apellido y nombre, Email, Estado, Nota final** (campo numérico de 1 a 10, paso 0,1). Botón **"💾 Guardar notas finales"**. Guarda **en lote**: si una nota es inválida, **no se guarda ninguna**. Leyenda: *"Nota ≥ 4 aprueba el seminario."* Enlace **"← Volver a mis cursos"**. |
| **Planilla de Carga** — `/docente/planilla` | **Maqueta con datos de ejemplo**, sin conexión al backend (la asistencia quedó fuera del alcance acordado). |

Reglas: un docente **solo ve y gestiona** los seminarios con su email (BR-007); si intenta abrir uno ajeno, recibe **403** (*"Solo el docente asignado a este seminario puede gestionarlo"*).

---

### 6.5 Portal CPR

**Barra superior:** *Sistema de Gestión de Posgrado* · *<nombre> · Comisión de Posgrado Regional* · **Cerrar sesión**. **Barra lateral — "Portal CPR":** 📄 **Gestión de Tesis**.

| Pantalla | Qué muestra y qué se hace |
|---|---|
| **Gestión de Tesis y Trabajos Finales** — `/cpr` | Buscador (apellido, nombre, documento o N° de legajo). Cada resultado: nombre, N° de legajo, carrera, estado y el botón **"Registrar TFI ›"** (si aún no tiene) o **"Editar TFI ›"**. |
| **Registrar / Editar TFI/Tesis** — `/cpr/trabajo-final/<legajoId>` | Formulario: **Tipo** (TFI o TESIS), **Título**, **Director/a**, **Email del director/a**, **Codirector/a** (opcional), **Fecha de aprobación CPR** (`AAAA-MM-DD`), **Número de resolución**. Casilla **"Quitar la fecha de aprobación CPR"** (solo al editar, si ya tenía fecha). Botón **"Guardar trabajo final"** y enlace **"‹ Volver"**. |

Reglas (BR-004): **solo el CPR** crea o modifica el trabajo final, y **solo para legajos ACTIVOS** (si no, error 422: *"No se puede registrar el trabajo final: el legajo está X y debe estar ACTIVO."*). Cada legajo tiene **un único** trabajo final (para cambiarlo se edita).

---

### 6.6 Resumen: qué ve cada rol

| Pantalla | Aspirante/Alumno | Coordinación | Dirección | Docente | CPR |
|---|:-:|:-:|:-:|:-:|:-:|
| Inicio, wizard, trámite | ✅ | — | — | — | — |
| Mi Avance | ✅ | — | — | — | — |
| Bandeja y legajos | — | ✅ (opera) | ✅ (lee) | — | — |
| Seminarios (conducción) | — | ✅ (crea) | ✅ (lee) | — | — |
| Semáforo / En riesgo | — | ✅ (opera) | ✅ (lee) | — | — |
| Estadísticas | — | ✅ | ✅ | — | — |
| Mis cursos / notas | — | — | — | ✅ | — |
| Gestión de Tesis | — | — | — | — | ✅ |

---

## 7. Core: inscripción, legajo y workflow

El **Core** lleva al aspirante de *"quiero inscribirme"* a *"estudiante activo"*. Incluye: formulario de 4 pasos con guardado automático, gestión de documentos PDF, bandeja de la coordinación, workflow de estados, emails y vencimiento automático de reservas.

### 7.1 El workflow del legajo (máquina de estados)

```mermaid
stateDiagram-v2
    [*] --> BORRADOR: Comenzar inscripción
    BORRADOR --> PENDIENTE: Aspirante envía
    PENDIENTE --> EN_REVISION: Tomar para revisión
    PENDIENTE --> OBSERVADO: Observar
    EN_REVISION --> OBSERVADO: Observar
    EN_REVISION --> COMPLETADO: Aprobar
    EN_REVISION --> RECHAZADO: Rechazar
    OBSERVADO --> PENDIENTE: Aspirante corrige y reenvía
    COMPLETADO --> ACTIVO: Matricular
    COMPLETADO --> VENCIDO: 30 días sin matricular (automático)
    COMPLETADO --> BAJA: Dar de baja
    ACTIVO --> GRADUADO: Graduar (manual o automático)
    ACTIVO --> BAJA: Dar de baja
    RECHAZADO --> [*]
    VENCIDO --> [*]
    BAJA --> [*]
    GRADUADO --> [*]
```

Está programado como una tabla de transiciones permitidas: **cualquier salto que no figure responde 409** y no se guarda nada. Los estados **Rechazado, Vencido, Baja y Graduado son finales** (no tienen salida).

| Estado | Significado | Quién lo provoca | Botón / evento |
|---|---|---|---|
| **BORRADOR** | Formulario en carga | Aspirante | "Comenzar ›" |
| **PENDIENTE** | Enviada, esperando revisión | Aspirante | "Enviar Inscripción ✓" |
| **EN_REVISION** | La coordinación la tomó | Coordinación | "Tomar para revisión" |
| **OBSERVADO** | Hay que corregir algo | Coordinación | "Observar" (comentario ≥ 10 car.) |
| **COMPLETADO** (Aprobada) | Aprobada, vacante reservada 30 días, ya tiene N° de legajo | Coordinación | "Aprobar" |
| **ACTIVO** | Estudiante matriculado | Coordinación | "Matricular" |
| **RECHAZADO** | No aceptada | Coordinación | "Rechazar" (motivo ≥ 10 car.) |
| **VENCIDO** | No se matriculó en 30 días | Automático (3:00) | — |
| **BAJA** | Abandono / baja | Coordinación | "Dar de baja" (motivo ≥ 10 car.) |
| **GRADUADO** | Completó la carrera | Coordinación o automático (Módulo C) | "Graduar" / TFI aprobado |

### 7.2 Reglas de negocio del Core

| Regla | Qué dice | Dónde se nota |
|---|---|---|
| **BR-001** | Máximo **2 carreras por persona en la misma cohorte** | Al intentar una tercera, el wizard rechaza con error 409 |
| **BR-005** | La reserva de vacante vence a los **30 días** de "Aprobada" | El paso a **VENCIDO** es automático (todos los días a las 3:00 y al arrancar el backend), con aviso por mail al aspirante y a la coordinación. También se puede forzar con `POST /legajos/vencer-reservas` desde Swagger |
| **BR-006** | Conservar documentos 5 años | El aspirante solo puede **quitar** PDFs mientras edita (Borrador u Observado); nada los purga; se verifica el checksum en cada descarga |
| **BR-009** | Solo la coordinación abre o cierra la inscripción | Botón **Abrir/Cerrar inscripción** de la bandeja. Con la inscripción cerrada, el wizard muestra *"Inscripción no disponible"* |

### 7.3 Número de legajo

Mientras el trámite se evalúa, el legajo tiene un **número provisorio** (`P-XXXXXXXX`). El **definitivo se asigna al aprobar** con el formato del SRS **`AA-CCC-NNN`** (ejemplo: `27-001-005` → año 2027, cohorte 001, estudiante 005). Se numera recién al aprobar para que no queden huecos por borradores o rechazados.

### 7.4 Auditoría

Cada cambio de estado deja una fila en el **historial** (quién, cuándo, estado anterior y nuevo, comentario). El aspirante lo ve en su trámite y la coordinación en el legajo.

### 7.5 Tareas automáticas

| Hora | Tarea |
|---|---|
| Al arrancar el backend | Recalcula semáforos y vence reservas |
| **2:00** (todos los días) | Recalcula el semáforo de todos los legajos ACTIVOS (Módulo C) |
| **3:00** (todos los días) | Vence las reservas de más de 30 días (BR-005) |

---

## 8. Módulo B: carga académica

Es un **alcance mínimo acordado** (ADR-006): seminarios + nota final, que es lo que necesitan el semáforo y las estadísticas. **No incluye planilla de asistencia** (la pantalla *Planilla de Carga* del docente es una maqueta).

### 8.1 Qué incluye

| Función | Quién | Dónde |
|---|---|---|
| Catálogo de seminarios por carrera (obligatorios u optativos) | Coordinación crea · Dirección y Docente consultan | Conducción → **Seminarios** |
| Inscripción de un legajo a un seminario | Coordinación | **Solo por Swagger** (no hay botón en la app) |
| Nota final por estudiante | Docente (y Coordinación) | Docente → **Mis cursos → Gestionar** |
| "Mi avance" del alumno | Alumno | `/alumno/miAvance` |

### 8.2 Reglas

| Regla | Detalle |
|---|---|
| **Quién cursa** | Solo un legajo **ACTIVO** y **de la misma carrera** del seminario. Si no, el backend responde **422**. (Antes de una corrección, un aspirante *Pendiente* podía cursar y recibir notas: ya no.) |
| **Nota** (BR-003 parcial) | De **1 a 10**, con **un decimal**. **≥ 4 → APROBADO**; **< 4 → DESAPROBADO**. La regla de asistencia (≥ 75 %) **no se aplica**: quedó fuera de alcance. |
| **Docente** (BR-007) | Solo ve y carga notas de **sus** seminarios (los que tienen su email). El listado se filtra por el email del token aunque pida otro; abrir un seminario ajeno da **403**. |
| **Carga en lote** | Si una nota o un legajo es inválido, **no se guarda ninguna** de las del lote. |
| **Progreso** | Obligatorios aprobados / obligatorios de la carrera; **adeudados = obligatorios − aprobados** (un obligatorio al que nunca se inscribió también cuenta como adeudado). |

---

## 9. Módulo C: seguimiento de graduación

Detecta a quien se atrasa y cierra la carrera.

### 9.1 TFI / Tesis (RF-GRAD-001, BR-004)

- **Solo el CPR** lo registra o edita, y **solo para legajos ACTIVOS**.
- Datos: tipo (**TFI** o **TESIS**), título, director (nombre y email), codirector, **fecha de aprobación CPR** y N° de resolución.
- Un legajo tiene **un solo** trabajo final.
- Al guardar con fecha CPR, el sistema evalúa la **graduación automática** (ver [sección 5, etapa 4](#etapa-4--el-cpr-registra-el-tfi-y-el-alumno-se-gradúa-módulo-c)).

### 9.2 El semáforo de riesgo (RF-GRAD-002)

Solo se calcula para legajos **ACTIVOS**. Se compara el **porcentaje del plazo transcurrido** (desde que se matriculó) con lo que el estudiante ya cumplió. Es una función pura y testeada.

| Carrera | Duración normativa | 🟡 AMARILLO si… | 🔴 ROJO si… |
|---|---|---|---|
| **Especialización** | 730 días | pasó más del **50 %** del plazo y **no registró el TFI** | pasó más del **75 %** y **adeuda** algún seminario obligatorio |
| **Maestría** | 1095 días | pasó más del **50 %** y **no tiene director** | pasó más del **80 %** y **adeuda** seminarios obligatorios |
| **Doctorado** | 1825 días | pasó más del **40 %** y **no tiene director** | pasó más del **70 %** y **no tiene fecha de aprobación CPR** |

Si no se cumple ninguna condición, el color es **VERDE**. Se evalúa primero el ROJO y después el AMARILLO.

**Ejemplos con los datos de demo:**

| Estudiante | Carrera | Cursada | Cálculo | Color |
|---|---|---|---|---|
| **Romero** | Maestría | 900 días | 900 / 1095 = **82 %** (> 80 %) y adeuda sus 2 seminarios obligatorios | 🔴 ROJO |
| **Medina** | Especialización | 500 días | 500 / 730 = **68 %** (> 50 %) y no tiene TFI | 🟡 AMARILLO |

**Cuándo se calcula y qué se muestra**

- Se **recalcula** al arrancar el backend y **todos los días a las 2:00**.
- El color **se guarda en la base de datos**. Las pantallas muestran siempre el valor guardado y nunca lo calculan solas: así todos ven el mismo color.
- Cuando un legajo **pasa a ROJO**, la coordinación recibe un **email de alerta**.

### 9.3 VERDE manual (BR-008)

La coordinación puede saber algo que el sistema no (por ejemplo, una prórroga). Con **Fijar VERDE** (en *Semáforo*, *En riesgo* o en el legajo) el color queda en VERDE y **el recálculo diario no lo pisa**. Con **Restaurar cálculo** vuelve al cálculo automático. Solo la **Coordinación** puede hacerlo; la Dirección únicamente observa.

### 9.4 Estudiantes en riesgo

Listado de los **ROJOS**, ordenados por criticidad (más días en riesgo primero), exportable a Excel (`estudiantes-en-riesgo.xlsx`).

### 9.5 Graduación

| Forma | Cómo |
|---|---|
| **Automática** | El CPR guarda el TFI con fecha de aprobación y se cumplen las 4 condiciones (ACTIVO, fecha CPR, ≥ 1 obligatorio en la carrera, 0 adeudados). Se envía el mail de felicitaciones. |
| **Manual** | Botón **"Graduar"** en el legajo (Coordinación), para un legajo ACTIVO. |

---

## 10. Módulo D: estadísticas y reportes

> **Resumen:** el Módulo D es **solo de lectura**: no cambia ningún dato, solo **mide**. Todos los números los calcula el **backend** (funciones puras y testeadas); la pantalla únicamente los muestra. Cubre RF-REP-001 (indicadores del tablero) y RF-REP-002 (exportación a Excel).

### 10.1 Cómo entrar y quién puede

- **Menú lateral → 📊 Estadísticas** (`/conduccion/estadisticas`).
- Pueden usarlo **Coordinación** y **Dirección**. Docente, CPR y aspirantes no tienen acceso (el backend responde **403**; sin sesión, **401**).
- Es la única pantalla del portal donde **ambos roles ven exactamente lo mismo**, incluido el botón de exportar.

### 10.2 Qué se ve en la pantalla (de arriba hacia abajo)

**Barra de título:** *"Estadísticas del posgrado"* y, a la derecha, el botón **Exportar Excel** (muestra *"Generando..."* mientras trabaja; queda deshabilitado hasta que carguen los datos).

**1) Filtro "Tipo de carrera":** botones **Todas · Especialización · Maestría · Doctorado**. Al elegir uno, **todo el tablero** (tarjetas, gráficos y tabla) se recalcula solo con ese tipo de carrera. Es el mismo filtro que se aplica al Excel.

**2) Primera fila de indicadores (5 tarjetas):**

| Tarjeta | Qué cuenta |
|---|---|
| **Inscriptos** | Cantidad **total de legajos** creados (en cualquier estado). |
| **Activos** | Legajos en estado **ACTIVO**. |
| **Graduados** | Legajos en estado **GRADUADO**. |
| **Bajas** | Legajos en **BAJA que antes se matricularon** (detalle: *"Se matricularon y abandonaron"*). |
| **En riesgo** | Legajos **ACTIVOS con semáforo ROJO**. La tarjeta es **clicable**: lleva a la pantalla *En riesgo* (*"Ver detalle →"*). |

**3) Segunda fila de indicadores (3 tarjetas):**

| Tarjeta | Fórmula | Texto bajo la cifra |
|---|---|---|
| **Retención** | (activos + graduados) / matriculados | *"(activos + graduados) / matriculados"* |
| **Desgranamiento** | bajas / matriculados | *"bajas / matriculados"* |
| **Tiempo promedio de graduación** | promedio de días entre la **fecha de inscripción** (envío del formulario) y la **fecha de graduación** | Muestra los días y los años aproximados; si no hay graduados, *"—"* y *"Todavía no hay graduados"* |

**4) "Comparativa de las últimas cohortes":** tres gráficos de barras verticales que comparan las **3 cohortes más recientes** (en orden cronológico): **Inscriptos**, **Retención** y **Desgranamiento** (estos dos en porcentaje, escala 0–100).

**5) Dos gráficos de barras horizontales:**
- **"Legajos por estado"**: una barra por cada estado que tenga al menos un legajo (En carga, Pendientes, En revisión, Observados, Aprobados, Activos, Graduados, Rechazados, Vencidos, Bajas), con el color de cada estado.
- **"Inscriptos por tipo de carrera"**: Especialización, Maestría y Doctorado.

**6) "Detalle por cohorte":** una fila por cohorte, **incluidas las que todavía no tienen inscriptos** (aparecen en cero). Columnas: **Cohorte · Inscriptos · Activos · Graduados · Bajas · En riesgo · Retención · Desgran.** (la columna *En riesgo* se pinta en rojo si es mayor que 0). En pantallas angostas la tabla se muestra como lista de texto.

### 10.3 Definiciones exactas de los indicadores

Estas son las reglas **tal como están programadas** (`analytics/domain/metricas.py`):

| Indicador | Definición |
|---|---|
| **Inscriptos** | Cantidad de **todos** los legajos de la cohorte (o del total), sin importar el estado: incluye borradores, rechazados, etc. |
| **Activos** | Legajos con estado `ACTIVO`. |
| **Graduados** | Legajos con estado `GRADUADO`. |
| **Bajas** | Legajos con estado `BAJA` **y** que alguna vez fueron `ACTIVO`. |
| **Matriculados** | `activos + graduados + bajas` (**quienes llegaron a ser estudiantes**). Es el denominador de retención y desgranamiento. |
| **En riesgo** | Legajos `ACTIVO` con semáforo `ROJO`. |
| **Retención %** | `(activos + graduados) / matriculados × 100`, con un decimal. Si no hay matriculados → 0 %. |
| **Desgranamiento %** | `bajas / matriculados × 100`, con un decimal. Si no hay matriculados → 0 %. |
| **Tiempo promedio de graduación** | Promedio de `fecha_graduacion − fecha_inscripcion` en **días**, solo de los `GRADUADO` que tienen ambas fechas. Sin graduados → sin dato. |

#### ¿Por qué "Bajas" solo cuenta a quien se matriculó?

Retención y desgranamiento miden **cuántos de los que empezaron a cursar siguen o abandonaron**. Un aspirante **rechazado**, **vencido** o dado de baja **antes de matricularse** nunca cursó, así que **no cuenta como abandono**. Para saber si alguien "se matriculó alguna vez" el sistema mira el **historial de estados**: si en algún momento pasó a `ACTIVO`, se matriculó (campo `fue_activo`).

> **Corrección histórica:** antes de este ajuste, los rechazados se contaban como abandonos y la demo mostraba un desgranamiento falso del 20 %. Ahora el cálculo solo usa a quien llegó a matricularse.

### 10.4 Los números de la demo (estado inicial, sin tocar nada)

Con la base recién cargada y **sin filtro**:

| Indicador | Valor | Por qué |
|---|---|---|
| Inscriptos | **16** | Los 16 aspirantes de la Cohorte 2027 (la Cohorte 2026 no tiene ninguno) |
| Activos | **2** | Medina y Romero |
| Graduados | **1** | Benítez |
| Bajas | **0** | Nadie se matriculó y abandonó |
| En riesgo | **1** | Romero (ROJO). Medina está AMARILLO y no cuenta |
| Retención | **100 %** | (2 + 1) / 3 matriculados |
| Desgranamiento | **0 %** | 0 / 3 |
| Tiempo promedio de graduación | **≈ 0 días** | El seed inscribe y gradúa a Benítez el mismo día; en uso real será mayor |

**Legajos por estado:** Pendientes 5 · En revisión 2 · Observados 2 · Aprobados 1 · Activos 2 · Graduados 1 · Rechazados 1 · En carga 2 (Torres y Vega).

**Inscriptos por tipo de carrera:** Maestría 7 · Especialización 5 · Doctorado 4.

**Con el filtro por tipo de carrera:**

| Filtro | Inscriptos | Activos | Graduados | En riesgo | Retención |
|---|:-:|:-:|:-:|:-:|:-:|
| **Maestría** | 7 | 1 (Romero) | 0 | 1 | 100 % |
| **Especialización** | 5 | 1 (Medina) | 0 | 0 | 100 % |
| **Doctorado** | 4 | 0 | 1 (Benítez) | 0 | 100 % |

### 10.5 Cómo probar el Módulo D (experimentos guiados)

Cada experimento cambia los datos; para volver al estado inicial usá `docker compose down -v` + `docker compose up -d --build`.

| # | Acción (con la cuenta indicada) | Dónde mirar | Resultado esperado |
|---|---|---|---|
| D-1 | Entrar con `direccion@fenix.test` → **Estadísticas** | Tarjetas y gráficos | Coinciden con la tabla 10.4 |
| D-2 | Elegir el filtro **Maestría** | Tarjetas | Inscriptos 7, Activos 1, En riesgo 1 |
| D-3 | Elegir **Doctorado** y volver a **Todas** | Tarjetas | Doctorado: Graduados 1; al volver, todo regresa a los totales |
| D-4 | **Exportar Excel** con filtro **Maestría** | Archivo `metricas_posgrado_maestria.xlsx` | Ver 10.6; la hoja *Metadatos* dice *"Tipo de carrera: Maestria"* |
| D-5 | Coordinación: dar de **Baja** a Romero (motivo ≥ 10 caracteres) → volver a Estadísticas | Bajas, Activos, Retención, Desgranamiento, En riesgo | Bajas **1**, Activos **1**, Retención **66,7 %**, Desgranamiento **33,3 %**, En riesgo **0** |
| D-6 | Coordinación: **Rechazar** a Molina (En revisión) | Desgranamiento | **No cambia**: un rechazado nunca se matriculó. Sí cambia *Legajos por estado* (Rechazados +1, En revisión −1) |
| D-7 | Recorrido completo de la sección 5 (graduar a un alumno) | Graduados y Tiempo promedio | Graduados **+1**; el tiempo promedio ahora se calcula con ambos graduados |
| D-8 | Clic en la tarjeta **En riesgo** | Navegación | Abre *Estudiantes en riesgo* |
| D-9 | Con `docente@fenix.test` abrir `/conduccion/estadisticas` | Redirección | Te devuelve a `/login` (rol no permitido) |
| D-10 | En Swagger, `GET /api/v1/analytics/dashboard` **sin** Authorize | Respuesta | **401** |

### 10.6 El Excel exportado (RF-REP-002)

Botón **"Exportar Excel"**. El archivo respeta el filtro de tipo de carrera elegido y se descarga como `metricas_posgrado.xlsx` (o `metricas_posgrado_<tipo>.xlsx` con filtro). Tiene **tres hojas**:

| Hoja | Contenido |
|---|---|
| **Resumen** | Tabla *Métrica / Valor*: Total inscriptos · Activos · Graduados · Bajas · En riesgo (ROJO) · Retención % · Desgranamiento % · Tiempo promedio graduación (días). |
| **Cohortes** | Una fila por cohorte con las columnas: *Cohorte, Año, Inscriptos, Activos, Graduados, Bajas, En riesgo, Retención %, Desgranamiento %, Tiempo promedio graduación (días)*. |
| **Metadatos** | *Fecha de generación*, *Filtros aplicados* (*"Sin filtros (todas las cohortes)"* o *"Tipo de carrera: Maestria"*), *Exportado por* (email del usuario) y *Origen* (*"Sistema de Posgrado - Módulo D"*). |

Formato: encabezados **en negrita** sobre fondo verde, **anchos de columna ajustados**, fila de encabezado **congelada** y **filtros automáticos** en la hoja *Cohortes*.

### 10.7 La API del Módulo D

Prefijo `/api/v1/analytics`. Solo **Coordinación** y **Dirección** (si no: 401/403).

| Método y ruta | Parámetros | Qué devuelve |
|---|---|---|
| `GET /analytics/dashboard` | `tipo_carrera` (opcional): `Especializacion`, `Maestria` o `Doctorado` | Totales globales (inscriptos, activos, graduados, bajas, en riesgo, retención, desgranamiento, tiempo promedio), `por_estado`, `por_tipo_carrera` y la lista de `cohortes` con sus métricas |
| `GET /analytics/cohortes/{cohorte_id}` | — | Métricas de **una** cohorte (404 si no existe) |
| `GET /analytics/exportar` | `tipo_carrera` (opcional) | Archivo Excel (`.xlsx`) del tablero |

### 10.8 Cómo está construido (arquitectura del módulo)

Sigue la misma **Clean Architecture** que el resto, dentro de `apps/backend/src/analytics/`:

| Capa | Archivo | Responsabilidad |
|---|---|---|
| **Dominio** | `domain/metricas.py` | Funciones **puras** `calcular_dashboard`, `metricas_de_cohorte` y `_conteos`: reciben filas y devuelven los números. Se prueban sin base de datos. |
| **Dominio** | `domain/repo.py` | El "contrato" del repositorio de métricas. |
| **Aplicación** | `application/consultar_metricas.py` | Casos de uso `dashboard`, `metricas_por_cohorte`, `dashboard_para_exportar`. |
| **Infraestructura** | `infrastructure/pg_repository.py` | **Una consulta** con todos los legajos (incluye `fue_activo`, calculado desde el historial de estados) y el listado de cohortes. |
| **Infraestructura** | `infrastructure/exportador_excel.py` | Genera el `.xlsx` con `openpyxl`. |
| **Presentación** | `presentation/router.py`, `schemas.py` | Endpoints, control de rol y respuestas. |

Pantalla: `apps/frontend/app/conduccion/estadisticas.tsx`; gráficos hechos con componentes simples (`src/components/conduccion/Graficos.tsx`), sin librerías externas.

### 10.9 Alcance y límites

- **Incluido:** RF-REP-001 (tablero por cohorte, filtro por tipo de carrera) y RF-REP-002 (Excel con metadatos).
- **No incluido:** recordatorios y notificaciones automáticas a docentes (**RF-REP-003**), fuera del alcance mínimo acordado.
- Los gráficos son visuales simples (barras); no hay filtros por rango de fechas.

---

## 11. Tests automáticos

Los tests (qué se prueba, cómo correrlos y el CI) están explicados en [`ESTRATEGIA_DE_TESTS.md`](ESTRATEGIA_DE_TESTS.md). Lo mínimo para correrlos:

```bash
docker compose exec backend pytest --cov     # unitarios + integración, con cobertura
```

---

## 12. Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `port is already allocated` en **5432** | Hay un Postgres instalado en la PC | En el `.env`, poné `PUERTO_DB=5433` y `docker compose up -d` |
| `port is already allocated` en **8081** | Está corriendo `npx expo start` | Cortalo (`Ctrl + C`) o usá `docker compose stop frontend` para programar con Expo |
| `port is already allocated` en **8000** | Quedó un `uvicorn` corriendo fuera de Docker | Cerrá esa terminal |
| `postgrado-db` se reinicia una y otra vez; el log dice que la base fue creada con la versión 15 | Volumen de la versión vieja del compose | `docker compose down -v` y `docker compose up -d --build` |
| Un cambio en el frontend no se ve | El contenedor sirve la versión compilada | `docker compose up -d --build frontend` y `Ctrl + F5` en el navegador |
| MailHog no recibe nada | `EMAIL_MODO=simulado` en tu `.env` | Cambialo a `EMAIL_MODO=smtp` y `docker compose up -d` |
| "No se pudo conectar con el servidor" | El backend no está arriba | `docker compose ps` y `docker compose logs backend` |
| "Inscripción no disponible" sin haberla cerrado | La cohorte quedó cerrada | Abrila desde `/conduccion` |
| El login pide contraseña de nuevo | El token venció (8 h) o se cambió `JWT_SECRET` | Volver a loguearse |
| `pytest` no conecta a la base | Se corrió fuera de Docker | Usá `docker compose exec backend pytest` |
| `docker` no se reconoce como comando | Docker Desktop cerrado | Abrilo y esperá "Engine running" |