# Estrategia de tests — Sistema de Posgrado

> Qué se prueba, con qué herramienta, cómo se corre y cómo agregar un test nuevo.
> Aplica la estrategia de la cátedra ([ADR-003](adr/ADR-003-testing.md)); las diferencias están justificadas en el
> [ADR-005 §8](adr/ADR-005-decisiones-del-core.md) y en la [sección 10](#10-diferencias-con-el-adr-003-y-límites).

---

## 1. Resumen

| Nivel | Herramienta | Tests | Qué prueba | Duración |
|---|---|---|---|---|
| **Unitarios** | pytest | 75 funciones → **124 casos** | Reglas del dominio, puras: sin base, sin servidor, sin Docker | ~1 s |
| **Integración** | pytest + httpx + PostgreSQL | **57** | La API completa: endpoint → caso de uso → repositorio → SQL real (y las migraciones) | ~15 s |
| **E2E** | Playwright (Chromium) | **9** en 2 archivos | La aplicación en un navegador real, con todo el sistema levantado en Docker | ~20 s |

- **Backend:** 132 funciones de test, que con `@pytest.mark.parametrize` son **181 casos**.
- **Cobertura:** **92 %** del código de `src/`. El mínimo exigido es 70 % (rúbrica y DoD), y el CI falla si baja de ahí.
- **Frontend:** se controla con el chequeo de tipos de TypeScript (`tsc`), la compilación web y los E2E (sección 10).

---

## 2. La pirámide

```text
            ▲  E2E (9)            pocos, lentos, prueban todo junto
           ▲▲▲  Integración (57)  la API con una base real
        ▲▲▲▲▲▲▲  Unitarios (124)  muchos, rápidos, prueban una regla por vez
```

- **Abajo, muchos tests chicos y rápidos.** Si se rompe una regla (por ejemplo "con nota ≥ 4 se aprueba"), falla un unitario y dice exactamente cuál.
- **Arriba, pocos tests grandes.** Prueban lo que los unitarios no ven: que las piezas encajen (pantalla + API + base + Docker).
- **Cada error corregido deja un test** en el nivel más bajo que lo reproduce, para que no vuelva a pasar (sección 9).

---

## 3. Tests unitarios — `apps/backend/tests/unitarios/`

Prueban el **dominio** y los casos de uso **puros** de cada módulo. No importan FastAPI ni SQLAlchemy: es lo que permite la Clean Architecture.

| Archivo | Casos | Qué cubre |
|---|---|---|
| `test_workflow_legajo.py` | 33 | Transiciones permitidas y prohibidas del legajo (RF-CORE-003), reserva de 30 días (BR-005) y número `AA-CCC-NNN` |
| `test_formulario.py` | 15 | Formulario por pasos: obligatorios, porcentaje, motivación ≥ 50 caracteres (RF-CORE-001) |
| `test_reglas_documentos.py` | 12 | PDFs: firma `%PDF-`, 5 MB, checksum SHA-256, documentos obligatorios según beca y título (RF-CORE-002) |
| `test_otros_dominios.py` | 18 | DNI / email / pasaporte, cohortes (BR-009), armado de emails, tarea diaria, Excel de la bandeja |
| `test_seminarios.py` | 13 | Módulo B: validación de notas, BR-003 (≥ 4 aprueba), progreso de seminarios obligatorios |
| `test_semaforo_y_metricas.py` | 13 | Semáforo por tipo de carrera (RF-GRAD-002) y métricas del dashboard: retención, desgranamiento (RF-REP-001) |
| `test_modulo_c.py` | 10 | Límites exactos del semáforo, graduación automática, VERDE manual y su restauración (BR-008) |
| `test_tfi_legajo_activo.py` | 10 | Solo un legajo ACTIVO puede tener TFI / Tesis |

**Fechas controladas.** Las funciones que dependen de la fecha la reciben como parámetro (`DatosSemaforo.hoy`, `segundos_hasta_la_proxima(hora, ahora)`). Así un test del semáforo no cambia de resultado según el día en que se corre.

---

## 4. Tests de integración — `apps/backend/tests/integracion/`

Prueban **la API de verdad**: cada test hace pedidos HTTP a la app y verifica el código de respuesta, el JSON y lo que quedó guardado.

### Cómo funcionan

- **Base propia:** usan la base `postgrado_test`, nunca la de desarrollo. Al empezar la corrida se crea si no existe, se bajan todas las migraciones (`downgrade base`) y se vuelven a subir (`upgrade head`). Así también se prueban las migraciones en los dos sentidos.
- **Independientes:** antes de cada test se vacían las tablas (`TRUNCATE`). Ningún test depende de lo que dejó otro, y se pueden correr en cualquier orden.
- **Sin servidor:** `httpx.AsyncClient` con `ASGITransport` llama a la app de FastAPI en memoria: es rápido y no ocupa puertos.
- **Sin emails reales:** la fixture `emails` reemplaza el envío por una lista y el test verifica qué se habría mandado.

### Fixtures (`conftest.py`)

| Fixture | Qué entrega |
|---|---|
| `cliente` | Cliente HTTP apuntando a `/api/v1` |
| `cabeceras` | El encabezado `Authorization` de cada rol: `cabeceras["COORDINADOR"]`, `["DIRECCION"]`, `["DOCENTE"]`, `["CPR"]` |
| `oferta` | 3 carreras y la Cohorte 2027 con la inscripción abierta |
| `inscribir(...)` | Crea una inscripción completa (formulario + PDFs + envío). Con `activo=True`, además la aprueba y la matricula |
| `emails` | La lista de emails que el sistema habría enviado |

### Qué cubren

| Archivo | Tests | Qué cubre |
|---|---|---|
| `test_inscripcion.py` | 12 | Wizard por pasos, link personal, BR-001 (2 carreras), BR-009 (cohorte cerrada) |
| `test_legajos.py` | 11 | Bandeja, filtros, Excel, workflow completo, BR-005 (vencimiento), Dirección en solo lectura |
| `test_documentos.py` | 7 | Subida, reemplazo y descarga de PDFs; archivo falso; checksum alterado (ASR-001) |
| `test_autenticacion_y_oferta.py` | 7 | Login, 401 / 403 por rol, carreras y cohortes |
| `test_seminarios_api.py` | 9 | Módulo B: alta de seminarios, inscripción (solo ACTIVO y de su carrera), notas, BR-007 (el docente solo ve lo suyo) |
| `test_graduacion.py` | 8 | Módulo C: TFI / Tesis solo CPR (BR-004), semáforo, en riesgo, VERDE manual (BR-008), graduación |
| `test_analytics.py` | 3 | Módulo D: dashboard, filtro por tipo de carrera, Excel; un rechazado no cuenta como desgranamiento |

**Permisos:** el DoD pide guard de autenticación y autorización en cada endpoint nuevo. Los tests verifican los dos casos negativos: sin token → **401**, rol incorrecto → **403**.

---

## 5. Tests E2E — `e2e/tests/`

Usan la aplicación como una persona, en Chromium, contra el sistema completo (`docker compose up`).

| Archivo | Tests | Qué recorre |
|---|---|---|
| `flujo-principal.spec.ts` | 8 (en serie) | Coordinación entra → aspirante se inscribe en 4 pasos con sus PDFs (y prueba que no deja avanzar sin obligatorios, que pide 50 caracteres y que rechaza un `.jpg`) → coordinación observa → aspirante corrige y reenvía → aprobación con número del SRS y matrícula → el aspirante ve "Estudiante activo" → la Dirección no tiene botones de acción → con la inscripción cerrada nadie se inscribe (BR-009) |
| `wizard-conexion-lenta.spec.ts` | 1 | Con la respuesta del servidor demorada 2 s (`page.route`), lo que la persona escribe en el paso 3 no se borra al llegar los datos guardados |

**Decisiones para que sean estables:**

- **Dos navegadores separados** (contextos): uno para la coordinación y otro para el aspirante, como la ventana normal y la de incógnito.
- **DNI al azar en cada corrida:** el test no choca con datos de corridas anteriores.
- **Se deja todo como estaba:** `afterAll` vuelve a abrir la inscripción aunque el test falle.
- **Se espera el resultado, no un tiempo fijo:** por ejemplo, después de buscar en la bandeja se espera el texto "1 legajo ·" antes de hacer clic. Así se evitan los tests *flaky*.
- **Solo elementos visibles:** Expo Router deja montadas las pantallas anteriores (ocultas), por eso se filtra con `filter({visible: true})`.

---

## 6. Cobertura

- Se mide con `pytest --cov` sobre `apps/backend/src` (configuración en `apps/backend/.coveragerc`).
- **Mínimo 70 %** (`fail_under = 70`): si baja, `pytest` falla y el CI se pone en rojo.
- `concurrency = greenlet, thread`: SQLAlchemy asíncrono corre parte del código en *greenlets*. Sin esta línea, la herramienta no lo veía y medía un 48 % falso.
- El CI guarda el informe HTML como artefacto (`cobertura-backend`): se ve línea por línea qué quedó sin probar.

> **Qué significa el 92 %:** que ese porcentaje de líneas se ejecutó en algún test que verificó algo. Es un buen indicador, **no una garantía** de que no haya errores; por eso también se revisan los cambios en cada Pull Request.

---

## 7. Integración continua (CI)

Archivo: [`.github/workflows/ci.yml`](../.github/workflows/ci.yml). Corre en **cada push**, en **cada Pull Request** y **a mano** desde la pestaña *Actions* (botón *Run workflow*).

```mermaid
flowchart LR
    P[push / PR / a mano] --> B["Backend<br/>alembic check<br/>pytest --cov ≥ 70 %"]
    P --> F["Frontend<br/>npm ci · tsc<br/>expo export"]
    B --> E["E2E<br/>docker compose up<br/>playwright test"]
    F --> E
```

| Trabajo | Qué hace | Si falla, significa… |
|---|---|---|
| **Backend** | Levanta PostgreSQL 16, aplica las migraciones, corre `alembic check` (¿hay un cambio en los modelos sin migración?) y `pytest --cov` | Se rompió una regla, un endpoint o falta una migración |
| **Frontend** | `npm ci`, chequeo de tipos con `tsc --noEmit` y `expo export --platform web` | Un error de tipos o la app web no compila |
| **E2E** | Construye las imágenes, levanta los 4 contenedores y corre Playwright. Solo arranca si los otros dos pasaron | El sistema completo no funciona junto, aunque cada parte por separado sí |

- **Artefactos:** el informe de cobertura y el informe de Playwright (con capturas si algo falló). Si el E2E falla, se imprimen los logs de los contenedores.
- **Regla del equipo:** no se mergea un Pull Request con el CI en rojo. El estado de `main` se ve con el badge del README.

---

## 8. Cómo correr los tests

### Con Docker (lo habitual)

```bash
docker compose up -d --build
docker compose exec backend pytest                   # unitarios + integración
docker compose exec backend pytest --cov             # lo mismo, con cobertura
docker compose exec backend pytest tests/unitarios   # solo los unitarios (1 segundo)
docker compose exec backend pytest -k semaforo       # solo los que tienen "semaforo" en el nombre

cd e2e
npm ci                                  # la primera vez
npx playwright install chromium         # la primera vez
npx playwright test                     # los 9 E2E (con el sistema levantado)
npx playwright test --headed            # viendo el navegador
```

### Sin Docker (backend)

Hace falta Python 3.12 y un PostgreSQL. Los tests crean la base `postgrado_test` solos.

```bash
cd apps/backend
pip install -r requirements-dev.txt
export DATABASE_URL=postgresql+asyncpg://postgrado_user:postgrado_dev_password@localhost:5432/postgrado_dev
pytest
```

---

## 9. Cómo agregar un test

1. **¿La regla es pura?** (un cálculo, una validación, un estado) → **unitario**, en `tests/unitarios/`, llamando directo a la función del dominio.
2. **¿Es un endpoint nuevo?** → **integración**, en `tests/integracion/`. El DoD exige al menos el caso feliz y los permisos: 401 sin token y 403 con otro rol.
3. **¿Corregiste un error?** → primero un test que **lo reproduzca** (que falle con el código viejo), después el arreglo. Ejemplos reales:
   - `test_rechazados_no_cuentan_como_desgranamiento`: el dashboard contaba a los rechazados como abandonos.
   - `test_solo_un_estudiante_activo_cursa_y_solo_seminarios_de_su_carrera`: se podía inscribir a un PENDIENTE en un seminario.
   - `wizard-conexion-lenta.spec.ts`: con la red lenta, el wizard borraba lo escrito.

**Convenciones:**

- **El nombre del test dice la regla, en español:** `test_direccion_ve_pero_no_modifica`, no `test_legajos_7`.
- **Un test, una regla.** Si falla, el nombre ya explica qué se rompió.
- **Preparar → actuar → verificar**, usando las fixtures (`inscribir(activo=True)`, `cabeceras[...]`) en lugar de repetir la preparación.
- **Datos explícitos en el test** (DNI, notas, fechas), para que se entienda sin buscar en otro archivo.

---

## 10. Diferencias con el ADR-003 y límites

| El ADR-003 propone | Lo que hacemos | Por qué |
|---|---|---|
| Casos de uso con repositorios *mock* | Integración contra un PostgreSQL real | Cada test cubre router + caso de uso + repositorio + SQL, y además las migraciones. El dominio sí tiene unitarios puros (ADR-005 §8) |
| Tags `@unit`, `@integration`, `@e2e` | Carpetas `unitarios/`, `integracion/` y `e2e/` | Se filtra por carpeta (`pytest tests/unitarios`) sin mantener marcas |
| Etapa de *lint* en el CI | Todavía no | Falta configurar `ruff` (ADR-002) |
| E2E en *staging* | E2E con `docker compose` en el CI | No hay servidor de staging; Docker reproduce el mismo entorno |

**Límites conocidos (lo que no se prueba automáticamente):**

- **Frontend sin tests unitarios:** la lógica importante está en el backend; el frontend se cubre con `tsc`, la compilación y los E2E.
- **E2E de los módulos B, C y D:** los cubren los tests de integración de su API. El E2E recorre el flujo del Core.
- **Emails:** se verifica qué se mandaría (contenido y destinatario), no su entrega real (en desarrollo van a MailHog).
- **Rendimiento:** no se miden tiempos de respuesta con volumen (por ejemplo, búsqueda con 10.000 legajos).
- **Asistencia (BR-002):** fuera del alcance del Módulo B (ADR-006); la planilla del docente es una maqueta.