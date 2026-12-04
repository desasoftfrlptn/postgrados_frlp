# Manual de Usuario — Gestión Documental

## 1. Objetivo

El módulo de Gestión Documental permite adjuntar, consultar, descargar y revisar la documentación asociada a un legajo de posgrado.

Los archivos se reciben en formato PDF y pasan por controles de seguridad antes de ser almacenados.

## 2. Carga de documentación

Durante el proceso de inscripción, el aspirante accede al apartado **Documentos requeridos** y selecciona los archivos correspondientes a cada requisito.

También puede volver a adjuntar documentación desde la consulta del estado del legajo cuando un documento fue observado o marcado como faltante.

### Requisitos de los archivos

- El formato admitido es PDF.
- El tamaño máximo permitido es de 5 MB por archivo.
- El PDF debe poder abrirse y contener al menos una página.
- No se admiten archivos protegidos con contraseña.

La interfaz realiza controles iniciales de formato y tamaño. El servidor vuelve a validar el archivo antes de almacenarlo.

## 3. Validaciones de seguridad

La carga se procesa en el backend mediante una secuencia de verificaciones. El archivo no se almacena hasta superar los controles.

### 3.1. Identificación del tipo real — Magic bytes

El backend utiliza la biblioteca `python-magic` para identificar el tipo MIME real del contenido del archivo, leyendo sus primeros 2048 bytes.

El sistema no confía únicamente en la extensión ni en el nombre informado por el usuario.

El tipo detectado debe ser `application/pdf`. Si el contenido no corresponde a un PDF, la carga se rechaza.

### 3.2. Validación de estructura PDF

Luego se utiliza `pypdf` para comprobar que el archivo tenga una estructura PDF válida.

Se verifican las siguientes condiciones:

- Que el documento pueda ser leído correctamente.
- Que no esté protegido mediante contraseña.
- Que contenga al menos una página.

Si el archivo está dañado, no es válido, está cifrado o no contiene páginas, el servidor rechaza la carga.

### 3.3. Análisis antivirus — ClamAV

Una vez validada la estructura, el backend envía el contenido del archivo a **ClamAV** para realizar un análisis antivirus.

El servicio se comunica mediante un socket de red. En el entorno Docker del proyecto se configura utilizando:

- Host: `clamav`
- Puerto: `3310`

El resultado del análisis determina el comportamiento:

- **Archivo limpio (`OK`):** puede continuar el proceso de almacenamiento.
- **Archivo infectado (`FOUND`):** se rechaza la carga.
- **Antivirus no disponible o sin respuesta válida:** se bloquea la carga y se informa que no fue posible verificar el archivo.

El sistema adopta un criterio de seguridad: si no puede completar el análisis antivirus, no permite almacenar el documento.

### 3.4. Cálculo del hash SHA-256

Después de superar las validaciones, el backend calcula el hash SHA-256 del contenido del archivo.

El resultado se registra en el campo `checksum_sha256` de la entidad `Documento`, junto con el tamaño y los demás metadatos.

Este valor permite identificar el contenido del archivo mediante una huella digital.

### 3.5. Almacenamiento privado

Los documentos aprobados por las validaciones se guardan fuera del directorio público del frontend, dentro del volumen privado configurado para el backend.

El nombre físico del archivo se genera mediante un UUID, evitando utilizar directamente el nombre proporcionado por el usuario.

La organización interna del almacenamiento contempla:

- Cohorte.
- Legajo.
- Archivo identificado mediante UUID.

El nombre original saneado se conserva como metadato para su identificación y descarga.

La ruta interna de almacenamiento no se expone en las respuestas de la API.

## 4. Consulta y descarga de documentos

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

## 5. Revisión documental

El coordinador puede revisar los documentos asociados a un legajo y realizar las siguientes acciones:

- **Aprobar:** el documento queda en estado `APROBADO`.
- **Observar:** queda en estado `OBSERVADO` y se debe indicar un motivo.
- **Marcar faltante:** queda en estado `FALTANTE` y se debe indicar un motivo.

Las observaciones permiten informar al aspirante qué debe corregir o volver a adjuntar.

Cuando se carga una nueva versión, el sistema conserva el archivo anterior y su registro histórico. El listado muestra la versión vigente de cada tipo documental.

## 6. Mensajes y errores posibles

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

## 7. Consideraciones de seguridad

- Los documentos se almacenan en un volumen privado del backend.
- No se publican rutas directas de acceso a los archivos.
- Las descargas requieren autorización sobre el legajo.
- Se valida el contenido real del archivo y no solamente su extensión.
- Se ejecuta un análisis antivirus antes del almacenamiento.
- Se registra el hash SHA-256 y los metadatos del documento.
- Si falla el registro en la base de datos después de guardar el archivo, el backend intenta eliminar el archivo para evitar dejar documentos sin registro asociado.

## 8. Componentes técnicos involucrados

| Componente | Responsabilidad |
|---|---|
| `gestion_documental/presentation/router.py` | Endpoints de carga, consulta, revisión y descarga. |
| `gestion_documental/application/services.py` | Lógica de aplicación y registro de documentos. |
| `gestion_documental/infrastructure/storage.py` | Validación PDF, Magic bytes, ClamAV, SHA-256 y almacenamiento. |
| `gestion_documental/infrastructure/orm_models.py` | Modelo y metadatos de documentos. |
| `gestion_documental/presentation/schemas.py` | Esquemas de respuesta y revisión. |

## 9. Pruebas de validación

El módulo cuenta con pruebas automatizadas para verificar:

- Aceptación de un PDF válido.
- Rechazo de un PDF corrupto.
- Rechazo de un PDF cifrado.
- Aceptación de un archivo que ClamAV informa como limpio.
- Rechazo de un archivo detectado como infectado.
- Rechazo de la carga cuando ClamAV no está disponible.
- Control de permisos para consultar y descargar documentos.

Estas pruebas permiten comprobar que las validaciones de seguridad se apliquen antes de permitir el almacenamiento y acceso a los archivos.