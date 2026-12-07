# Registro de seguimiento y organización del equipo
## Sistema de Posgrado — Desarrollo de Software · UTN FRLP · 2026

**Fecha de corte:** 7 de diciembre de 2026.  
**Repositorio:** [postgrados_frlp](https://github.com/annaluzserena/postgrados_frlp).  
**Versión de referencia:** `main`, commit [78ee46a](https://github.com/annaluzserena/postgrados_frlp/commit/78ee46ac8e08999ee2128179dbe26d40d1364c51).  
**Ubicación sugerida:** `docs/SEGUIMIENTO_EQUIPO.md`, enlazado desde el README y el backlog.

## 1. Propósito y alcance

Registrar los aportes integrados, las actividades de revisión, los ajustes de integración y los pendientes observables en GitHub. Este documento acompaña el cierre del proyecto y facilita relacionar las tareas con su evidencia.

Se elaboró retrospectivamente a partir del código y la documentación de `main`, los metadatos de 57 PRs, sus registros de review y la ejecución de CI identificada más abajo. La cronología presenta hitos seleccionados de integración; no pretende reconstruir todas las actividades del año.


## 2. Aportes integrados por área

La cuenta indicada corresponde a la autoría del PR en GitHub. Esta identificación no implica autoría exclusiva de cada línea ni excluye colaboración de otros integrantes.

| Cuenta | Áreas y entregables observados | Evidencia seleccionada |
|---|---|---|
| aarongomezgago | Backend de cohortes y corrección de la validación de DNI. | [#31](https://github.com/annaluzserena/postgrados_frlp/pull/31), [#56](https://github.com/annaluzserena/postgrados_frlp/pull/56) |
| annaluzserena | Backend de legajos, pruebas y períodos de inscripción; ajustes del CI y documentación de instalación y acceso. | [#32](https://github.com/annaluzserena/postgrados_frlp/pull/32), [#42](https://github.com/annaluzserena/postgrados_frlp/pull/42), [#51](https://github.com/annaluzserena/postgrados_frlp/pull/51), [#57](https://github.com/annaluzserena/postgrados_frlp/pull/57) |
| Facu067 | Consulta de planilla académica y carga de asistencia; corrección del lockfile. | [#35](https://github.com/annaluzserena/postgrados_frlp/pull/35), [#39](https://github.com/annaluzserena/postgrados_frlp/pull/39)|
| martibelen99 | Registro, consulta y modificación de trabajos finales. | [#38](https://github.com/annaluzserena/postgrados_frlp/pull/38) |
| nardulli03 | Autenticación y pruebas, configuración Docker, integración con API real, exportación PDF, alta de seminarios, notificaciones y pruebas del flujo de coordinación. | [#33](https://github.com/annaluzserena/postgrados_frlp/pull/33), [#36](https://github.com/annaluzserena/postgrados_frlp/pull/36), [#37](https://github.com/annaluzserena/postgrados_frlp/pull/37), [#44](https://github.com/annaluzserena/postgrados_frlp/pull/44), [#46](https://github.com/annaluzserena/postgrados_frlp/pull/46), [#47](https://github.com/annaluzserena/postgrados_frlp/pull/47), [#54](https://github.com/annaluzserena/postgrados_frlp/pull/54) |
| SolangeRodrigo | Carga y descarga documental, conexión de estadísticas y documentación de usuario. | [#34](https://github.com/annaluzserena/postgrados_frlp/pull/34), [#48](https://github.com/annaluzserena/postgrados_frlp/pull/48), [#52](https://github.com/annaluzserena/postgrados_frlp/pull/52), [#55](https://github.com/annaluzserena/postgrados_frlp/pull/55) |


## 3. Revisión de código

Se observaron comentarios técnicos, solicitudes de cambios y aprobaciones. La tabla resume los envíos registrados y distingue las revisiones en PRs de otra cuenta de las intervenciones en PRs propios.

| Cuenta | Envíos de review | PRs distintos con review | PRs de otra cuenta con review |
|---|---:|---:|---:|
| aarongomezgago | 1 | 1 | 0 |
| annaluzserena | 95 | 34 | 33 |
| Facu067 | 8 | 5 | 4 |
| martibelen99 | 1 | 1 | 1 |
| nardulli03 | 39 | 23 | 19 |
| SolangeRodrigo | 6 | 6 | 4 |

**Cómo interpretar las cifras:** un PR puede tener varios envíos de la misma cuenta. Se incluyen aprobaciones, comentarios, solicitudes de cambios y reviews posteriormente descartadas. No se cuentan aquí todos los comentarios de conversación o de línea que no constituyan un envío de review. Revisar un PR propio no es equivalente a revisar trabajo ajeno; una aprobación sin texto no acredita por sí sola una revisión técnica sustantiva. Las cifras describen esta actividad registrada, sin convertirse en una nota o ranking de desempeño.

Se observa una mayor frecuencia de revisión en las cuentas annaluzserena y nardulli03. Las demás cuentas presentan una frecuencia menor de envíos de review; esto describe la distribución de esa tarea, sin concluir ausencia de otros aportes.


## 4. Validaciones disponibles para el cierre

La [ejecución CI #31](https://github.com/annaluzserena/postgrados_frlp/actions/runs/47850592602), correspondiente al commit de referencia, finalizó correctamente en ambos jobs:

| Validación | Resultado registrado |
|---|---|
| Backend | 370 pruebas aprobadas. |
| Base de pruebas y migraciones | Creación de base de pruebas, migraciones y comprobación de consistencia de Alembic aprobadas. |
| Frontend | 2 pruebas aprobadas. |
| Lint y build del frontend | Aprobados. El build incluye `tsc -b`; el paso independiente de typecheck es condicional. |
| Cobertura | No se publicó una medición de cobertura en esa ejecución. |
| Recorrido completo en navegador y arranque limpio de Compose | No ejecutados en esta revisión. |

Fuentes: [log backend](https://github.com/annaluzserena/postgrados_frlp/actions/runs/47850592602/job/146737924435), [log frontend](https://github.com/annaluzserena/postgrados_frlp/actions/runs/47850592602/job/146737923816), [.github/workflows/ci.yml](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/.github/workflows/ci.yml) y [frontend/package.json](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/frontend/package.json).

Estos resultados acreditan la ejecución concreta del CI consultado; no garantizan ausencia de errores en todos los escenarios ni reemplazan la demostración final.

## 5. Pendientes de cierre y trazabilidad

Las acciones siguientes se proponen para el cierre documental y técnico. No representan compromisos ya aceptados ni asignaciones históricas.

| Acción | Evidencia o motivo | Estado / responsable |
|---|---|---|
| Completar capítulos del manual | Gestión docente/notificaciones y seguimiento de graduación conservan campos de plantilla. | Pendiente documental; asignación a confirmar por el equipo. |
| Completar acuerdos y rotación en Team Charter | El archivo conserva nombres, firmas y tabla de roles sin completar. | Pendiente documental; revisión conjunta. |
| Reconciliar marcas del backlog | Hay criterios marcados como completos sobre recálculo diario del semáforo y correo al pasar a rojo; las tareas del backend examinadas no acreditan ese circuito. | Verificar implementación y pruebas o ajustar las marcas. |
| Revisar PRs abiertos | PRs [#11](https://github.com/annaluzserena/postgrados_frlp/pull/11), [#26](https://github.com/annaluzserena/postgrados_frlp/pull/26), [#49](https://github.com/annaluzserena/postgrados_frlp/pull/49), [#50](https://github.com/annaluzserena/postgrados_frlp/pull/50) y [#53](https://github.com/annaluzserena/postgrados_frlp/pull/53) abiertos al consultar. | Confirmar necesidad de integrar, actualizar o cerrar; no asumir que todo su alcance sigue faltando. |
| Adjuntar cobertura con alcance definido | CI aprobado sin reporte global de cobertura. | Pendiente de acreditar. |
| Registrar la prueba final del sistema | Arranque limpio, inscripción con PDFs, permisos por rol y recepción de notificaciones. | Pendiente de evidencia en este registro. |
| Confirmar tag/release de entrega | Referencias remotas observadas: `v0.0.1` a `v0.0.5`. | Acordar identificación de la versión final. |
| Incorporar retrospectivas si existen | No se identificó un documento específico en la copia examinada. | Verificar otros registros de GitHub antes de concluir que no se realizaron. |

Fuentes de pendientes: [docs/MANUAL_USUARIO.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docs/MANUAL_USUARIO.md), [onboarding/TEAM_CHARTER.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/onboarding/TEAM_CHARTER.md), [docs/BACKLOG.md](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/docs/BACKLOG.md), [backend/src/shared/tareas/programador.py](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/shared/tareas/programador.py) y [backend/src/seguimiento_graduacion/application/consultar_semaforo.py](https://github.com/annaluzserena/postgrados_frlp/blob/78ee46ac8e08999ee2128179dbe26d40d1364c51/backend/src/seguimiento_graduacion/application/consultar_semaforo.py).

## 6. Organización del seguimiento a partir de este corte

Para mantener trazabilidad, se propone registrar cada pendiente en un issue con responsable confirmado, criterio de aceptación, fecha acordada y enlace al PR correspondiente. Un issue debe cerrarse cuando exista evidencia de integración y validación, no únicamente por la apertura de una rama.

Las revisiones pueden distribuirse de forma explícita entre integrantes, evitando que la tarea dependa siempre de las mismas cuentas. Cuando un cambio afecta varios módulos, conviene documentar el contrato acordado, los permisos y las pruebas de integración requeridas.



## 7. Cierre del registro

El repositorio muestra aportes integrados de los seis integrantes, una distribución desigual de la actividad de review y sucesivas tareas de integración, pruebas y documentación. El estado técnico comprobable al corte incluye CI aprobado y pendientes de cierre que requieren confirmación o documentación adicional.

**Fuentes:** enlaces a PRs incluidos en las tablas, [código de referencia](https://github.com/annaluzserena/postgrados_frlp/tree/78ee46ac8e08999ee2128179dbe26d40d1364c51), [CI #31](https://github.com/annaluzserena/postgrados_frlp/actions/runs/47850592602) y [tags](https://github.com/annaluzserena/postgrados_frlp/tags). El estado de los PRs y los conteos puede cambiar después de la fecha de corte.
