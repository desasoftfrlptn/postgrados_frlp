# Manual de Usuario — Sistema de Posgrado

**UTN Facultad Regional La Plata** · Versión 1.0 · Diciembre 2026

Este manual explica cómo usar el Sistema de Posgrado desde el punto de vista de cada
tipo de usuario. No describe la instalación técnica ni el código: para levantar el
sistema o correr los tests, ver [`onboarding/GUIA_RAPIDA_CORE.md`](../onboarding/GUIA_RAPIDA_CORE.md).

---

## 1. ¿Qué hace el sistema?

El Sistema de Posgrado digitaliza el circuito completo de una carrera de posgrado:

1. El **aspirante** se inscribe y sube su documentación.
2. La **coordinación** revisa, observa, aprueba y matricula.
3. El **estudiante** cursa seminarios y sigue su avance.
4. El **docente** carga las notas finales de sus seminarios.
5. El **CPR** registra el trabajo final (TFI o tesis).
6. La **conducción** monitorea el riesgo académico y las estadísticas.

El sistema incluye el **Core** (inscripción, legajo digital, workflow y búsqueda) y
los módulos **B** (carga académica), **C** (seguimiento de graduación) y **D**
(analytics y reportes).

---

## 2. Roles y accesos

| Rol | Puede… | Entra a |
|---|---|---|
| **Aspirante** (sin cuenta) | Inscribirse, subir documentos, seguir su trámite y corregirlo | `/wizard/inicio` y `/tramite/<token>` |
| **Estudiante** | Ver su avance, seminarios, semáforo y trabajo final | `/alumno/miAvance` (con su link de trámite) |
| **Coordinación** | Gestionar inscripciones, legajos, seminarios, semáforo y estadísticas | `/conduccion` |
| **Dirección de Posgrado** | Ver y exportar la información, sin acciones de escritura | `/conduccion` |
| **Docente** | Ver sus seminarios y cargar notas finales | `/docente/misCursos` |
| **CPR** | Buscar legajos y registrar o editar TFI/Tesis | `/cpr` |

El **rol lo define el backend** a partir del usuario que inicia sesión. El selector
de rol de la pantalla de login es solo orientativo.

### Credenciales de demostración

| Rol | Email | Contraseña |
|---|---|---|
| Coordinación | `admin@fenix.test` | `Admin1234!` |
| Dirección | `direccion@fenix.test` | `Direccion1234!` |
| Docente | `docente@fenix.test` | `Docente1234!` |
| CPR | `cpr@fenix.test` | `Cpr1234!` |

> Son usuarios de desarrollo. **No deben usarse en producción.**

---

## 3. Direcciones del sistema

| Servicio | URL |
|---|---|
| Aplicación | http://localhost:8081 |
| Documentación de la API (Swagger) | http://localhost:8000/api/docs |
| Correos de prueba (MailHog) | http://localhost:8025 |

---

## 4. Guía del aspirante — inscripción

### 4.1 Comenzar

1. Entrar a la aplicación y presionar **Comenzar inscripción**.
2. Elegir la **carrera** a la que se postula.
3. Completar los datos mínimos: **tipo y número de documento**, **email**, **nombre**
   y **apellido**.
4. Presionar **Continuar**.

Si la inscripción está cerrada o no hay carreras cargadas, el sistema muestra
**"Inscripción no disponible"** y no permite avanzar (BR-009).

> Se admiten hasta **2 carreras por persona y cohorte** (BR-001).

### 4.2 Los cuatro pasos

El formulario se completa en cuatro pasos. Se puede **guardar y retomar después**:
cada paso se guarda al avanzar.

**Paso 1 — Datos personales**

- Nombre(s) y Apellido(s).
- Tipo y número de documento (DNI de 7 u 8 dígitos, o pasaporte).
- Nacionalidad y fecha de nacimiento (formato `DD/MM/AAAA`).
- Indicación de discapacidad, si corresponde.

**Paso 2 — Contacto y residencia**

- Teléfono celular (obligatorio) y teléfono fijo (opcional).
- Correo electrónico (obligatorio) y correo alternativo (opcional).
- País, provincia, localidad, calle, número, piso/depto y código postal.

**Paso 3 — Antecedentes y motivaciones**

- Título de grado, institución y año de graduación.
- Título de posgrado, si posee.
- Carrera a la que se inscribe (se muestra, no se edita).
- Motivación: **mínimo 50 caracteres**.
- Si trabaja en el área de la carrera y cómo conoció la propuesta.

**Paso 4 — Documentación y archivos**

- Subir los documentos en **PDF** (máximo **5 MB** cada uno).
- Los documentos se guardan **apenas se eligen**; no hace falta presionar "Guardar".
- Los documentos marcados con `*` son obligatorios para enviar la inscripción.
- Se puede **ver** un documento subido antes de enviar.
- Si se solicita beca, se agrega el formulario de beca correspondiente.

