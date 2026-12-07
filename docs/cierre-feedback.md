# Cierre del feedback de inscripción, conducción y seminarios

Revisión: 6 de diciembre de 2026. Referencia funcional: Manual de Usuario
Posgrados UTN, versión final de 35 páginas suministrada por el equipo.

## Jonathan Santurio

### Salida de OBSERVADO

El circuito existente permite solicitar un enlace desde el seguimiento,
recuperar la inscripción y reenviar los datos y documentos observados.
`PUT /api/v1/inscripcion/seguimiento/reenviar-correccion` devuelve el legajo
a `PENDIENTE`, conserva su número de seguimiento, limpia las observaciones,
invalida la verificación previa y registra `REENVIAR_INSCRIPCION` en auditoría.
Conducción debe iniciar nuevamente la revisión. También existe la acción
`REVISAR` para reabrir una inscripción observada desde Conducción.

Se agregó cobertura con PostgreSQL del reenvío, su auditoría, la invalidación
del enlace consumido incluso ante otra observación y el rechazo de enlaces
vencidos o de otra finalidad. Pruebas: `test_correccion_inscripcion_db.py`.

### Graduación manual

Conducción puede usar **Registrar graduación** desde `ACTIVO` o `EN_RIESGO`.
La acción `GRADUAR` utiliza el endpoint existente
`POST /api/v1/conduccion/legajos/{id}/acciones`:

```json
{
  "accion": "GRADUAR",
  "estado_esperado": "ACTIVO",
  "comentario": "Resolución académica 12/2026"
}
```

El motivo o referencia institucional es obligatorio. Se exige un coordinador
activo, se bloquea el registro mientras se modifica y se comprueba el estado
esperado. Una repetición con el estado anterior devuelve 409. Se guardan el
estado `GRADUADO`, actor, fecha y motivo en la auditoría, junto con el correo
en la cola de notificaciones y la alerta del alumno. La transacción existente
confirma o revierte el conjunto. No se envía SMTP durante la petición.

La decisión es institucional y manual: no se infiere la graduación de notas,
tesis o porcentajes, ni se emiten diplomas. Se eliminó la transición automática
de la tabla auxiliar del workflow. No requiere migraciones nuevas.

Cobertura: reglas, permisos HTTP, persistencia y repetición con PostgreSQL,
y motivo/confirmación/actualización de pantalla en el frontend.

### Seed de login

El seed usaba `@demo.example.invalid`, rechazado por `EmailStr` al iniciar
sesión. Ahora usa `@demo.example.com`, bajo el dominio reservado example.com.
Solo se reparan las direcciones antiguas exactas de los registros con UUID
del seed. Se conservan las contraseñas y los correos personalizados.

En un entorno de desarrollo con base configurada e inicializada:

```bash
docker compose exec backend python -m src.scripts.cargar_demo --confirmar
```

El comando exige `ENVIRONMENT=development`, genera una contraseña aleatoria
para las cuentas nuevas y la muestra al terminar. No envía correos. Si las
cuentas ya existían, conserva sus contraseñas: repetir el comando no permite
recuperar una contraseña olvidada. Las cuentas principales son
`admin@demo.example.com`, `coordinador@demo.example.com` y
`cpr@demo.example.com`; también crea docentes y alumnos ficticios.

`test_seed_login.py` comprueba el login de todos los perfiles, hashes
inalterados al repetir, reparación acotada de correos y bloqueo en producción.
Estas pruebas ejecutan el seed en un esquema temporal, no en la base del usuario.

## Matías García Vidal y Julián Steccanella

La exportación `.xlsx` ya está implementada con ExcelJS en los reportes de
Administración y Docente. El archivo se genera en el navegador; el backend
proporciona los datos autenticados. Conducción conserva su exportación CSV.

Se verifican los permisos administrativos del endpoint de estadísticas, sus
filtros por carrera y la inclusión de graduados. Para el reporte docente se
comprueba que no pueda leer estudiantes de un seminario ajeno.
Pruebas adicionales: `test_reportes_backend.py`.

El servicio de seminarios ya controla el docente propietario antes de
inscribir, listar alumnos, registrar o anular notas, desvincular y registrar
asistencia. Las pruebas existentes con PostgreSQL cubren esas operaciones.
La asistencia tiene unicidad por seminario, legajo y fecha; se recalculan los
totales desde los registros diarios y se bloquean las inscripciones al escribir.

Se agregó un caso con dos sesiones y envíos simultáneos de la misma clase:
queda una sola asistencia y una sola clase contabilizada. Se conservaron las
pruebas de corrección de presencia y recálculo del estado de aprobación.
El pipeline existente proporciona PostgreSQL 15 y `TEST_DATABASE_URL`.

## Ursula Lazzaro: key y documentación

El procedimiento de rotación y purga está documentado en
[ADR-001](adr/ADR-001-GESTION-DE-SECRETOS.md). La revisión del código activo
no encontró referencias a Calendarific en backend, frontend ni configuración
de Compose. No se encontró `.env` en el historial de `HEAD` ni `origin/main`.
Esto no equivale a certificar la ausencia de cualquier secreto en cualquier
objeto histórico.

El ADR mantiene pendientes la confirmación independiente de invalidación de
la key, la actualización de clones, la evaluación de otras credenciales y las
referencias residuales de pull requests administradas por GitHub. Requieren
evidencia del proveedor o del equipo; no se marcaron como resueltos ni se
realizó una nueva rotación o reescritura remota.

La copia local tenía historial anterior a la purga. Se reconcilió `rama-jony`
sobre `origin/main` conservando la corrección local del Dockerfile, sin unir
el historial antiguo. Los respaldos locales de ramas antiguas no deben
publicarse con `git push --all` ni `--mirror`.

## Validación reproducible

