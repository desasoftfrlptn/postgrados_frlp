# 🎓 Sistema de Posgrado
### Sistema de Gestión Académica · UTN FRLP · Desarrollo de Software 2026

[![CI Pipeline](https://github.com/JoakoLP/postgrados_frlp/actions/workflows/ci.yml/badge.svg)](https://github.com/JoakoLP/postgrados_frlp/actions/workflows/ci.yml)
[![Estado](https://img.shields.io/badge/estado-En%20Desarrollo-yellow)](#)
[![Cobertura objetivo](https://img.shields.io/badge/cobertura-≥70%25-green)](#)
[![Semana actual](https://img.shields.io/badge/semana-1%20de%2032-blue)](#)

> **Proyecto integrador** de la cátedra **Desarrollo de Software** — 3° año · Turno NOche · Ingeniería en Sistemas de Información · UTN FRLP · 2026

---

## ¿Qué es este proyecto?

**Sistema Postgrados** reemplaza el proceso manual de gestión de posgrado de UTN FRLP —hoy basado en Excel, carpetas físicas y correos— por una plataforma web centralizada que digitaliza el ciclo de vida del estudiante: desde la preinscripción hasta la graduación.

**Este repositorio es el punto de entrada único** para todos los equipos del curso. Cada equipo implementa el **Módulo Core (obligatorio para todos)** más **un módulo especializado** asignado por sorteo.

---
## Equipo
**Esta seccion es un template para el equipo, debe completarse en le primer commit**

| Nombre              | Rol                          | GitHub                          | Email                          |
|---------------------|------------------------------|---------------------------------|--------------------------------|
| Takara Joaquin      | A definir                    | [@joakolp](https://github.com/joakolp) | joakotakara@gmail.com           |
| Veliz Ruben | Por definirse | [@Ruvcon](https://github.com/Ruvcon) | velcon047@gmail.com           |
| Pagani Franco | Por definirse | [@FrancoPagani](https://github.com/FrancoPagani) | francopaganiutn@gmail.com           |
| Esperanza Franco  | Por definirse        | [@fesperanza99](https://github.com/fesperanza99)   | taatogelp@gmail.com            |
| Goya Campanella Matias  | Por definirse        | [@MatiasGoyaCampanella](https://github.com/MatiasGoyaCampanella)   | goya.utn@gmail.com            |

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
6. 🚀 [`onboarding/Guia_KickOff.md`](docs/onboarding/GUIA_KICKOFF.md) — Qué entregar en la semana 3
7. 📘 [`docs/MANUAL_USUARIO.md`](docs/MANUAL_USUARIO.md) — Manual de usuario completo (instalación, roles, flujos Core, MOD-B, MOD-C, MOD-D y capturas)
---

## Estructura de Módulos

| Módulo | Descripción | Estado |
|--------|-------------|--------|
| **CORE** *(todos los equipos)* | Inscripción, legajo digital, workflow de estados, gestión documental y cohortes | 🟢 Completado |
| **MOD-B** | Gestión Docente: asistencia digital, calificaciones, import/export Excel y recordatorios automáticos | 🟢 Completado |
| **MOD-C** | Seguimiento de Graduación: TFI/Tesis (CPR), avances, semáforo de riesgo académico y alertas | 🟢 Completado |
| **MOD-D** | Analytics & Reporting: Panel de Conducción, estadísticas por cohorte y exportación Excel | 🟢 Completado |

---

## Quickstart — Levantá el entorno en 5 minutos

> **Requisitos previos:** Git · Docker Desktop · Node.js 22+ · Python 3.12+

```bash
# 1. Cloná el repositorio
git clone https://github.com/JoakoLP/postgrados_frlp.git
cd postgrados_frlp

# 2. Configurá variables de entorno
cp .env.example .env

# 3. Levantá los servicios con Docker Compose (PostgreSQL 16 + MailHog + Backend FastAPI + Frontend Vite)
# El contenedor del backend ejecuta automáticamente:
#   - alembic upgrade head
#   - python -m scripts.seed (datos de prueba para todos los módulos en development)
docker compose up -d --build
```

### Servicios y Credenciales de Desarrollo

| Servicio | URL | Descripción |
|---|---|---|
| **Frontend (React + Vite)** | `http://localhost:3000` | Aplicación web (Inscripción, Seguimiento, Coordinación, CPR y Portal Docente) |
| **Backend API (Swagger / OpenAPI)** | `http://localhost:8000/api/docs` | Documentación interactiva de FastAPI |
| **MailHog (Web UI)** | `http://localhost:8025` | Bandeja local de correos enviados en desarrollo (SMTP en puerto `1025`) |
| **PostgreSQL 16** | `localhost:5432` | Base de datos `postgrado_dev` |

| Rol | Email | Contraseña |
|---|---|---|
| **COORDINADOR** | `admin@fenix.test` | `Admin1234!` |
| **CPR** | `cpr@fenix.test` | `Cpr1234!` |
| **ADMIN** | `sistema@fenix.test` | `Sistema1234!` |

✅ **Criterio de éxito:** La app corre en `http://localhost:3000` sin errores en consola.

---

## Estructura del Repositorio

```
postgrados_frlp/
├── README.md                     ← Punto de entrada y guía rápida
├── CONTRIBUTING.md               ← Cómo trabajar: ramas, commits, PRs
├── CHANGELOG.md                  ← Historial de cambios por versión
├── docker-compose.yml            ← Ambiente local unificado (db + backend + frontend + mailhog)
├── .env.example                  ← Variables de entorno de referencia
│
├── backend/                      ← API REST en Python 3.12 + FastAPI + SQLAlchemy 2.0 + Alembic
│   ├── main.py                   ← Punto de entrada FastAPI y tareas programadas
│   ├── alembic/                  ← Migraciones de base de datos
│   ├── scripts/                  ← seed.py (datos de prueba) y create_user.py
│   ├── src/
│   │   ├── autenticacion/        ← JWT, rotación de refresh tokens y usuarios
│   │   ├── inscripcion/          ← Módulo Core (legajos, cohortes, documentos PDF, workflow)
│   │   ├── carga_academica/      ← Módulo B (seminarios, clases, asistencias, notas, recordatorios)
│   │   ├── seguimiento_graduacion/ ← Módulos C y D (TFI/Tesis CPR, semáforos, alertas y estadísticas)
│   │   └── shared/               ← Auditoría, autorización, SMTP, Excel y rate limiting
│   └── tests/                    ← Suite de tests Pytest (118 tests, >90% cobertura)
│
├── frontend/                     ← SPA en React 19 + TypeScript + Vite + TailwindCSS + Chart.js
│   └── src/
│       ├── auth/                 ← Contexto de sesión JWT y protección por rol
│       ├── layouts/              ← MainLayout y CoordinadorLayout
│       ├── pages/                ← Inscripción, Seguimiento, Coordinación, Docente y CPR
│       ├── shared/api/           ← Cliente HTTP con refresh automático y descarga de archivos
│       └── types/                ← Contratos TypeScript alineados con la API
│
├── docs/                         ← Manual de usuario (con capturas), SRS, PRD, BFD, Arquitectura, Cronograma, ASR y DoD
├── onboarding/                   ← Guía de Kickoff, Setup Local y Team Charter
├── adr/                          ← Architecture Decision Records (ADR-001 a ADR-008)
└── .github/workflows/ci.yml      ← Pipeline CI: Migraciones + Pytest (≥70%) + ESLint + Vite Build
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
| **Frontend**     | **React 19 + TypeScript + Vite + TailwindCSS + TanStack Query** | Next.js 15+ (App Router) | React sigue siendo la tecnología frontend **más demandada** del mercado. Vite es muy rápido y simple. TanStack Query simplifica mucho la gestión de datos. |
| **Backend**      | **FastAPI (Python 3.12+)**                    | NestJS (TypeScript)                        | FastAPI es **mucho más simple**, rápido de desarrollar, tiene documentación automática (Swagger) y excelente rendimiento. Ideal para proyectos académicos y APIs modernas. NestJS ofrece más estructura pero aumenta la complejidad. |
| **ORM / DB Layer** | **SQLAlchemy 2.0 + Alembic** (con async support) | Tortoise ORM o Prisma (si vas full TypeScript) | SQLAlchemy es el estándar más maduro y potente para Python. Alembic maneja migraciones muy bien. Para proyectos simples también puedes usar **SQLModel** (de tiangolo, creador de FastAPI) → aún más simple. |
| **Base de Datos** | **PostgreSQL 16/17 (Docker)**                 | ← igual                                    | Mejor relación rendimiento / features / ecosistema. Excelente con Docker. |
| **Testing**       | **Pytest + HTTPX** (unitarias + integración) + **Playwright** (E2E opcional) | Vitest + Supertest (si usas NestJS)       | Pytest es muy simple y potente. Enfocarte solo en **unitarias** como dijiste es una buena decisión para no complicar el proyecto. |
| **DevOps / Infra**| **Docker + Docker Compose + GitHub Actions** | ← igual                                    | Estándar actual. Muy simple de configurar con `docker-compose.yml`. |

### Por qué elegimos este stack

- **Alta empleabilidad**: React y PostgreSQL son de las tecnologías más solicitadas en 2026.
- **Simplicidad y velocidad de desarrollo**: FastAPI + SQLModel permite crear APIs completas con muy poco código.
- **Moderno pero maduro**: Evitamos tecnologías demasiado experimentales.
- **Full Docker**: Todo el entorno se levanta con un solo comando (`docker compose up`).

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