Documentos que puede pedir el sistema:

| Documento | ¿Cuándo? |
|---|---|
| Formulario de inscripción | Siempre |
| DNI | Siempre |
| Título de grado | Siempre |
| Partida de nacimiento | Siempre |
| CUIT/CUIL | Siempre |
| Título de posgrado | Si declaró un posgrado |
| Formulario de beca | Si solicitó beca (30 % o 100 %) |

### 4.3 Enviar la inscripción

1. En el paso 4, presionar **Enviar**.
2. Si falta algún dato o documento, el sistema lo indica en rojo y no deja enviar.
3. Al enviar correctamente, el trámite pasa a **Pendiente**.

### 4.4 Seguir el trámite

- Al comenzar la inscripción se envía por email un **link de seguimiento personal**.
- También se puede volver desde el inicio con **Ver mi inscripción** (en el mismo
  navegador donde se empezó).
- La página del trámite muestra el **estado**, la **documentación**, el **historial**
  y, si corresponde, la **observación de la coordinación**.
- Si el trámite quedó **Observado**, se puede **Corregir y reenviar**.

> Guardar el link: es la única forma de volver al trámite desde otro dispositivo.
> El link no requiere usuario ni contraseña.

### 4.5 Emails que recibe el aspirante

- Confirmación con el link de seguimiento al iniciar.
- Aviso al enviar la inscripción.
- Aviso con el texto de la observación, si la coordinación observa el legajo.
- Aviso de aprobación, rechazo o matriculación.

---

## 5. Guía del estudiante — Mi Avance

El estudiante entra a **Mi Avance** desde el link de su trámite. No necesita
usuario ni contraseña.

La pantalla tiene cuatro pestañas:

| Pestaña | Contenido |
|---|---|
| **Resumen** | Porcentaje de seminarios obligatorios aprobados, semáforo y estado del legajo |
| **Seminarios** | Código, nombre, horas, tipo, nota y estado de cada seminario |
| **TFI / Tesis** | Tipo, título, director y estado de aprobación del CPR |
| **Alertas** | Semáforo en riesgo, seminarios adeudados y trabajo final pendiente |

El **semáforo** indica el riesgo académico:

| Color | Significado |
|---|---|
| 🟢 Verde | Sin riesgo: avanza en tiempo y forma |
| 🟡 Amarillo | Riesgo moderado: cursada demorada o materias adeudadas |
| 🔴 Rojo | Riesgo alto: requiere intervención de la coordinación |

El cálculo se actualiza automáticamente todos los días.

---

## 6. Guía de la coordinación — portal de conducción

Ingresar con `admin@fenix.test` en **Iniciar sesión (personal de posgrado)**.

### 6.1 Abrir o cerrar la inscripción

En la pantalla principal del portal:

1. Elegir la **cohorte** en el selector superior.
2. Usar **Abrir inscripción** o **Cerrar inscripción**.

Solo la coordinación puede hacerlo (BR-009). Mientras está cerrada, los aspirantes
ven "Inscripción no disponible".

### 6.2 Bandeja de legajos

La bandeja muestra, para la cohorte elegida:

- Un **resumen por estado**: en carga, pendientes, en revisión, observados,
  aprobados, activos, rechazados, vencidos y bajas.
- La **lista de inscriptos** paginada (15 por página).

**Buscar**: escribir DNI, apellido, email o número de legajo. La búsqueda se aplica
automáticamente al dejar de escribir (mínimo 2 caracteres).

**Filtrar** por:

- Estado.
- Carrera.
- Beca (con beca / sin beca).

**Exportar a Excel**: descarga un `.xlsx` con las columnas del SRS, usando los mismos
filtros de la búsqueda (máximo 500 filas).

### 6.3 Revisar un legajo

1. Hacer clic en un legajo de la lista.
2. Ver los datos del aspirante, el formulario y la documentación.
3. Presionar **Ver** en un documento para abrirlo en otra pestaña.

Acciones disponibles según el estado:

| Acción | Efecto |
|---|---|
| **Tomar para revisión** | Pasa el legajo a **En revisión** |
| **Observar** | Pasa a **Observado** y envía el texto de la observación por email |
| **Aprobar** | Pasa a **Completado** y asigna el **número de legajo** |
| **Rechazar** | Pasa a **Rechazado**, con motivo |
| **Matricular** | Pasa a **Estudiante activo** y notifica |
| **Dar de baja** | Pasa a **Baja**, con motivo |

El número de legajo tiene el formato **`AA-CCC-NNN`** (por ejemplo `27-001-005`).

### 6.4 Vencimiento de reservas (BR-005)

