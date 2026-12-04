# ADR-001: Gestión de secretos y remediación del historial Git

## Información general

- Fecha: 01/12/2026
- Responsable: Ursula Martina Lazzaro
- Proyecto: Sistema de Gestión de Posgrados - UTN FRLP
- Estado: Aceptado e implementado en ramas y etiquetas,
  con referencias históricas residuales.
- Área: Seguridad, arquitectura y gestión de configuración.

## 1. Contexto

Durante la devolución de la defensa del proyecto del
24/11/2026, la cátedra identificó una API key de Calendarific
expuesta en el historial de Git.

Aunque el archivo .env había sido eliminado de la versión
actual del proyecto, su contenido continuaba disponible
en commits anteriores.

La eliminación de un archivo mediante un commit convencional
no garantiza la eliminación de su contenido histórico.

La situación requirió la rotación de la credencial,
la reescritura del historial y la incorporación de medidas
preventivas para evitar nuevas exposiciones.

## 2. Problema identificado

La auditoría inicial permitió identificar:

- Un archivo .env versionado históricamente.
- Una API key histórica de Calendarific.
- 129 commits cuyo archivo .env contenía dicha clave.
- Siete ramas remotas.
- Otras variables de configuración potencialmente sensibles.

Los 129 commits corresponden a versiones del repositorio
que contenían la clave, no necesariamente a modificaciones
directas de la credencial.

La presencia de variables de SMTP, JWT y base de datos
también fue identificada. Su validez y necesidad de
rotación deben evaluarse con los responsables correspondientes.

## 3. Decisión de arquitectura

Se decidió:

1. Rotar la API key de Calendarific.
2. No incorporar la nueva credencial al repositorio.
3. Eliminar la configuración obsoleta de Calendarific.
4. Eliminar el archivo .env del historial de Git.
5. Reemplazar el valor histórico de la API key en archivos
   y mensajes de commits.
6. Reescribir las siete ramas del repositorio.
7. Mantener los archivos .env exclusivamente en entornos
   locales o mecanismos seguros de configuración.
8. Utilizar archivos .env.example sin credenciales reales.
9. Documentar las verificaciones y limitaciones del proceso.

La eliminación de la configuración de Calendarific se
relaciona con el reemplazo del proveedor de feriados
por ArgentinaDatos, que no requiere dicha API key.

## 4. Alternativas consideradas

### 4.1 Eliminar únicamente el archivo .env

Alternativa descartada.

No elimina las versiones anteriores del archivo ni
las credenciales almacenadas en commits históricos.

### 4.2 Rotar únicamente la API key

Alternativa insuficiente para el requerimiento de la cátedra.

La rotación reduce el riesgo de utilización de la
credencial anterior, pero no elimina su presencia histórica.

### 4.3 Rotar y reescribir el historial

Alternativa seleccionada.

Permite retirar la credencial de las ramas y etiquetas
del repositorio, conservando el contenido funcional
del proyecto.

## 5. Procedimiento realizado

### 5.1 Rotación de credenciales

El 01/12/2026 se realizó la rotación de la API key
desde el panel de administración de Calendarific.

La nueva clave no fue incorporada al repositorio.

La comprobación independiente de la invalidación
de la clave anterior queda pendiente de registrar.

### 5.2 Protección de archivos de entorno

Se verificó que .gitignore excluye:

- .env
- src/frontend/.env
- src/backend/.env

También se eliminó la variable obsoleta de Calendarific
del archivo .env.example.

### 5.3 Preparación del repositorio

Se creó una copia independiente mediante git clone --mirror
para evitar modificaciones sobre el repositorio de trabajo.

Se registraron las referencias originales de las ramas
y etiquetas antes de iniciar la reescritura.

### 5.4 Purga del historial

Se utilizó git-filter-repo, versión 2.47.0.

El procedimiento incluyó:

- Eliminación histórica del archivo .env.
- Reemplazo del valor de la credencial comprometida.
- Reemplazo de posibles apariciones en mensajes.
- Limpieza de objetos históricos innecesarios.
- Verificación de integridad del repositorio.

Las credenciales no fueron impresas en consola
ni incorporadas a esta documentación.

### 5.5 Publicación

Se realizó un push atómico utilizando force-with-lease
con los identificadores originales de las ramas.

Antes de publicar, se comprobó que las referencias
remotas no habían cambiado desde el inicio del proceso.

Las siete ramas fueron actualizadas correctamente.

