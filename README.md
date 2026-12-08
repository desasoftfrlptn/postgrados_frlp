# 🎓 Sistema de Posgrado
### Sistema de Gestión Académica · UTN FRLP · Desarrollo de Software 2026

[![Estado](https://img.shields.io/badge/estado-En%20Desarrollo-yellow)](#)
[![Cobertura objetivo](https://img.shields.io/badge/cobertura-≥70%25-green)](#)
[![Semana actual](https://img.shields.io/badge/semana-1%20de%2032-blue)](#)
[![CI](https://github.com/Bebedor22/postgrados_frlp/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Bebedor22/postgrados_frlp/actions/workflows/ci.yml)

> **Proyecto integrador** de la cátedra **Desarrollo de Software** — 3° año · Turno NOche · Ingeniería en Sistemas de Información · UTN FRLP · 2026

---

## ¿Qué es este proyecto?

**Sistema Postgrados** reemplaza el proceso manual de gestión de posgrado de UTN FRLP —hoy basado en Excel, carpetas físicas y correos— por una plataforma digital que cubre desde la preinscripción hasta la graduación.

**Alcance de este frente frontend:** solo el **wizard de Ingresantes / inscripción pública**. El login y la web principal autenticada quedan a cargo de otro integrante/equipo.

**Este repositorio es el punto de entrada único** para todos los equipos del curso. Cada equipo implementa el **Módulo Core (obligatorio para todos)** más **un módulo especializado** asignado por sorteo.

---
## Equipo
**Esta seccion es un template para el equipo, debe completarse en le primer commit**

| Nombre              | Rol                          | GitHub                          | Email                          |
|---------------------|------------------------------|---------------------------------|--------------------------------|
| Ibañez Tiago Manuel          | Líder / Desarrollador Principal | [@Bebedor22](https://github.com/Bebedor22) | tiago.ibanez@alu.frlp.utn.edu.ar           |
| Dylan Benavente  | Desarrollador Backend        | [@dylanbenavente025-arg](https://github.com/dylanbenavente025-arg)   | dylanbenavente025@gmail.com            |
| Lautaro Scarselletta  | Diseñador / Frontend         | [@lauscarsel](https://github.com/lauscarsel)   | scarselllautaro@gmail.com |
| Facundo Colavitte| Diseñador / Frontend         | [@fcolavitte](https://github.com/fcolavitte)   | facundocolavitte@gmail.com            |
| Alexis Mendez| Diseñador / Frontend         | [@alemendez](https://github.com/alemendez)   | aleemm19922@gmail.com            |


### Reglas básicas del equipo

- **Commits**: Usa mensajes claros y en presente (ej: "Agrega login con GitHub"). Sigue la convención [Conventional Commits](https://www.conventionalcommits.org) si es posible.
- **Branching**: Nunca pushes directos a `main`. Crea una rama con tu nombre o tarea (`feature/nombre-tarea` o `bugfix/...`).
- **Pull Requests**: Siempre abre un PR para revisar el código. Mínimo 1 aprobación antes de mergear.
- **Código**: Mantén el código limpio, comenta lo complejo y respeta el estilo del proyecto (usa el `.editorconfig` si existe).
- **Issues**: Reporta bugs o ideas en la sección de Issues con la plantilla correspondiente.

**Revisa las reglas completas** CONTRIBUTING.md

### Comunicación
- **Comunicacion con docentes:** Mediante CVG o presencial en horarios de catedra
- **Principal del grupo**: Usamos **Discord/Slack/Teams** (agrega el link del canal).
- **Discusiones técnicas**: En los **Issues** y **Pull Requests** del repositorio.
- **Urgencias**: Mensaje directo por WhatsApp/Telegram/Slack.
- **Horario de pair programming**: Reuniones de trabajo virtual programadas
- **Reuniones**: [Breve weekly los miércoles a las XX hs] o según necesidad.

**Cualquier duda** → Pregunta primero en el canal de #general o abre un Issue.

**Completa luego** [`docs\onboarding\TEAM_CHARTER.md`] (TEAM_CHARTER.md) 

---

## Documentación: Por Dónde Empezar

Lee en este orden antes de escribir código:

0. **Lee este docmento README completamente. **
1. 📋 [`docs/SRS.md`](docs/SRS.md) — Qué debe hacer el sistema (fuente de verdad de requisitos)
2. 🗺️ [`docs/BFD.md`](docs/BFD.md) — Cómo funciona el negocio hoy y cómo debe ser
3. 📦 [`docs/PRD.md`](docs/PRD.md) — Detalle funcional con criterios de aceptación (Gherkin)
4. 🏗️ [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) — Cómo estructurar el código
5. 🗓️ [`docs/CRONOGRAMA.md`](docs/CRONOGRAMA.md) — Tu roadmap personal de las próximas 30 semanas
6. 🚀 [`onboarding/Guia_KickOff.md`](onboarding/Guia_KickOff.md) — Qué entregar en la semana 3
7. 🔌 [`docs/DATA_MAPPING.md`](docs/DATA_MAPPING.md) — **Mapeo de datos Frontend ↔ Backend (FastAPI)**
8. 📘 [`docs/MANUAL_DE_USUARIO.md`](docs/MANUAL_DE_USUARIO.md) — **Manual de usuario**: cómo levantar, usar y probar el sistema (Core y módulos B, C y D)
9. 🧪 [`docs/ESTRATEGIA_DE_TESTS.md`](docs/ESTRATEGIA_DE_TESTS.md) — **Estrategia de tests**: qué se prueba, cómo correrlo y el CI
---

## Estructura de Módulos

| Módulo | Descripción | Estado |
|--------|-------------|--------|
| **CORE** *(todos los equipos)* | Inscripción, legajo digital, workflow de estados, gestión documental | ✅ Implementado |
| **MOD-B** | Carga Académica mínima: seminarios por carrera, inscripciones, notas finales y progreso | ✅ Implementado (sin planilla de asistencia, fuera del alcance mínimo) |
| **MOD-C** | Seguimiento de Graduación: TFI/Tesis, semáforo de riesgo académico, alertas y exportación | ✅ Implementado (portal CPR + dashboard de conducción); ver `docs/adr/ADR-006-modulo-c-decisiones.md` |
| **MOD-D** | Analytics & Reporting: dashboards, estadísticas por cohorte, exportación | ✅ Implementado (dashboard de estadísticas y exportación en el portal de conducción); sin notificaciones automáticas a docentes (RF-REP-003), fuera del alcance mínimo |

Los módulos B, C y D viven en `apps/backend/src/{carga_academica,seguimiento_graduacion,analytics}/`. Ante discrepancias entre documentos, prevalecen `docs/SRS.md` y `docs/ARQUITECTURA.md` (ver ADR-006).

---

## Correcciones recientes (Frontend y Módulos B y C)

### Qué se corrigió y por qué

#### Frontend (`apps/frontend/`)
- **Alta y edición de TFI/Tesis (`app/cpr/trabajo-final/[legajoId].tsx`)**: al crear o editar se guarda la respuesta en `actual`, se sincroniza el formulario con lo persistido, se reinicia `limpiarFecha` y se valida el formato `AAAA-MM-DD` de `fecha_aprobacion_cpr`. *Por qué:* tras dar de alta un TFI, `actual` seguía en `null` y un segundo clic en *Guardar* volvía a llamar al `POST` fallando con `422`; además, al limpiar la fecha CPR, el campo mantenía el valor anterior en pantalla.
- **Seminarios en Conducción (`app/conduccion/seminarios.tsx`)**: se corrigió el estado activo del chip *"Todas"* (`!filtro.carrera_id && !filtro.solo_obligatorios`), se agregaron chips de filtro por carrera combinables con *"Solo obligatorios"* y se validan `nombre`, `codigo`, `horas_catedra` (entero ≥ 0) y `docente_email` antes de enviar. *Por qué:* *"Todas"* quedaba marcado junto con *"Solo obligatorios"*, los filtros por carrera no estaban renderizados y un campo numérico vacío enviaba `NaN`/`null`.
- **Carga de notas docentes (`app/docente/seminario/[id].tsx`)**: en `guardar()` se recortan espacios, se normaliza `,` a `.` y se exige que cada nota cargada esté entre `1` y `10` con hasta un decimal, mostrando el error por estudiante. *Por qué:* espacios en blanco pasaban como `0` y valores como `"8,5"` se descartaban en silencio del lote.
- **Detalle de legajo (`app/conduccion/legajo/[id].tsx`)**: al recargar se limpian `semaforo` y `trabajoFinal`, y solo se consulta `semaforoDeLegajo(id)` cuando el legajo está `ACTIVO`. *Por qué:* evitaba datos obsoletos al dar de baja y evitaba recalcular o mostrar acciones del semáforo sobre legajos ya `GRADUADO`.
- **Semáforo (`app/conduccion/semaforo.tsx`)**: se agregó mensaje de estado vacío cuando ningún legajo coincide con el filtro de color seleccionado. *Por qué:* antes no se mostraba ningún aviso al filtrar por un color sin resultados.
- **Mi Avance (`app/alumno/miAvance.tsx`)**: el enlace *"Ir al inicio"* cuando falta token apunta a `/` (en lugar de `/login`) y `fecha_aprobacion_cpr` se formatea con `isoAFecha()`. *Por qué:* `/login` es para personal de posgrado y el resto de la app muestra fechas en `DD/MM/AAAA`.

#### Módulo B — Carga Académica (`apps/backend/src/carga_academica/`)
- **Semáforo y graduación al cargar notas (`presentation/router.py`)**: `PATCH /seminarios/{seminario_id}/notas` evalúa `graduar_con_trabajo_final` para cada legajo afectado y, si sigue `ACTIVO`, ejecuta `recalcular_legajo` (respetando `semaforo_manual`). *Por qué:* el portal docente informaba que el semáforo ya estaba actualizado, pero no se recalculaba hasta las 2:00 AM ni graduaba si el TFI ya tenía fecha CPR previa.
- **Normalización de email docente y UUID inválido (`domain/entities.py`, `infrastructure/pg_repository.py`, `presentation/router.py`)**: `Seminario.__post_init__` y `api_listar_seminarios` normalizan `docente_email` (`strip().lower()`) y `registrar_nota_final` convierte un `legajo_id` no UUID en `InscripcionSeminarioNoEncontrada` (`404`). *Por qué:* evita fallos por mayúsculas/espacios al filtrar y evita un error `500` ante IDs mal formados.

#### Módulo C — Seguimiento de Graduación (`apps/backend/src/seguimiento_graduacion/`)
- **Semáforo solo para legajos `ACTIVO` (`domain/semaforo.py`, `infrastructure/pg_repository.py`, `application/recalcular_semaforos.py`)**: `DatosSemaforo` incorpora `estado` y `recalcular_legajo`, `marcar_verde_manual` y `restaurar_semaforo_automatico` rechazan legajos no activos con `LegajoNoActivo` (`422`). *Por qué:* impide mutar el semáforo de legajos `GRADUADO`, `BAJA` o `PENDIENTE`.
- **Limpieza de opcionales y email del director (`presentation/router.py`, `domain/trabajo_final.py`)**: `api_editar_trabajo_final` usa `datos.model_fields_set` para limpiar `codirector_nombre`, `numero_resolucion` y `fecha_aprobacion_cpr` cuando se envían explícitamente como `null`, y `TrabajoFinal.__post_init__` recorta espacios en `director_email`. *Por qué:* al borrar campos opcionales desde el formulario CPR, el backend recibía `None` y conservaba el valor anterior.

### Tests agregados y verificación
- **Unitarios** (`apps/backend/tests/unitarios/`):
  - `test_seminarios.py`: `test_seminario_normaliza_email_del_docente`.
  - `test_modulo_c.py`: `test_semaforo_individual_rechaza_legajos_no_activos` y `test_editar_trabajo_final_limpia_opcionales_y_espacios`.
  - Corrida verificada: `127 passed` (`pytest tests/unitarios`).
- **Integración** (`apps/backend/tests/integracion/`, para correr con PostgreSQL/Docker mediante `docker compose exec backend pytest`):
  - `test_seminarios_api.py`: `test_cargar_nota_recalcula_semaforo_y_uuid_invalido_da_404`.
  - `test_graduacion.py`: `test_edicion_tfi_limpia_opcionales_y_semaforo_rechaza_no_activo`.

---

## Quickstart — Levantá el entorno en 5 minutos

> **Requisitos previos:** Git · Docker Desktop (no hace falta instalar Node, Python ni Postgres)

> Guía completa (cuentas, recorrido de la demo y problemas comunes): [`docs/MANUAL_DE_USUARIO.md`](docs/MANUAL_DE_USUARIO.md)

```bash
# 1. Cloná el repositorio y entrá a la rama del Core
git clone https://github.com/Bebedor22/postgrados_frlp.git
cd postgrados_frlp
git checkout main

# 2. Configurá las variables de entorno (y cambiá JWT_SECRET en el .env)
cp .env.example .env          # En PowerShell: Copy-Item .env.example .env

# 3. Levantá todo: base de datos, backend, frontend y MailHog.
#    Las migraciones y los datos de demo se cargan solos la primera vez.
docker compose up -d --build
```

| Qué | URL |
|---|---|
| Aplicación | http://localhost:8081 |
| API (Swagger) | http://localhost:8000/api/docs |
| Emails de prueba (MailHog) | http://localhost:8025 |

✅ **Criterio de éxito:** http://localhost:8081 muestra la inscripción, y con `admin@fenix.test` / `Admin1234!` se entra al portal de conducción con 16 aspirantes de demo.

---

## Estructura del Repositorio

```
postgrado-[equipo]/
├── README.md                     ← Empezá acá
├── CONTRIBUTING.md               ← Cómo trabajar: ramas, commits, PRs
├── CHANGELOG.md                  ← Historial de cambios por versión
├── docker-compose.yml            ← Ambiente local unificado
├── .env.example                  ← Variables de entorno de referencia
├── apps/
│   └── ingresantes-wizard/       ← Frontend Expo para el wizard de inscripción + notifications
│
├── docs/
│   ├── SRS.md                    ← Especificación de Requisitos (fuente de verdad)
│   ├── PRD.md                    ← Product Requirements Document
│   ├── BFD.md                    ← Business Flow Diagram
│   ├── ARQUITECTURA.md           ← Decisiones técnicas + diagramas C4
│   ├── CRONOGRAMA.md             ← Roadmap con fechas reales (abr–nov 2026)
│   ├── BACKLOG_MODELO.md         ← Historias de usuario base + plantillas
│   ├── DEFINITION_OF_DONE.md    ← Criterios de completitud del equipo
│   ├── ASR.md                    ← Requisitos arquitectónicamente significativos
│   │
│   ├── onboarding/
│   │   ├── GUIA_KICKOFF.md       ← Qué hacer en las primeras 3 semanas
│   │   ├── SETUP_LOCAL.md        ← Setup paso a paso con troubleshooting
│   │   └── TEAM_CHARTER.md       ← Contrato social del equipo (completar)
│   │
│   └── adr/                      ← Registro de decisiones de arquitectura
│       ├── ADR-000-template.md
│       └── ADR-001-stack.md      ← Primera decisión: elección de stack
│
├── src/
│   ├── core/                     ← Módulo Core (TODOS los equipos)
│   └── mod-[b|c|d]/              ← Módulo especializado asignado
│
└── .github/
    └── workflows/
        └── ci.yml                ← Pipeline: lint + test + build en cada PR
```

---

## Calendario de Entregas 2026

| Hito | Semana | Fecha | Entregable obligatorio |
|------|--------|-------|------------------------|
| **Kickoff completo** | 3 | 01/05 | Repo + Team Charter + ASR + RFC-001 |
| **Sprint 0** | 5 | 15/05 | Auth + DB + `docker-compose up` funcionando |
| **Review 1** | 10 | 19/06 | Demo: inscripción de aspirante end-to-end |
| **Entrega Parcial** | 16 | 31/07 | `git tag v0.5` — Core completo y funcional |
| **Review 2** | 22 | 11/09 | Demo: módulo especializado funcional |
| **Code Freeze** | 27 | 16/10 | Rama `main` congelada, solo bugfixes |
| **Entrega Final** | 28 | 23/10 | `git tag v1.0` — Sistema completo |
| **Exposición** | 30-31 | 06–13/11 | Demo Day con stakeholders reales |

---

## Roles del Equipo (rotan cada 4 semanas)

| Rol | Responsabilidades | Entregables específicos |
|-----|-------------------|------------------------|
| **Product Owner** | Prioriza el backlog, gestiona historias, interfaz con el docente-cliente | PRD actualizado, minutas de sprint planning |
| **Tech Lead** | Decisiones de arquitectura, code reviews obligatorios, ADRs | Diagramas C4, ADRs, configuración CI/CD |
| **Dev Lead** | GitFlow, integración, calidad de código (linting), pair programming | Historial de commits limpio, documentación técnica |
| **QA/UX Lead** | Testing exploratorio, wireframes, criterios de aceptación, reporte de bugs | Casos de prueba, reporte de bugs, análisis UX |

---

## Definition of Done (DoD)

Una historia de usuario está **terminada** cuando cumple **todos** estos criterios:

- [ ] Código mergeado a `main` via **Pull Request** con al menos 1 code review aprobado
- [ ] **Tests unitarios pasando** con ≥70% de cobertura en la lógica nueva
- [ ] **Linter sin errores** (ESLint + Prettier para JS/TS · PEP8 para Python)
- [ ] **Documentación de API actualizada** (Swagger/OpenAPI en `/api/docs`)
- [ ] **Probado en el entorno local de otro integrante** del equipo
- [ ] **`CHANGELOG.md` actualizado** con descripción del cambio

---

## Reglas No Negociables

> Estas reglas aplican a todos los equipos desde el día 1.

1. **Nunca pushees directamente a `main`**. Siempre via Pull Request.
2. **Los commits referencian el requisito**: `feat: REQ-CORE-002 valida tamaño de PDF`
3. **Si el pipeline de CI falla, es prioridad máxima** antes de continuar desarrollo.
4. **Las variables de entorno nunca van al repo** (`.env` está en `.gitignore`).
5. **Los bloqueos se comunican en ≤2 horas**: si estás trabado, avisá en el canal del equipo.

---

## Stack Tecnológico 
** Template a completar por el equipo** 

## Stack Tecnológico

| Capa              | Recomendado (Prioridad: Simplicidad + Demanda) | Alternativa (Mayor estructura / Enterprise) | Justificación |
|-------------------|------------------------------------------------|---------------------------------------------|-------------|
| **Frontend**     | **Expo + React Native + TypeScript** | React web + Vite | Para este subfrente, Expo permite construir el wizard de Ingresantes con una base mobile-ready desde el inicio. El primer prototipo puede validarse en escritorio, pero el producto final apunta a una versión móvil responsive reutilizable. |
| **Backend**      | **FastAPI (Python 3.12+)**                    | NestJS (TypeScript)                        | FastAPI es **mucho más simple**, rápido de desarrollar, tiene documentación automática (Swagger) y excelente rendimiento. Ideal para proyectos académicos y APIs modernas. NestJS ofrece más estructura pero aumenta la complejidad. |
| **ORM / DB Layer** | **SQLAlchemy 2.0 + Alembic** (con async support) | Tortoise ORM o Prisma (si vas full TypeScript) | SQLAlchemy es el estándar más maduro y potente para Python. Alembic maneja migraciones muy bien. Para proyectos simples también puedes usar **SQLModel** (de tiangolo, creador de FastAPI) → aún más simple. |
| **Base de Datos** | **PostgreSQL 16/17 (Docker)**                 | ← igual                                    | Mejor relación rendimiento / features / ecosistema. Excelente con Docker. |
| **Testing**       | **Pytest + HTTPX** (unitarias + integración) + **Playwright** (E2E opcional) | Vitest + Supertest (si usas NestJS)       | Pytest es muy simple y potente. Enfocarte solo en **unitarias** como dijiste es una buena decisión para no complicar el proyecto. |
| **DevOps / Infra**| **Docker + Docker Compose + GitHub Actions** | ← igual                                    | Estándar actual. Muy simple de configurar con `docker-compose.yml`. |

### Por qué elegimos este stack

- **Alta empleabilidad**: React y PostgreSQL son de las tecnologías más solicitadas en 2026.
- **Simplicidad y velocidad de desarrollo**: Expo + React Native acelera el wizard, y FastAPI + SQLModel permite crear APIs completas con muy poco código.
- **Moderno pero maduro**: Evitamos tecnologías demasiado experimentales.
- **Full Docker**: Todo el entorno se levanta con un solo comando (`docker compose up`).

### Alcance del frontend actual

- **Pantallas a desarrollar:** wizard de Ingresantes en 4 pasos.
- **Pantallas fuera de alcance:** login, portal autenticado y web principal.
- **Referencia visual:** las pantallas implementadas, descriptas en el [manual de usuario](docs/MANUAL_DE_USUARIO.md#6-referencia-de-pantallas-menús-y-botones).

**¿Quieres cambiar algo?**  
El stack es flexible. Si prefieres **full TypeScript** (React + NestJS + Prisma), también es una excelente opción (más demandada en algunas empresas, pero más verbose).
> El stack es sugerido. Si el equipo quiere otra tecnología, debe presentar un **RFC aprobado antes de la semana 4**.


---

## Canales de Ayuda

| Canal | Para qué usarlo |
|-------|----------------|
| Correo `#postgrado-general` | Dudas generales, anuncios del docente |
| Correo `#[nombre-equipo]` | Comunicación interna del equipo |
| Github Discussion `#[nombre-equipo]` | Comunicación interna del equipo |
| **Issues de GitHub** | Bugs, tareas técnicas, dudas de implementación |
| **Clínica de Código** (martes semanas 20hs, aula) | Traé código roto o decisiones difíciles |


---

*Proyecto académico · Cátedra Desarrollo de Software · UTN FRLP · 2026*