Las reservas de legajos aprobados vencen a los **30 días**. La tarea corre todos los
días a las **3:00** y avisa a la coordinación. También se puede forzar desde Swagger
con `POST /legajos/vencer-reservas`.

### 6.5 Seminarios (Módulo B)

En **Seminarios** se pueden:

- Ver los seminarios por carrera.
- Crear un seminario indicando nombre, código, horas cátedra, si es obligatorio y
  el docente asignado.
- Consultar los inscriptos y sus notas.

### 6.6 Semáforo y legajos en riesgo (Módulo C)

- **Semáforo**: lista los legajos activos con su color de riesgo.
- **En riesgo**: muestra solo los legajos en rojo y permite **Exportar Excel**.
- Se puede marcar un legajo como **verde manual** y luego restaurar el cálculo
  automático.

El semáforo se recalcula todos los días a las **2:00**. Cuando un legajo pasa a
**rojo**, se envía un email de alerta a la coordinación.

### 6.7 Estadísticas (Módulo D)

En **Estadísticas** se muestran:

- Indicadores globales.
- Comparativa de las últimas 3 cohortes.
- Legajos por estado y por tipo de carrera.
- Retención y desgranamiento por cohorte.

Se puede filtrar por **tipo de carrera** y **Exportar Excel**. El archivo incluye una
hoja de metadatos con los filtros aplicados y el usuario que exportó.

---

## 7. Guía de la Dirección de Posgrado

La Dirección ingresa con `direccion@fenix.test` y ve **las mismas pantallas que la
coordinación en modo solo lectura**:

- Puede consultar la bandeja, los legajos, el semáforo, las estadísticas y exportar.
- **No** puede abrir/cerrar la inscripción ni ejecutar acciones del workflow.

---

## 8. Guía del docente

Ingresar con `docente@fenix.test`.

1. En **Mis cursos** se listan los seminarios asignados al docente.
2. Seleccionar un seminario para abrir su **planilla**.
3. Cargar la **nota final** de cada estudiante inscripto.
4. Guardar los cambios.

Regla de aprobación (BR-003): **nota mayor o igual a 4 aprueba** el seminario.

La planilla de asistencia queda fuera del alcance mínimo del módulo.

---

## 9. Guía del CPR

El CPR (Comisión de Posgrado y Relacionadas) ingresa con `cpr@fenix.test`.

1. En **Gestión de Tesis y Trabajos Finales**, buscar un legajo por apellido, nombre,
   documento o número de legajo.
2. Presionar **Registrar TFI** o **Editar TFI**.
3. Completar tipo de trabajo, título, director y datos de aprobación.
4. Guardar.

Solo el CPR puede cargar o modificar estos datos (BR-004). El CPR **no** accede a la
bandeja completa de legajos: solo ve los datos mínimos necesarios para su tarea.

---

## 10. Estados del legajo

| Estado | Significado |
|---|---|
| **Borrador** | El aspirante empezó el formulario y aún no envió |
| **Pendiente** | Inscripción enviada, esperando revisión |
| **En revisión** | La coordinación tomó el legajo para revisarlo |
| **Observado** | Tiene observaciones; el aspirante debe corregir y reenviar |
| **Completado** | Documentación aprobada; ya tiene número de legajo |
| **Activo** | Matriculado como estudiante activo |
| **Vencido** | Reserva de 30 días vencida sin matriculación |
| **Rechazado** | Inscripción rechazada |
| **Baja** | Estudiante dado de baja |
| **Graduado** | Completó seminarios y trabajo final |

Flujo principal:

```
Borrador → Pendiente → En revisión → Completado → Activo → Graduado
                │            │
                └→ Observado ┘  (el aspirante corrige y reenvía)
```

---

## 11. Preguntas frecuentes

**No encuentro mi inscripción.**
Usá el link de seguimiento que llegó por email. Si lo perdiste, la coordinación puede
buscarte por DNI o email en la bandeja.

**El sistema dice "Inscripción no disponible".**
La cohorte está cerrada o no hay carreras cargadas. La coordinación debe abrir la
inscripción.

**No puedo subir un documento.**
Verificá que sea un **PDF real** de hasta **5 MB**. El sistema valida el contenido del
archivo, no solo la extensión.

**No puedo enviar la inscripción.**
Revisá los campos y documentos marcados en rojo. La motivación debe tener al menos
**50 caracteres** y los documentos obligatorios deben estar completos.

**No recibo los emails.**
En desarrollo, abrí MailHog en http://localhost:8025. Si `EMAIL_MODO=simulado`, los
correos solo se registran en el log del backend.

**¿Puedo inscribirme en dos carreras?**
Sí, hasta **2 carreras por persona y cohorte** (BR-001).

**¿Quién puede ver mis documentos?**
Solo el aspirante (con su link) y la coordinación/dirección desde el portal. Las
descargas están protegidas y auditadas.