## 6. Resultados obtenidos

| Indicador | Resultado |
|---|---:|
| Commits procesados | 285 |
| Commits reescritos | 280 |
| Commits resultantes en la copia limpia | 283 |
| Ramas conservadas | 7 de 7 |
| Objetos auditados en ramas y etiquetas | 4173 |
| Objetos con la API key en ramas y etiquetas | 0 |
| Errores de integridad Git | 0 |
| Objetos auditados incluyendo todas las referencias | 4442 |
| Objetos residuales con la API key | 3 |

## 7. Verificación de conservación del código

Se compararon los árboles de archivos de las ramas
originales con las ramas resultantes.

| Rama | Resultado |
|---|---|
| main | Contenido idéntico |
| rama-ursula | Contenido idéntico |
| rama-jony | Contenido idéntico |
| rama-julian | Contenido idéntico |
| rama-matias | Contenido idéntico |
| backend | Únicamente eliminación de .env |
| docs/configuracion-inicial | Únicamente eliminación de .env |

La comparación no detectó modificaciones adicionales
en el contenido funcional de las ramas.

## 8. Verificación posterior a la publicación

Se realizó una nueva clonación desde GitHub.

Se comprobó:

- Existencia de las siete ramas.
- Integridad del repositorio mediante git fsck --full.
- Ausencia del archivo .env en el historial de ramas
  y etiquetas.
- Ausencia del valor histórico de la API key en los
  4173 objetos alcanzables desde ramas y etiquetas.

## 9. Limitaciones y riesgo residual

GitHub conserva referencias históricas asociadas
a los siguientes Pull Requests:

- refs/pull/1/head
- refs/pull/2/head
- refs/pull/3/head

La auditoría de todas las referencias identificó
tres objetos que todavía contienen la clave anterior.

Estas referencias son administradas por GitHub y
no fueron modificadas mediante el push de las ramas.

No se solicitó una intervención adicional a GitHub Support.

Por lo tanto, se considera completada la limpieza de
ramas y etiquetas, pero no una eliminación absoluta
de todas las referencias históricas del servidor.

La rotación de la credencial constituye la principal
medida de mitigación frente a su posible reutilización.

## 10. Consecuencias de la decisión

### Positivas

- Eliminación de la credencial de las ramas activas.
- Conservación del contenido funcional.
- Reducción del riesgo de exposición de secretos.
- Mejora de la gestión de configuración.
- Evidencia verificable del procedimiento realizado.

### Negativas

- Modificación de los identificadores de commits.
- Necesidad de actualizar los clones de los integrantes.
- Posible persistencia de referencias históricas externas.
- Necesidad de revisar otras credenciales potencialmente
  expuestas en el archivo .env original.

## 11. Medidas preventivas

Se establecen las siguientes pautas:

- No versionar archivos .env con credenciales reales.
- Mantener archivos .env.example con valores de ejemplo.
- No incorporar secretos directamente al código fuente.
- No almacenar secretos en variables VITE_ del frontend,
  dado que pueden quedar expuestos al navegador.
- Utilizar mecanismos seguros de configuración.
- Revisar los cambios antes de ejecutar git commit.
- Incorporar controles de detección de secretos en CI.
- Rotar inmediatamente cualquier credencial expuesta.
- Evitar merges desde copias anteriores a la purga.
- Coordinar cualquier futura reescritura del historial.

La actualización de los clones de todos los integrantes
y la incorporación de controles automáticos deben
confirmarse como acciones de seguimiento.

## 12. Criterios de aceptación

- [x] Rotación de la API key.
- [x] Eliminación del archivo .env de ramas y etiquetas.
- [x] Reescritura y publicación de las siete ramas.
- [x] Verificación de integridad del repositorio.
- [x] Verificación de conservación del código.
- [x] Auditoría de ausencia de la clave en ramas y etiquetas.
- [x] Documentación del riesgo residual.
- [ ] Confirmación independiente de invalidación de la clave.
- [ ] Confirmación de actualización de clones del equipo.
- [ ] Evaluación de otras credenciales potencialmente expuestas.
- [ ] Resolución de referencias históricas residuales.

## 13. Referencias

- GitHub: Removing sensitive data from a repository.
  https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository

- Git Filter Repo.
  https://github.com/newren/git-filter-repo

- Calendarific.
  https://calendarific.com/

- ArgentinaDatos.
  https://argentinadatos.com/