Desde `src/backend`, con dependencias instaladas y una base de pruebas exclusiva:

```powershell
$env:TEST_DATABASE_URL = 'postgresql+asyncpg://USUARIO:CLAVE@localhost:5432/postgrado_test'
python -m pytest -q
```

Sin `TEST_DATABASE_URL`, las pruebas con PostgreSQL se omiten. La fixture
`base_cierre` crea y elimina un esquema aleatorio por prueba; el usuario de
pruebas necesita permiso para crear esquemas. Nunca apuntar a producción.

Desde `src/frontend`:

```bash
npm run lint
npm run build
npm run test:run
```

Resultado local: 460 pruebas de backend aprobadas, sin omisiones. La
graduación se volvió a comprobar con un coordinador persistido: 2 casos
aprobados. La verificación local del backend se ejecutó con Python 3.13 y
PostgreSQL 18; CI utiliza Python 3.12 y PostgreSQL 15.

Frontend: compilación y ESLint aprobados; las 33 pruebas de
`gestion-inscripcion.test.tsx` aprobaron, incluida la graduación. La suite
completa quedó detenida tanto con procesos como con threads en Windows y
se interrumpió. No se considera aprobada; debe completarse en CI.

## Integración y eliminación de ramas

Los cambios de cierre se dejan sin commit para separarlos por tema. La
corrección previa del Dockerfile ya está en el commit `96234b4`.

`origin/backend` contiene cuatro commits antiguos que no son ancestros de
`origin/main`. Se respaldaron las referencias `backend`, `origin/backend`,
`main` local y la rama de respaldo de `rama-jony` en un bundle local verificado.
No se mezcló esa estructura antigua con el código actual.

Tras crear todos los commits: actualizar `origin/main`, integrarlo en
`rama-jony`, alinear el `main` local antiguo con `origin/main`, avanzar `main`
hasta `rama-jony` y publicar. Solo después de que el push de `main` termine
correctamente, eliminar las ramas remotas y locales solicitadas. Si GitHub
exige un pull request por protección de rama, completar ese flujo antes de
eliminarlas. No hace falta forzar el push de `main`.

## Comandos para los commits unitarios

Ejecutar desde la raíz del repositorio, en `rama-jony`, en este orden.
Cada bloque es un commit. Revisar `git diff --cached` antes de confirmar.
No continuar con el siguiente comando si uno falla.

### 1. Salida de OBSERVADO y fixture de PostgreSQL

```powershell
git add src/backend/tests/conftest.py src/backend/tests/test_correccion_inscripcion_db.py
git commit -m "test(inscripcion): verificar salida de observado y consumo de enlaces"
```

### 2. Graduación manual

```powershell
git add src/backend/src/conduccion/reglas.py src/backend/src/conduccion/notificaciones.py src/backend/src/inscripcion/aplicacion/workflow_legajo.py
git add src/backend/tests/test_reglas_conduccion.py src/backend/tests/test_rutas_conduccion.py src/backend/tests/test_graduacion_db.py
git add src/frontend/src/modulos/perfiles/conduccion/componentes/GestionInscripcion.tsx src/frontend/tests/gestion-inscripcion.test.tsx
git commit -m "feat(conduccion): registrar graduacion manual con motivo y auditoria"
```

### 3. Seed de login

```powershell
git add src/backend/src/scripts/cargar_demo.py src/backend/tests/test_seed_login.py
git commit -m "fix(seed): habilitar login demo y conservar cuentas existentes"
```

### 4. Datos de reportes y ownership

```powershell
git add src/backend/tests/test_reportes_backend.py
git commit -m "test(reportes): verificar filtros y permisos para exportaciones"
```

### 5. Idempotencia de asistencia con concurrencia

```powershell
git add src/backend/tests/test_seminarios_db.py
git commit -m "test(seminarios): verificar asistencia concurrente con PostgreSQL"
```

### 6. Documentación y estado de la key

```powershell
git add docs/cierre-feedback.md
git commit -m "docs: documentar cierre de feedback y verificaciones pendientes"
git status --short
```

El último comando debe quedar sin cambios pendientes. El arreglo del
Dockerfile (`96234b4`) ya es un commit anterior: no debe duplicarse.

## Publicar en main y eliminar las ramas solicitadas

El `main` local todavía apunta al historial antiguo. Su referencia ya está
respaldada en este bundle, verificado al preparar la entrega:

```text
C:\Users\jonys\AppData\Local\Temp\postgrados-conflictos-20261206-225442\ramas-antes-de-eliminar.bundle
```

Con todos los commits hechos y el directorio limpio:

```powershell
git switch rama-jony
git fetch origin
git merge origin/main
git push origin rama-jony
git branch -f main origin/main
git switch main
git merge --ff-only rama-jony
git push origin main
```

Si aparece un conflicto o un rechazo del push, detenerse y resolverlo antes
de continuar. `git branch -f` alinea solo la referencia **local** respaldada;
no fuerza ninguna publicación remota. Si main está protegido, abrir un PR
de `rama-jony` a `main` y fusionarlo después de aprobar CI; luego actualizar
el main local conforme al método de integración utilizado.

Una vez confirmado el push o la integración del PR y la aprobación de CI:

```powershell
git fetch origin
git diff --exit-code origin/main main
git push origin --delete rama-jony backend
git branch -d rama-jony
git branch -D backend
```

El `diff` debe terminar sin diferencias antes de borrar ramas. `backend`
necesita `-D` porque sus cuatro commits remotos antiguos no fueron fusionados;
el bundle conserva tanto su versión local como la remota. Si el PR usó squash,
Git puede rechazar `-d rama-jony`: comprobar que los cambios estén en main antes
de eliminar la referencia por otro método. Eliminar ramas no elimina el bundle.
