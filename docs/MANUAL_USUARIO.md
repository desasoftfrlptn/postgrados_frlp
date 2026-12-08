# Manual de usuario del Sistema de Posgrado
UTN Facultad Regional La Plata

Este manual guía a aspirantes, estudiantes, docentes y personal de Coordinación en el uso del sistema. Los capítulos con la indicación **Completar por** incluyen campos entre corchetes para reemplazar con los pasos y mensajes de la aplicación.

## Índice

1. [Instalación y acceso](#1-instalación-y-acceso)
2. [Cohortes e inscripciones](#2-cohortes-e-inscripciones)
3. [Inscripción, beca y matriculación](#3-inscripción-beca-y-matriculación)
4. [Gestión documental y estadísticas](#4-gestión-documental-y-estadísticas)
5. [Seminarios y planilla de asistencia](#5-seminarios-y-planilla-de-asistencia)
6. [Gestión docente y notificaciones](#6-gestión-docente-y-notificaciones)
7. [Seguimiento de graduación](#7-seguimiento-de-graduación)

## 1. Instalación y acceso

**Completado por Anna Luz Serena.**

### 1.1. Requisitos previos

El sistema puede ejecutarse de dos maneras: mediante Docker Compose (opción recomendada para una puesta en marcha rápida y reproducible) o levantando cada componente localmente.

Para la ejecución local se necesita:

- **Python** y **uv**, para administrar el entorno y las dependencias del backend.
- **Node.js** y **pnpm**, para instalar las dependencias y ejecutar el frontend.
- **PostgreSQL**, como motor de base de datos.
- **Git**, para obtener el código fuente.
- **Docker y Docker Compose**, únicamente si se elige la modalidad de ejecución contenerizada.

> **Importante:** utilizar las versiones indicadas en los archivos de configuración del repositorio. No publicar ni compartir el archivo `.env` ni sus credenciales; cada entorno debe configurar sus propias variables.

### 1.2. Iniciar todo el sistema con Docker Compose (recomendado)

1. Clonar el repositorio y abrir una terminal en el directorio raíz del proyecto.
    ```bash
    git clone git@github.com:annaluzserena/postgrados_frlp.git
    ```
2. Verificar que Docker Desktop (o el servicio Docker equivalente) esté iniciado.
3. Crear el archivo `.env` a partir del ejemplo provisto (`.env.example`) y completar los valores correspondientes.
    ```bash
    cp .env.example .env
    ```
4. Ejecutar:

   ```bash
   docker compose up --build
   ```

   Si las imágenes ya están construidas y no se necesitan reconstruir, puede utilizarse `docker compose up`.

5. Esperar a que los servicios terminen de iniciar. La primera ejecución puede demorar más porque Docker debe descargar o construir las imágenes y preparar los servicios.
6. Abrir la aplicación en el navegador:

   - **Frontend:** `http://localhost:5173`
   - **Documentación interactiva de la API (entorno de desarrollo):** `http://localhost:8000/docs`
   - **MailHog:** `http://localhost:8025`

   **Pantalla de inicio del frontend en el puerto 5173**
   ![Pantalla de inicio del frontend en el puerto 5173](pantallas/Pantalla_Inicio_Frontend.png)

   **Pantalla de documentación autogenerada de la api en el puerto 8000**
   ![Pantalla de documentación autogenerada de la api en el puerto 8000](pantallas/Pantalla_Documentación_API.png)

   **Pantalla de MailHog en el puerto 8025**
   ![Pantalla de MailHog en el puerto 8025](pantallas/Pantalla_MailHog.png)

Para detener los servicios, volver a la terminal donde se ejecuta Docker Compose y presionar `Ctrl + C`. También puede utilizarse `docker compose down` desde otra terminal ubicada en la raíz del proyecto.

> `docker compose down` detiene y elimina los contenedores, pero no elimina los volúmenes persistentes. No utilizar `docker compose down -v` salvo que se quiera borrar también la información persistida de la base de datos.

### 1.3. Ejecución local sin Docker

Esta modalidad requiere iniciar PostgreSQL por separado y ejecutar backend y frontend en terminales independientes.

**Backend (FastAPI):**

1. Abrir una terminal en el directorio `backend`.
2. Instalar/sincronizar las dependencias declaradas por el proyecto:

   ```bash
   uv sync
   ```

3. Configurar las variables de entorno local en el archivo `.env`.
4. Aplicar las migraciones de base de datos:

   ```bash
   uv run alembic upgrade head
   ```

5. Correr la seed con datos de prueba:

   ```bash
   uv run python -m scripts.seed
   ```

6. Iniciar la API:

   ```bash
   uv run -m src.main
   ```

**Frontend (React):**

1. Abrir otra terminal en el directorio `frontend`.
2. Instalar las dependencias:

   ```bash
   pnpm install
   ```

3. Iniciar el servidor de desarrollo:

   ```bash
   pnpm dev
   ```

4. Abrir en el navegador la dirección `http://localhost:5173`.

### 1.4. Iniciar sesión

1. Abrir la dirección del frontend indicada en el apartado anterior.
2. En la pantalla inicial, completar los campos de Email y Contraseña con alguna de las credenciales de la seed. Por ejemplo: `coordinador.demo@ejemplo.com` y `CoordinadorDemo2026!`. Cambiar la palabra coordinador por el rol al que se quiera acceder, como cpr, estudiante, docente, admin.
3. Presionar el botón `Ingresar`.
4. Si los datos son válidos, el sistema redirige al panel correspondiente al rol de la cuenta.

Si las credenciales son incorrectas, revisar los datos ingresados y volver a intentarlo. El sistema mostrará un mensaje de `Credenciales inválidas`.

#### 1.4.1 Flujo alternativo - Recuperar contraseña

1. Presionar el texto `¿Olvidaste tu contraseña?`.
2. En la ventana emergente, completar el campo de Email con el correo electrónico que registraste.
3. Presionar el botón `Enviar`.

**Pantalla de recuperación de contraseña**
![Pantalla de recuperación de contraseña](pantallas/Pantalla_Recuperar_Contraseña.png)

> El aspirante que todavía no es estudiante no necesita una cuenta de usuario para iniciar la preinscripción: accede mediante el enlace de inscripción generado por Coordinación. La activación de una cuenta de estudiante se realiza posteriormente, cuando se habilita la matrícula y se comparte el enlace de activación correspondiente.
> La recuperación de contraseña no se encuentra implementada en el backend.

### 1.5. Acceso según el rol

Las opciones disponibles dependen del rol asociado a la cuenta. La documentación funcional distingue, entre otros, los siguientes perfiles:

| Rol | Acceso y responsabilidad general |
|---|---|
| **Coordinación** | Gestiona cohortes y períodos de inscripción, consulta y revisa legajos, administra el proceso de admisión y realiza las acciones habilitadas para la coordinación. |
| **Administración (`ADMIN`)** | Accede a las funciones de administración y configuración del sistema que tenga habilitadas. |
| **Docente** | Accede a los seminarios que tiene asignados y a las funciones académicas habilitadas para registrar o consultar información. No debe acceder a seminarios de otros docentes. |
| **Estudiante** | Accede a la información propia, incluido **Mi legajo**, una vez activada su cuenta. |
| **CPR** | Puede crear y modificar los datos de tesis/TFI que corresponden a la Comisión de Posgrado Regional. |


### 1.6. Configurar y consultar los períodos de inscripción

La apertura y el cierre de los períodos de inscripción son responsabilidad del usuario con permisos de **Coordinación**.

1. Navegar hacia la sección principal `Panel`.
2. Si hay un período activo, puede seleccionar `Cerrar período de inscripción` para cerrarlo. Apretar `Configurar nuevo período` para crear uno nuevo en la cohorte actual.
3. Seleccionar la fecha de apertura y la fecha de cierre (opcional).
4. Apretar el botón de `Guardar` para guardar los cambios, o `Cancelar`.

Un período está vigente cuando la fecha y hora actuales se encuentran dentro del intervalo configurado y el período está habilitado/abierto. Si no existe un período vigente para la cohorte actual, al intentar ingresar por un enlace de inscripción se informa que la inscripción está cerrada, y cuál será la próxima apertura, si corresponde.

**Sección de configuración de períodos de inscripción**
![Sección de configuración de períodos de inscripción](pantallas/Control_De_Inscripción.png)

**Ventana de configuración de un nuevo período**
![Ventana de configuración de un nuevo período](pantallas/Ventana_Configurar_Periodo.png)

### 1.7. Cerrar sesión

Para salir de la cuenta, seleccionar `Cerrar sesión` en el panel lateral izquierdo en la parte inferior, o en las opciones de la sección de la derecha si es estudiante. Una vez finalizada la sesión, el sistema vuelve a la pantalla de login. Si se necesita ingresar nuevamente a una sección privada, será necesario iniciar sesión otra vez.

**Ubicación del botón de cerrar sesión para usuarios con panel**
![Ubicación del botón de cerrar sesión para usuarios con panel](pantallas/Cerrar_Sesion_Panel.png)

**Ubicación del botón de cerrar sesión para estudiantes**
![Ubicación del botón de cerrar sesión para estudiantes](pantallas/Cerrar_Sesion_Estudiante.png)


## 2. Cohortes e inscripciones

**Responsable del flujo documentado — Gomez Gago Aaron**

1. Como integrante de Coordinación, desde **Enlaces de acceso**, seleccione  **Inscripción** como **Tipo de enlace**.
2. En **Cohorte**, se pueden visualizar las cohortes precargadas del sistema, incluyendo aquellas con inscripción cerrada, las cuales no se pueden seleccionar.
3. Con una cohorte abierta, al completar el formulario de inscripción con un mismo DNI:
    - **Dos carreras distintas:** El sistema permite registrar hasta **2 carreras diferentes** para un mismo DNI dentro de la misma cohorte, generando un legajo independiente por cada carrera seleccionada.
    - **Carrera duplicada:** Si se intenta volver a inscribir el mismo DNI en una carrera ya registrada en esa cohorte, la operación es rechazada con el mensaje: *"No se pudo enviar la inscripción: Ya existe una inscripción con este DNI para esta carrera en la cohorte actual"*.
    - **Exceso del límite permitido:** Si una persona ya posee 2 carreras inscriptas en la cohorte e intenta enviar una tercera inscripción con el mismo DNI, el sistema bloquea el registro y muestra: *"No se pudo enviar la inscripción: El DNI ya alcanzó el límite máximo de 2 carreras en esta cohorte"*.

**Nota:** En la versión actual no existe una pantalla específica de cohortes que permita la creación de una nueva cohorte, completar sus datos o habilitar/deshabilitar la inscripción de la misma.


[Implementación de cohortes](https://github.com/annaluzserena/postgrados_frlp/commit/2623069) · [Prueba del DNI](https://github.com/annaluzserena/postgrados_frlp/commit/51450ad)

## 3. Inscripción, beca y matriculación

**Responsable del flujo documentado — Nardulli Ornela**

### Generar el enlace de inscripción

1. Como integrante de Coordinación, abrí **Enlaces de acceso** y elegí **Inscripción**.
2. Seleccioná una cohorte y un período abierto, y completá los datos del destinatario.
3. Presioná **Generar enlace** y después **Copiar enlace**. Compartilo con la persona aspirante.

### Completar el formulario y pedir una beca

1. Abrí el enlace de inscripción y completá **Datos Personales**. Si necesitás una beca, marcá **Solicito beca**, elegí el tipo y adjuntá el **Formulario de solicitud de beca (PDF)**.
2. En **Datos Académicos**, elegí uno o dos tipos de carrera, seleccioná una carrera para cada tipo y completá los datos solicitados.
3. En **Documentación**, adjuntá los PDF disponibles. Para la revisión se requiere DNI, título de grado, partida de nacimiento, constancia de CUIT/CUIL y formulario de preinscripción firmado. Si pediste una beca, también se requiere su formulario.
4. En **Confirmar Inscripción**, revisá el resumen. Si necesitás corregir un dato, volvé al paso correspondiente. Si recuperaste un borrador, volvé a adjuntar los documentos y el formulario de beca, si corresponde.
5. Enviá la solicitud y revisá qué carreras quedaron registradas. Si aparece **Inscripción registrada con pendientes**, leé el aviso y contactá a Coordinación para completar lo que falte.

### Revisar el legajo y activar la matrícula

1. Como integrante de Coordinación, ingresá en **Inscriptos**, buscá el legajo y abrí su detalle. Podés descargar una copia con **Exportar PDF**.
2. En **Enlaces de acceso**, elegí **Seguimiento** y seleccioná el legajo. Compartí el enlace generado para que la persona aspirante pueda consultar su estado y adjuntar documentos faltantes u observados cuando la pantalla lo habilite.
3. Con un legajo en **Pendiente** y la documentación obligatoria completa, usá **Enviar a revisión**. Cuando figure **En revisión**, presioná **Aprobar** para que pase a **Completado** y se le asigne un número de legajo.
4. En **Completado**, usá **Activar matrícula**. Copiá el enlace que aparece y compartilo con el estudiante para que elija su contraseña. Después de iniciar sesión, el estudiante puede consultar **Mi legajo**.

**Para validar antes de publicar el manual.** El alta actual crea el legajo en **Borrador**, y el panel muestra **Enviar solicitud**, pero el backend de esta rama no permite ese cambio desde el panel. Verificar el paso a **Pendiente** y la salida de **Observado** en la versión integrada.


## 4. Gestión documental y estadísticas

**Completada por Solange Rodrigo.**

| Parte del recorrido | Descripción del procedimiento |
|---|---|
| Adjuntar y reemplazar documentos | Desde el formulario de inscripción o la pantalla de seguimiento del legajo, localizar el apartado de documentación y seleccionar el documento correspondiente. Presionar la opción para adjuntar el archivo y elegir un PDF desde el dispositivo. Una vez finalizada la carga, comprobar que el documento aparece asociado al legajo. Para reemplazarlo, seleccionar un nuevo archivo y realizar nuevamente la carga. |
| Validaciones de PDF y ClamAV | El sistema admite archivos PDF de hasta 5 MB. Al adjuntar un documento, verifica que el formato real corresponda a un PDF, que el archivo pueda abrirse correctamente, que no esté protegido con contraseña y que contenga al menos una página. Además, se realiza un análisis de seguridad mediante ClamAV para detectar posibles amenazas. Si el archivo supera el tamaño permitido, se debe comprimir o generar una versión más liviana. Si tiene contraseña, se debe guardar una copia sin protección. Si el archivo está dañado o no puede verificarse, se debe generar nuevamente. Si el antivirus no está disponible, el sistema bloquea la carga hasta poder realizar el análisis. |
| Revisar y descargar | Desde el legajo del aspirante, ingresar al apartado de documentación para consultar los archivos adjuntos. Seleccionar el documento para revisarlo y utilizar la opción de descarga cuando sea necesario. Después de verificar su contenido, actualizar su estado según corresponda: Pendiente de revisión, Aprobado, Observado o Faltante. Si se observa un documento, indicar qué debe corregirse para que pueda ser reemplazado. |
| Consultar desgranamiento | Ingresar al apartado de estadísticas y localizar el gráfico de desgranamiento. Consultar los datos correspondientes a cada cohorte para observar la evolución de los estudiantes durante su trayectoria académica. El gráfico permite identificar diferencias entre la cantidad de estudiantes que comienzan y los que continúan o finalizan el recorrido, facilitando la detección de posibles abandonos y el análisis de la permanencia estudiantil. |

## Los requisitos de carga y seguridad están respaldados por la implementación que realizaste: validación de PDF, límite de 5 MB, comprobación con pypdf y análisis mediante ClamAV.

[Gestión documental ya publicada por Solange](https://github.com/annaluzserena/postgrados_frlp/blob/2cadb17677c09d951bc86ddf1b2bbc0dbcc6255a/docs/MANUAL_USUARIO.md) · [Gráfico de desgranamiento](https://github.com/annaluzserena/postgrados_frlp/commit/a56a552)


### Gestión documental

#### 1. Objetivo

El módulo de Gestión Documental permite adjuntar, consultar, descargar y revisar la documentación asociada a un legajo de posgrado.

Los archivos se reciben en formato PDF y pasan por controles de seguridad antes de ser almacenados.

#### 2. Carga de documentación

Durante el proceso de inscripción, el aspirante accede al apartado **Documentos requeridos** y selecciona los archivos correspondientes a cada requisito.

También puede volver a adjuntar documentación desde la consulta del estado del legajo cuando un documento fue observado o marcado como faltante.

##### Requisitos de los archivos

- El formato admitido es PDF.
- El tamaño máximo permitido es de 5 MB por archivo.
- El PDF debe poder abrirse y contener al menos una página.
- No se admiten archivos protegidos con contraseña.

La interfaz realiza controles iniciales de formato y tamaño. El servidor vuelve a validar el archivo antes de almacenarlo.

#### 3. Validaciones de seguridad

La carga se procesa en el backend mediante una secuencia de verificaciones. El archivo no se almacena hasta superar los controles.

##### 3.1. Identificación del tipo real — Magic bytes

El backend utiliza la biblioteca `python-magic` para identificar el tipo MIME real del contenido del archivo, leyendo sus primeros 2048 bytes.

El sistema no confía únicamente en la extensión ni en el nombre informado por el usuario.

El tipo detectado debe ser `application/pdf`. Si el contenido no corresponde a un PDF, la carga se rechaza.

##### 3.2. Validación de estructura PDF

Luego se utiliza `pypdf` para comprobar que el archivo tenga una estructura PDF válida.

Se verifican las siguientes condiciones:

- Que el documento pueda ser leído correctamente.
- Que no esté protegido mediante contraseña.
- Que contenga al menos una página.

Si el archivo está dañado, no es válido, está cifrado o no contiene páginas, el servidor rechaza la carga.

##### 3.3. Análisis antivirus — ClamAV

Una vez validada la estructura, el backend envía el contenido del archivo a **ClamAV** para realizar un análisis antivirus.

El servicio se comunica mediante un socket de red. En el entorno Docker del proyecto se configura utilizando:

- Host: `clamav`
- Puerto: `3310`

El resultado del análisis determina el comportamiento:

- **Archivo limpio (`OK`):** puede continuar el proceso de almacenamiento.
- **Archivo infectado (`FOUND`):** se rechaza la carga.
- **Antivirus no disponible o sin respuesta válida:** se bloquea la carga y se informa que no fue posible verificar el archivo.

El sistema adopta un criterio de seguridad: si no puede completar el análisis antivirus, no permite almacenar el documento.

##### 3.4. Cálculo del hash SHA-256

Después de superar las validaciones, el backend calcula el hash SHA-256 del contenido del archivo.

El resultado se registra en el campo `checksum_sha256` de la entidad `Documento`, junto con el tamaño y los demás metadatos.

Este valor permite identificar el contenido del archivo mediante una huella digital.

##### 3.5. Almacenamiento privado

Los documentos aprobados por las validaciones se guardan fuera del directorio público del frontend, dentro del volumen privado configurado para el backend.

El nombre físico del archivo se genera mediante un UUID, evitando utilizar directamente el nombre proporcionado por el usuario.

La organización interna del almacenamiento contempla:

- Cohorte.
- Legajo.
- Archivo identificado mediante UUID.

El nombre original saneado se conserva como metadato para su identificación y descarga.

La ruta interna de almacenamiento no se expone en las respuestas de la API.

#### 4. Consulta y descarga de documentos

Los documentos se consultan desde el legajo correspondiente.

El backend permite obtener el listado de documentos vigentes y descargar cada archivo mediante un endpoint específico.

**Descarga:**

`GET /api/v1/documentos/{documento_id}/download`

La descarga no se realiza mediante una URL pública al archivo físico. Antes de entregar el PDF, el backend verifica la identidad y los permisos del solicitante sobre el legajo.

Pueden acceder:

- El coordinador.
- El estudiante titular del legajo.
- El usuario con una sesión de seguimiento autorizada para ese legajo.

Si el solicitante no tiene autorización, el sistema rechaza la operación.

#### 5. Revisión documental

El coordinador puede revisar los documentos asociados a un legajo y realizar las siguientes acciones:

- **Aprobar:** el documento queda en estado `APROBADO`.
- **Observar:** queda en estado `OBSERVADO` y se debe indicar un motivo.
- **Marcar faltante:** queda en estado `FALTANTE` y se debe indicar un motivo.

Las observaciones permiten informar al aspirante qué debe corregir o volver a adjuntar.

Cuando se carga una nueva versión, el sistema conserva el archivo anterior y su registro histórico. El listado muestra la versión vigente de cada tipo documental.

#### 6. Mensajes y errores posibles

| Situación | Respuesta del sistema |
|---|---|
| Archivo vacío | Se informa que el archivo está vacío. |
| Archivo mayor a 5 MB | Se rechaza por superar el límite permitido. |
| Contenido que no es PDF | Se rechaza por formato inválido. |
| PDF dañado o ilegible | Se informa que el documento no es válido. |
| PDF protegido con contraseña | Se rechaza el documento. |
| PDF sin páginas | Se solicita un documento con al menos una página. |
| Archivo detectado como malware | ClamAV bloquea la carga. |
| ClamAV no disponible | Se bloquea la carga hasta poder verificar el archivo. |
| Usuario sin permisos | Se rechaza la consulta o descarga. |

#### 7. Consideraciones de seguridad

- Los documentos se almacenan en un volumen privado del backend.
- No se publican rutas directas de acceso a los archivos.
- Las descargas requieren autorización sobre el legajo.
- Se valida el contenido real del archivo y no solamente su extensión.
- Se ejecuta un análisis antivirus antes del almacenamiento.
- Se registra el hash SHA-256 y los metadatos del documento.
- Si falla el registro en la base de datos después de guardar el archivo, el backend intenta eliminar el archivo para evitar dejar documentos sin registro asociado.

#### 8. Componentes técnicos involucrados

| Componente | Responsabilidad |
|---|---|
| `gestion_documental/presentation/router.py` | Endpoints de carga, consulta, revisión y descarga. |
| `gestion_documental/application/services.py` | Lógica de aplicación y registro de documentos. |
| `gestion_documental/infrastructure/storage.py` | Validación PDF, Magic bytes, ClamAV, SHA-256 y almacenamiento. |
| `gestion_documental/infrastructure/orm_models.py` | Modelo y metadatos de documentos. |
| `gestion_documental/presentation/schemas.py` | Esquemas de respuesta y revisión. |

#### 9. Pruebas de validación

El módulo cuenta con pruebas automatizadas para verificar:

- Aceptación de un PDF válido.
- Rechazo de un PDF corrupto.
- Rechazo de un PDF cifrado.
- Aceptación de un archivo que ClamAV informa como limpio.
- Rechazo de un archivo detectado como infectado.
- Rechazo de la carga cuando ClamAV no está disponible.
- Control de permisos para consultar y descargar documentos.

Estas pruebas permiten comprobar que las validaciones de seguridad se apliquen antes de permitir el almacenamiento y acceso a los archivos.

## 5. Seminarios y planilla de asistencia

**Responsable del flujo documentado — Nardulli Ornela**

1. Abrí **Seminarios** y usá **Buscar por nombre**. Seleccioná un seminario para abrir su planilla.
2. Para dar de alta uno nuevo, desde una cuenta de Coordinación o Administración elegí **Crear seminario**. Ingresá nombre, código, horas cátedra y correo de la cuenta docente. Elegí si es optativo u obligatorio e indicá, si corresponde, la fecha límite de notas. Presioná **Guardar seminario** y abrí el enlace de la confirmación.
3. Desde la planilla, Coordinación o Administración puede elegir **Programar clase**, seleccionar una fecha y pulsar **Guardar fecha**.
4. Cuando la columna de la clase habilite la acción, indicá si fue dictada. Si se dictó, marcá a quienes estuvieron presentes y comprobá que aparezca **Cambios guardados**. El porcentaje de asistencia se calcula sobre las clases dictadas.
5. Usá **Descargar Excel** para obtener la planilla.



## 6. Gestión docente y notificaciones

**Responsable del flujo documentado — Fernandes Facundo**

### 6.1. Consultar el seminario y cargar asistencia como docente

1. Iniciá sesión con una cuenta docente (por ejemplo `docente.demo@ejemplo.com`) y entrá en **Seminarios**.
2. En el listado aparecen **solo los seminarios que tenés asignados**. Podés filtrarlos con **Buscar por nombre**. Si intentás abrir un seminario de otro docente, el sistema rechaza el acceso.
3. Seleccioná un seminario para abrir su planilla de asistencia, con un renglón por estudiante inscripto y una columna por clase programada.
4. Las clases las programa Coordinación o Administración. En cada columna, cuando la clase ya pasó, indicá si **Se dictó** o **No se dictó**. No se puede confirmar como dictada una clase con fecha futura.
5. En las clases dictadas, marcá a quienes estuvieron presentes. Cada cambio se guarda en el momento y aparece **Cambios guardados**. Si destildás a alguien, queda como ausente.
6. La última columna muestra el porcentaje de asistencia de cada estudiante, calculado solo sobre las clases dictadas.
7. Con **Descargar Excel** obtenés la planilla con apellido, nombre, email, carrera, una columna por clase dictada (P/A) y el porcentaje.

| Situación | Respuesta del sistema |
|---|---|
| Marcar asistencia en una clase no confirmada como dictada | Se rechaza: primero hay que indicar que la clase se dictó. |
| Confirmar como dictada una clase con fecha futura | Se rechaza. |
| Programar dos clases el mismo día en el mismo seminario | Se rechaza por fecha repetida. |
| Docente que intenta programar una clase | No tiene permiso: lo hace Coordinación o Administración. |
| Docente que abre un seminario que no es suyo | No tiene permiso. |

### 6.2. Recordatorio de carga de notas

- El sistema revisa todos los días a las **09:00** los seminarios que tienen **fecha límite de notas** cargada.
- Si faltan **48 horas o menos** para esa fecha y todavía hay estudiantes sin nota final, le manda un correo al **docente del seminario** con el nombre del seminario, cuántos estudiantes quedan sin nota, la fecha límite y un enlace a la planilla.
- El aviso se repite cada día mientras se cumplan esas condiciones. Deja de enviarse cuando se cargan todas las notas o cuando pasa la fecha límite.
- Al recibirlo, el docente debe entrar a la planilla del seminario y completar las notas antes del vencimiento.

> La fecha límite de notas se indica al crear el seminario (ver capítulo 5). Si no se carga, no se envía recordatorio.

### 6.3. Avisos por cambio de estado de la inscripción

Cada vez que Coordinación cambia el estado de un legajo, el sistema le envía un correo a la **persona aspirante** (al email que cargó en la inscripción) en estos casos:

| Nuevo estado | Asunto del correo | Qué incluye |
|---|---|---|
| **Pendiente** | Recibimos tu inscripción | Nombre, carrera y fecha. |
| **Observado** | Tu legajo tiene observaciones | El comentario que escribió Coordinación indicando qué corregir. Al pasar un legajo a Observado, el comentario es obligatorio. |
| **Completado** | ¡Tu inscripción fue aprobada! | Nombre, carrera y número de legajo asignado. |

Los demás cambios de estado no envían correo. Si el servidor de correo falla, el cambio de estado igual queda guardado.

> Para probar el correo en desarrollo, abrí un legajo en borrador desde Coordinación y elegí **Enviar solicitud**. Al quedar pendiente, se envía la confirmación a la dirección registrada en el legajo. Con la configuración de MailHog, el mensaje aparece en `http://localhost:8025`.

Para entregar a buzones reales, configurá en el `.env` el `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER` y `SMTP_PASSWORD` de tu proveedor SMTP y usá un `EMAIL_FROM` autorizado por ese proveedor. Usá `SMTP_SECURITY=starttls` si el proveedor indica STARTTLS (habitualmente puerto 587) o `SMTP_SECURITY=tls` si indica TLS implícito (habitualmente puerto 465). Si el correo incluye enlaces, configurá `FRONTEND_URL` con la URL que pueden abrir los destinatarios. Aplicá los cambios con `docker compose up -d backend`. Para ejecutar el backend fuera de Docker con MailHog, usá `SMTP_HOST=127.0.0.1` y `SMTP_PORT=1025`.

> En la versión actual el alta crea el legajo en **Borrador**. El correo de **Pendiente** se envía recién cuando el legajo pasa a ese estado (ver la nota del capítulo 3).

### 6.4. Vencimiento de la reserva de vacante

- Cuando un legajo queda en **Completado**, la vacante queda reservada por **30 días corridos** para que se active la matrícula.
- Todos los días a las **03:00** el sistema revisa los legajos en Completado. Si pasaron 30 días o más sin activar la matrícula, el legajo pasa automáticamente a **Vencido**.
- Por cada legajo vencido, se envía un correo a **todos los usuarios de Coordinación**, con el nombre de la persona, la carrera, el número de legajo, la fecha en que quedó completado y la fecha de vencimiento.
- El cambio queda registrado en la auditoría como realizado por el sistema.

[Carga de asistencia](https://github.com/annaluzserena/postgrados_frlp/commit/c10699c) · [Recordatorio de notas](https://github.com/annaluzserena/postgrados_frlp/commit/72145f8) · [Avisos por cambio de estado](https://github.com/annaluzserena/postgrados_frlp/commit/459f2b3) · [Vencimiento de reservas](https://github.com/annaluzserena/postgrados_frlp/commit/0fb3b6a) · [Tareas diarias](https://github.com/annaluzserena/postgrados_frlp/commit/cfd6542)
## 7. Seguimiento de graduación

**Responsable del flujo documentado — Belén Martí**

### Buscar y abrir un legajo

1. Iniciá sesión con una cuenta de **Coordinación** o **CPR** y elegí **Inscriptos** en el menú.
2. En **Buscar por apellido**, escribí el apellido del estudiante. Con una cuenta de CPR, ingresá al menos tres letras para aplicar la búsqueda. Con una cuenta de Coordinación también podés usar **Buscar por DNI**.
3. Ubicá al estudiante en la lista y elegí **Ver legajo**. Se abre su ficha. En la vista de CPR vas a ver el nombre, la carrera, la cohorte y el número de legajo si está asignado.

### Registrar y consultar un trabajo final

1. Con una cuenta de **CPR**, abrí el legajo del estudiante desde **Inscriptos**. Si el legajo está activo y todavía no tiene un trabajo final registrado, presioná **Trabajo final**.
2. En **Alta de Trabajo Final / Tesis**, elegí el **Tipo** entre **Trabajo Final Integrador**, **Maestría** y **Doctorado**. Completá **Título**, **Director**, **Fecha CPR** y **N.º Resolución**. Si corresponde, completá **Codirector**.
3. Presioná **Guardar**. Si el registro se guardó, el formulario se cierra y los datos aparecen en **Trabajo final**. Si se muestra un error, revisá los campos indicados y volvé a presionar **Guardar**.
4. Para consultar un trabajo guardado, volvé a abrir el legajo desde **Inscriptos**. CPR ve los datos en **Trabajo final** y Coordinación los ve en **Trabajo Final**.

### Consultar el semáforo de graduación

1. Con una cuenta de **Coordinación**, entrá en **Inscriptos** y elegí **Ver legajo** en la fila del estudiante.
2. Localizá **Semáforo** en el detalle. Allí se muestra el color registrado para el legajo. **ROJO** identifica a quienes aparecen en **Estudiantes en riesgo**. También pueden figurar **AMARILLO** o **VERDE**.

### Consultar y exportar el listado de estudiantes en riesgo

1. Con una cuenta de **Coordinación**, elegí **Estadísticas** en el menú. En **Estadísticas de cohorte**, seleccioná **En riesgo** para abrir **Estudiantes en riesgo**.
2. Consultá **Apellido y nombre**, **Carrera**, **Fecha de inscripción** y **Semáforo**. El listado reúne los legajos con semáforo **ROJO**, ordenados por apellido y nombre. Las columnas **Seminarios adeudados** y **Días sin avance** muestran **No disponible**.
3. Si hay varias páginas, usá **Anterior** y **Siguiente**. Si querés descargar el listado completo, presioná **Exportar todos a Excel**. La descarga incluye todas las páginas.

[Prueba del flujo de seguimiento](https://github.com/annaluzserena/postgrados_frlp/commit/37d25b4)

## Anexo de cierre para el equipo

| Responsable | Evidencia de cierre |
|---|---|
| Nardulli  Ornela | [Pruebas de frontend del flujo de coordinación](#pruebas-de-frontend-del-flujo-de-coordinación). |
| Anna Luz Serena | **Completar por Anna Luz Serena.** [Agregar enlace a la ejecución exitosa de CI con backend, PostgreSQL y pytest; indicar el resultado de las pruebas y agregar el enlace al tag/release final (`v1.0` o el nombre efectivamente publicado). Si corresponde, incluir también evidencia de que `docker compose up` inicia correctamente los servicios.] |
| Facundo Fernandes | [Pruebas de integración con PostgreSQL real](../backend/tests/integration/test_carga_academica_db.py): 5 casos de asistencia y planilla (flujo completo, upsert, reglas de clases, IDOR y permisos BR-007). Corren en el CI con `TEST_DATABASE_URL`. Ejecución local con base real: 375 passed. | 

### Pruebas de frontend del flujo de coordinación

**Responsable — Ornela Nardulli**

| Caso | Qué verifica la prueba |
|---|---|
| Legajo pendiente con beca y sin formulario | Con el resto de los documentos obligatorios aprobados, aparece el aviso de documentación incompleta, el botón queda deshabilitado y el frontend no solicita el cambio de estado. |
| Activación de matrícula | Al presionar **Activar matrícula** en un legajo completado, el frontend solicita una sola vez el cambio a **Activo** y muestra el enlace de activación devuelto por el servidor. |

Las pruebas están en [Workflow.test.tsx](../frontend/src/dashboard-coordinador/components/Workflow.test.tsx). Para ejecutarlas, abrí una terminal en `frontend`, instalá las dependencias con `npm ci` y ejecutá `npm test`. Las pruebas simulan las respuestas de la API y se ejecutan sin levantar el backend.
