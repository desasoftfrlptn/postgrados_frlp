# Rúbrica de Evaluación — Sistema de Posgrado 2026
## Versión con registro de evidencias del repositorio

**Cátedra:** Desarrollo de Software · UTN FRLP  
**Modalidad:** Evaluación continua por competencias + entrega final  
**Sistema de notas:** 1 a 10 (aprobación: ≥4 en cada criterio)


**Revisión:** 7 de diciembre de 2026.  
**Versión examinada:** `main`, commit [78ee46a](https://github.com/annaluzserena/postgrados_frlp/commit/78ee46ac8e08999ee2128179dbe26d40d1364c51).  
**Alcance:** lectura de código y documentación, consulta de PRs y revisiones, tags remotos y logs de GitHub Actions. No se ejecutó nuevamente el sistema ni las pruebas en esta revisión.

**Estados empleados:** «Evidenciado» indica que existe una implementación, documento o resultado concreto; «Parcial» indica que hay evidencia pero falta cubrir parte del criterio; «Por verificar» indica que esta revisión no permite acreditarlo. Este último estado no equivale a incumplimiento. Las calificaciones y los ajustes individuales corresponden al docente.

### Evidencia destacada de la revisión

| Aspecto | Resultado verificado | Fuente |
|---|---|---|
| CI del commit examinado | Ejecución finalizada con resultado `success` en backend y frontend. | [CI #31](https://github.com/annaluzserena/postgrados_frlp/actions/runs/47850592602) |
| Backend | 370 pruebas aprobadas; pasos de migración y consistencia de Alembic aprobados. | [Log del backend](https://github.com/annaluzserena/postgrados_frlp/actions/runs/47850592602/job/146737924435) |
| Frontend | 2 pruebas aprobadas; lint y build aprobados. El paso independiente de typecheck es condicional; el build ejecuta `tsc -b`. | [Log del frontend](https://github.com/annaluzserena/postgrados_frlp/actions/runs/47850592602/job/146737923816) y [frontend/package.json](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/frontend/package.json) |
| Cobertura | El CI ejecuta pytest sin medición de cobertura. Los resultados anteriores no acreditan un porcentaje global. | [.github/workflows/ci.yml](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/.github/workflows/ci.yml) |
| Documentación | Existen manual, arquitectura, ASR, backlog y CHANGELOG. El manual y el Team Charter conservan campos por completar. | [docs/MANUAL_USUARIO.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docs/MANUAL_USUARIO.md) y [onboarding/TEAM_CHARTER.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/onboarding/TEAM_CHARTER.md) |

---

## 1. Estructura de la Nota Final

| Componente | Peso | Cuándo se evalúa |
|-----------|:----:|-----------------|
| Kickoff y documentación inicial | 15% | Semana 3 |
| Entrega Parcial v0.5 (Core) | 25% | Semana 16 (31/07) |
| Entrega Final v1.0 | 40% | Semana 28 (23/10) |
| Exposición y defensa oral | 15% | Semanas 30-31 (Nov) |
| Proceso (commits, reviews, retrospectivas) | 10% | Continuo |

---

## 2. Rúbrica 

### 2.1 Kickoff (15%) — Semana 3

| Criterio | Excelente (9-10) | Satisfactorio (6-8) | Básico (4-5) | Insuficiente (<4) |
|----------|:---------------:|:------------------:|:------------:|:-----------------:|
| **Repositorio** | Estructura completa, README claro, `docker-compose up` funciona en todas las máquinas | Repo funcional con leves inconsistencias en documentación | Repo levanta pero con instrucciones incompletas | No se puede clonar o no levanta |
| **Team Charter** | Acuerdos concretos, riesgos identificados, firmado por todos | Charter completo pero genérico | Charter incompleto | No presentado |
| **ASR** | ≥3 ASR con escenarios de falla concretos y decisiones justificadas | 3 ASR correctos pero con escenarios vagos | 2 ASR mínimos | Menos de 2 ASR |
| **Backlog** | ≥15 historias con criterios de aceptación verificables, estimadas en story points | ≥15 historias pero con criterios incompletos | ≥10 historias en GitHub Projects | Menos de 10 historias |

---

### Registro de evidencia — Kickoff

| Criterio | Estado de la evidencia actual | Observación |
|---|---|---|
| Repositorio | Parcial | Existen README, Compose y Dockerfiles. El arranque en todas las máquinas no fue verificado. Fuente: [README.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/README.md) y [docker-compose.yml](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docker-compose.yml). |
| Team Charter | Parcial | El archivo conserva nombres, acuerdos, rotación y firmas como campos de plantilla. No acredita un acuerdo completo firmado. Fuente: [onboarding/TEAM_CHARTER.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/onboarding/TEAM_CHARTER.md). |
| ASR | Evidenciado como documento | Se incluyen escenarios de falla y decisiones de diseño. Su presencia no implica que todos estén implementados. Fuente: [docs/ASR.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docs/ASR.md). |
| Backlog | Parcial | Hay historias, criterios de aceptación y estimaciones. Algunas casillas requieren reconciliación con el código; la existencia de un documento no acredita el estado de GitHub Projects. Fuente: [docs/BACKLOG.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docs/BACKLOG.md). |

La fecha efectiva de cumplimiento del Kickoff requiere revisar la versión entregada en ese momento; no se asigna retroactivamente una nota con la versión de diciembre.

### 2.2 Entrega Parcial v0.5 — Core Completo (25%)

| Criterio | Peso en hito | Indicadores |
|----------|:-----------:|------------|
| **Funcionalidad** | 40% | El flujo aspirante→estudiante funciona end-to-end sin errores. Todos los RF-CORE-[M] implementados. |
| **Calidad técnica** | 30% | Tests con ≥70% de cobertura en lógica de negocio. Pipeline CI verde. Sin vulnerabilidades críticas. |
| **Seguridad** | 20% | Los PDFs no son accesibles por URL directa. Los endpoints autenticados no responden sin JWT válido. |
| **Proceso** | 10% | Historial de commits limpio. PRs con code reviews. CHANGELOG actualizado. |

**Criterios de corte para el v0.5 (si no se cumplen, nota máxima = 4):**
- [ ] `git tag v0.5` existe en el repositorio
- [ ] Un aspirante puede inscribirse completamente (formulario + PDFs) sin errores
- [ ] El coordinador puede aprobar el legajo y el aspirante recibe email de notificación
- [ ] Los tests pasan en el pipeline de CI (no solo localmente)

---

### Registro de evidencia — Entrega parcial

| Criterio | Estado de la evidencia actual | Observación |
|---|---|---|
| Funcionalidad | Parcial | Hay implementación y pruebas de autenticación, legajos, documentos y cambios de estado. No se repitió una inscripción completa en navegador. Fuente: [backend/src/inscripcion](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/inscripcion) y [backend/tests/integration/test_cohortes_documentos.py](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/tests/integration/test_cohortes_documentos.py). |
| Calidad técnica | Parcial | El CI actual pasa. Falta una medición trazable de cobertura y una evaluación de vulnerabilidades para acreditar el criterio completo. |
| Seguridad | Evidenciado en implementación y pruebas | Hay autenticación, control de permisos y pruebas sobre descarga de documentos y acceso a legajos. Esto no equivale a una auditoría integral de seguridad. Fuente: [backend/src/shared/auth](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/shared/auth) y [backend/tests/integration/test_cohortes_documentos.py](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/tests/integration/test_cohortes_documentos.py). |
| Proceso | Parcial | Existen PRs con revisiones y CHANGELOG. El registro de revisiones no acredita por sí solo que todos los PRs tengan una revisión sustantiva. Fuente: [PRs](https://github.com/annaluzserena/postgrados_frlp/pulls?q=is%3Apr) y [CHANGELOG.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/CHANGELOG.md). |

**Verificación de los cortes originales:**

| Corte | Evidencia de esta revisión |
|---|---|
| Tag `v0.5` | No aparece entre los tags remotos consultados. Se observaron `v0.0.1` a `v0.0.5`; `v0.0.5` no es el mismo nombre que `v0.5`. |
| Inscripción con formulario y PDFs | Hay código y pruebas relacionadas; falta una evidencia de ejecución completa del flujo en la versión del hito. |
| Aprobación y correo recibido | Hay servicios y plantillas de notificación; no se comprobó aquí la recepción efectiva en el flujo completo. |
| Tests en CI | Evidenciado para el commit actual mediante CI #31. No acredita automáticamente el estado del pipeline al cierre de v0.5. |

El docente debe interpretar los cortes respecto de la entrega correspondiente; esta revisión no aplica topes de nota automáticamente.

### 2.3 Entrega Final v1.0 (40%)

#### Dimensión 1: Core + Módulo Especializado (50% de la nota del hito)

| Criterio | Excelente (9-10) | Satisfactorio (6-8) | Básico (4-5) |
|----------|:---------------:|:------------------:|:------------:|
| **Funcionalidad** | Todos los RF [M] y al menos 3 RF [S] implementados y funcionales | Todos los RF [M] implementados | ≥80% de los RF [M] |
| **Integración** | Core y módulo se integran transparentemente via API definida | Integración funcional con workarounds documentados | Integración parcial |
| **Reglas de negocio** | Todas las BR del módulo implementadas y testeadas | BR principales implementadas | ≥70% de las BR |

#### Dimensión 2: Calidad Técnica (30% de la nota del hito)

| Criterio | Excelente (9-10) | Satisfactorio (6-8) | Básico (4-5) |
|----------|:---------------:|:------------------:|:------------:|
| **Tests** | ≥70% cobertura, tests de integración para todos los endpoints críticos, E2E para flujo principal | ≥70% cobertura en lógica de negocio | Tests presentes pero cobertura <70% |
| **Seguridad** | Sin vulnerabilidades OWASP Top 10 críticas. Headers configurados. Rate limiting. | Sin vulnerabilidades críticas, warnings aceptados | Solo las seguridades básicas (JWT) |
| **Código** | Arquitectura limpia, sin deuda técnica significativa, código revieweado por todos | Arquitectura correcta con algunos code smells documentados | Funciona pero con code smells no documentados |
| **DevOps** | CI/CD completo. Deploy funcionando. Monitoreo básico. | CI/CD con lint + tests. Deploy manual documentado. | CI básico corriendo |

#### Dimensión 3: Documentación (20% de la nota del hito)

| Criterio | Excelente (9-10) | Satisfactorio (6-8) | Básico (4-5) |
|----------|:---------------:|:------------------:|:------------:|
| **Técnica** | C4 completo (niveles 1-3), ADRs actualizados, Swagger completo | C4 niveles 1-2, endpoints documentados | README actualizable, Swagger básico |
| **Usuario** | Manual de usuario para cada rol, guía de instalación, CHANGELOG completo | Guía de instalación clara, CHANGELOG | README con instrucciones básicas |

---

### Registro de evidencia — Entrega final

| Dimensión / criterio | Estado | Evidencia y alcance |
|---|---|---|
| Funcionalidad | Parcial | Hay módulos de inscripción, documentos, cohortes, carga académica, graduación y estadísticas registrados en [backend/src/main.py](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/main.py). Para acreditar todos los RF obligatorios hace falta una matriz RF → implementación → prueba; la presencia de endpoints no basta. |
| Integración | Evidenciado en varios flujos | Existen pruebas de API con PostgreSQL para cohortes, documentos, revisión, exportación PDF y accesos. El CI las incluye mediante pytest. No acredita todos los recorridos posibles de la interfaz. Fuente: [backend/tests/integration/test_cohortes_documentos.py](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/tests/integration/test_cohortes_documentos.py). |
| Reglas de negocio | Parcial | Hay reglas de estados, asistencia y permisos con tests. El semáforo de graduación consulta el color persistido; el programador del backend contiene reservas y recordatorios, pero no una tarea diaria de recálculo del semáforo. Fuente: [backend/src/seguimiento_graduacion/application/consultar_semaforo.py](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/seguimiento_graduacion/application/consultar_semaforo.py) y [backend/src/shared/tareas/programador.py](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/shared/tareas/programador.py). |
| Tests | Parcial respecto del criterio completo | CI: 370 pruebas backend y 2 frontend aprobadas. La prueba de interfaz utiliza respuestas simuladas y no constituye un E2E con backend y base reales. No se confirmó ≥70% de cobertura. Fuente: [frontend/src/dashboard-coordinador/components/Workflow.test.tsx](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/frontend/src/dashboard-coordinador/components/Workflow.test.tsx). |
| Seguridad | Parcial | JWT, refresh, permisos y validación documental con análisis antivirus tienen implementación. No se acredita ausencia de vulnerabilidades críticas ni cumplimiento integral de OWASP sin una auditoría específica. No se identificó configuración de rate limiting en el código revisado. Fuente: [backend/src/shared/auth](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/shared/auth), [backend/src/gestion_documental](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/gestion_documental) y [backend/src/main.py](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/main.py). |
| Código | Evidencia favorable con revisión pendiente | Se observan capas de dominio, aplicación e infraestructura y pruebas por módulo. Existen revisiones técnicas. No se realizó una auditoría completa de deuda técnica ni se acredita que todos revisaran todo el código. |
| DevOps | Parcial | Hay CI funcional con PostgreSQL, Alembic, ClamAV, tests y build; Compose y entrypoint para migraciones y seed. No se acreditó despliegue productivo ni monitoreo operativo. Fuente: [.github/workflows/ci.yml](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/.github/workflows/ci.yml) y [backend/entrypoint.sh](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/entrypoint.sh). |
| Documentación técnica | Parcial | La guía incluye contexto y contenedores C4; también conserva ejemplos y alternativas de stack. El ADR de stack figura como propuesto. Debe verificarse su concordancia con el sistema final y completar C4 nivel 3 cuando corresponda. Fuente: [docs/ARQUITECTURA.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docs/ARQUITECTURA.md) y [adr/ADR-001-stack.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/adr/ADR-001-stack.md). |
| Documentación de usuario | Parcial | Manual con instalación, capturas y recorridos; los capítulos de gestión docente/notificaciones y seguimiento de graduación conservan instrucciones y campos por completar. Hay CHANGELOG. Fuente: [docs/MANUAL_USUARIO.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docs/MANUAL_USUARIO.md). |

**Consistencia a revisar:** el backlog marca el recálculo diario del semáforo y correos por cambio a rojo como completos. La consulta del backend y las tareas programadas examinadas no acreditan ese circuito. Existe además un hook de semáforo con estado en `localStorage`; no demuestra una tarea central del servidor. Corresponde actualizar las marcas o aportar la implementación y prueba faltantes. Fuente: [docs/BACKLOG.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docs/BACKLOG.md) y [frontend/src/dashboard-coordinador/hooks/useSemaforoTareaProgramada.ts](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/frontend/src/dashboard-coordinador/hooks/useSemaforoTareaProgramada.ts).

### 2.4 Exposición y Defensa Oral (15%)

**Formato:** Demo de 20 minutos + preguntas de 10 minutos por equipo.

| Criterio | Indicadores de excelencia |
|----------|--------------------------|
| **Demo en vivo** | El sistema funciona sin errores durante la demo. Se muestra el flujo completo de al menos 2 roles. |
| **Justificación técnica** | El equipo puede explicar POR QUÉ tomó cada decisión de arquitectura (no solo QUÉ hizo). |
| **Manejo de preguntas** | Cada integrante puede responder preguntas sobre cualquier parte del sistema (no solo "su parte"). |
| **Conocimiento individual** | El docente puede preguntar a cualquier integrante sobre cualquier componente del sistema. |

> **Importante:** Si durante la exposición se detecta que un integrante desconoce partes del sistema que le corresponden, su nota individual puede diferir de la nota del equipo.

---

### Registro de evidencia — Defensa oral

Los cuatro criterios quedan **por verificar por el docente**. El repositorio puede aportar decisiones técnicas y material para la demostración, pero no permite evaluar cómo respondió cada integrante, su dominio del sistema o el resultado de una demo en vivo. No se asigna una nota oral a partir de GitHub.

### 2.5 Proceso Continuo (10%)

Se evalúa durante todo el cuatrimestre:

| Indicador | Cómo se mide |
|-----------|-------------|
| **Commits regulares** | Historial de git: todos los integrantes tienen commits. Sin commits de "todo junto al final". |
| **Pull Requests** | Todos los PRs tienen al menos 1 review. Los reviews son comentarios útiles, no "LGTM" vacíos. |
| **Retrospectivas** | Documentadas en el repositorio. Muestran reflexión genuina y mejoras de sprint a sprint. |
| **Comunicación de bloqueos** | Issues de GitHub usados para reportar problemas técnicos. No se bloquea silenciosamente. |
| **Rotación de roles** | Todos los integrantes ejercieron al menos 2 roles diferentes durante el proyecto. |

---

### Registro de evidencia — Proceso continuo

| Indicador | Observación basada en GitHub | Alcance |
|---|---|---|
| Commits regulares | Hay PRs integrados de las seis cuentas del equipo, con cambios de código, pruebas o documentación. | Para valorar regularidad se requiere analizar fechas, contenido, coautorías e integración. No se convierte el volumen de commits o líneas en una nota. |
| Pull Requests | Se consultaron los registros de revisión de los 57 PRs encontrados. Hay comentarios técnicos, solicitudes de cambios y aprobaciones; también aprobaciones sin texto. | Las cantidades no acreditan calidad uniforme ni revisión sustantiva de cada PR. |
| Retrospectivas | No se identificó un documento específico de retrospectivas entre los archivos de la copia examinada. | Por verificar: pueden existir Discussions u otros registros que no se examinaron. |
| Comunicación de bloqueos | Hay PRs que documentan pendientes y decisiones de integración. | No se auditó exhaustivamente el uso de issues ni los tiempos de respuesta. |
| Rotación de roles | El Team Charter mantiene una tabla de plantilla sin integrantes asignados. | La rotación real no puede acreditarse con esa tabla. |

Una revisión propia de PR y una revisión del trabajo de otra persona son actividades distintas. La siguiente tabla refleja envíos de review, sin valorar su calidad ni traducirlos en calificaciones. Incluye respuestas en PRs propios, repeticiones y revisiones posteriormente descartadas.

| Cuenta | Envíos de review | PRs distintos con review |
|---|---:|---:|
| [aarongomezgago](https://github.com/aarongomezgago) | 1 | 1 |
| [annaluzserena](https://github.com/annaluzserena) | 95 | 34 |
| [Facu067](https://github.com/Facu067) | 8 | 5 |
| [martibelen99](https://github.com/martibelen99) | 1 | 1 |
| [nardulli03](https://github.com/nardulli03) | 39 | 23 |
| [SolangeRodrigo](https://github.com/SolangeRodrigo) | 6 | 6 |

## 3. Criterios de Desaprobación Automática

Las siguientes situaciones resultan en nota máxima **3 (tres)** sin importar el resto:

- El sistema no puede levantarse con `docker-compose up` en el entorno de evaluación
- Un integrante realizó 0 (cero) commits durante el proyecto
- Se detecta copia de código de otro equipo sin atribución (plagio)
- Los tests del pipeline de CI no pasan en la entrega final
- Hay credenciales (contraseñas, API keys) commiteadas en el repositorio

---

### Registro de evidencia — Criterios de corte finales

| Situación | Resultado de esta revisión |
|---|---|
| No arranca con Docker Compose | Por verificar en el entorno de evaluación. La configuración existe; no se ejecutó en esta revisión. |
| Integrante con cero commits | No se realizó aquí una atribución exhaustiva de commits y coautorías para aplicar este corte. Sí se observaron PRs integrados de las seis cuentas del equipo. |
| Plagio | No evaluado. Esta revisión no incluye comparación con otros equipos ni permite sostener una acusación. |
| Tests de CI fallando | No se observa en la ejecución del commit examinado: ambos jobs finalizaron correctamente. |
| Credenciales reales publicadas | No se realizó un escaneo completo del historial ni validación de secretos. Los valores de ejemplo o de test no se consideran automáticamente credenciales productivas expuestas. |

No se propone aplicar una desaprobación automática a partir de observaciones no verificadas.

## 4. Bonificaciones (hasta +1 punto sobre la nota final)

| Bonificación | Descripción | Puntos |
|-------------|------------|:------:|
| **Deploy en producción** | El sistema está accesible en una URL pública (servidor de la facultad o cloud gratuito) | +0.5 |
| **Demo con usuario real** | La exposición incluye a la secretaria de posgrado u otro usuario real probando el sistema | +0.5 |
| **Innovación técnica justificada** | El equipo implementó una tecnología no sugerida con una justificación sólida en un ADR | +0.25 |
| **Cobertura excepcional** | Tests con ≥85% de cobertura en toda la aplicación (no solo lógica de negocio) | +0.25 |

---

### Registro de evidencia — Bonificaciones

| Bonificación | Estado |
|---|---|
| Producción accesible | Por verificar: no se acreditó una URL productiva operativa. |
| Demo con usuario real | Por verificar mediante evidencia de la demo y evaluación docente. |
| Innovación técnica justificada | Hay un ADR de stack, pero corresponde al docente determinar si reúne el carácter de innovación previsto. |
| Cobertura global ≥85% | No acreditada: la ejecución de CI consultada no publica una medición de cobertura global. |

No se asignan puntos adicionales sin acreditar el criterio correspondiente.

## 5. Evaluación Individual vs. Grupal

La nota del proyecto es **grupal**. Sin embargo, el docente puede ajustar la nota individual (±1.5 puntos) si:

- **Sobresale claramente** (demuestra dominio de todo el sistema, generó la mayoría de las decisiones técnicas)
- **No participó equitativamente** (pocos commits, desconoce partes del sistema, no rotó roles)

Cualquier ajuste individual debe estar fundamentado con evidencia objetiva (historial de git, participación en reviews, observaciones durante el proyecto).

---

*Esta rúbrica puede ajustarse por el docente hasta la semana 4. Cambios se comunican con 1 semana de anticipación.*


## 6. Registro complementario de aportes y cierre de la revisión

Los ejemplos siguientes identifican aportes integrados por cuenta autora del PR. No son un inventario exhaustivo ni certifican autoría exclusiva de cada línea, y no se utilizan para ordenar personas por desempeño.

| Cuenta | Ejemplos de trabajo integrado | Evidencia |
|---|---|---|
| aarongomezgago | Backend de cohortes y corrección de validación de DNI. | [PR #31](https://github.com/annaluzserena/postgrados_frlp/pull/31), [PR #56](https://github.com/annaluzserena/postgrados_frlp/pull/56) |
| annaluzserena | Backend de legajos, ajustes del CI y manual de usuario. | [PR #32](https://github.com/annaluzserena/postgrados_frlp/pull/32), [PR #51](https://github.com/annaluzserena/postgrados_frlp/pull/51), [PR #57](https://github.com/annaluzserena/postgrados_frlp/pull/57) |
| Facu067 | Planilla académica, asistencia y notificaciones/tareas programadas. | [PR #35](https://github.com/annaluzserena/postgrados_frlp/pull/35), [PR #39](https://github.com/annaluzserena/postgrados_frlp/pull/39), [PR #41](https://github.com/annaluzserena/postgrados_frlp/pull/41) |
| martibelen99 | Gestión de trabajos finales y consultas de seguimiento de graduación con pruebas. | [PR #38](https://github.com/annaluzserena/postgrados_frlp/pull/38) |
| nardulli03 | Pruebas de autenticación, integración con API real y pruebas del flujo de coordinación. | [PR #36](https://github.com/annaluzserena/postgrados_frlp/pull/36), [PR #46](https://github.com/annaluzserena/postgrados_frlp/pull/46), [PR #54](https://github.com/annaluzserena/postgrados_frlp/pull/54) |
| SolangeRodrigo | Gestión documental, conexión de estadísticas y documentación de usuario. | [PR #34](https://github.com/annaluzserena/postgrados_frlp/pull/34), [PR #48](https://github.com/annaluzserena/postgrados_frlp/pull/48), [PR #55](https://github.com/annaluzserena/postgrados_frlp/pull/55) |

También existen revisiones técnicas de Facu067 en el [PR #38](https://github.com/annaluzserena/postgrados_frlp/pull/38) y de martibelen99 en el [PR #40](https://github.com/annaluzserena/postgrados_frlp/pull/40). Son ejemplos de intercambio técnico registrado. La frecuencia de revisión y la calidad de los aportes se consideran dimensiones diferentes.

**PRs abiertos al momento de consultar:** [#11](https://github.com/annaluzserena/postgrados_frlp/pull/11), [#26](https://github.com/annaluzserena/postgrados_frlp/pull/26), [#49](https://github.com/annaluzserena/postgrados_frlp/pull/49), [#50](https://github.com/annaluzserena/postgrados_frlp/pull/50) y [#53](https://github.com/annaluzserena/postgrados_frlp/pull/53). Su código no se acredita como parte de `main` por el solo hecho de aparecer en un PR; puede haber funcionalidad equivalente integrada por otra vía.

### Evidencia pendiente para cerrar la evaluación

1. Confirmar los pesos de la nota final y la versión/tag que será evaluada.
2. Registrar un arranque limpio con Docker y la demostración completa de los flujos críticos.
3. Publicar cobertura con alcance definido y completar la matriz de requisitos y pruebas.
4. Reconciliar el estado del backlog con el código, especialmente el circuito del semáforo.
5. Completar los campos pendientes del manual y del Team Charter, y aportar registros de retrospectivas/rotación si existen.
6. Realizar la defensa oral y fundamentar cualquier ajuste individual con los criterios de la cátedra.

**Calificación numérica:** pendiente de evaluación docente. No se calcula una nota por cantidad de líneas, commits, aprobaciones o mensajes; esas métricas no miden por sí solas complejidad, corrección, coordinación ni conocimiento individual.

### Fuentes de esta versión

- [Rúbrica original](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docs/RUBRICA_EVALUACION.md).
- [Código y documentación de la versión revisada](https://github.com/annaluzserena/postgrados_frlp/tree/78ee46ac8e08999ee2128179dbe26d40d1364c51).
- [GitHub Actions: ejecución #31](https://github.com/annaluzserena/postgrados_frlp/actions/runs/47850592602).
- [Historial de PRs](https://github.com/annaluzserena/postgrados_frlp/pulls?q=is%3Apr) y registros de revisión de los PRs consultados. Los conteos corresponden a la consulta del 07/12/2026 y pueden variar después.

Este registro no sustituye la rúbrica oficial ni una decisión de la cátedra. Su finalidad es acompañar la evaluación con evidencia reproducible y observaciones técnicas sobre el estado del proyecto.
