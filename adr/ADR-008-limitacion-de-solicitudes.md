# ADR-008: Limitacion de solicitudes

- **Estado:** Implementado; requiere aprobacion del equipo
- **Fecha:** 2026-11-16
- **Autor:** Equipo de desarrollo (por completar)
- **Revisores:** Pendiente

## Contexto

El formulario publico de inscripcion puede recibir trafico automatizado. El
SRS establece un maximo de 10 envios por direccion IP por hora. La
implementacion incluye una dependencia reutilizable de ventana fija, un
contador persistido en PostgreSQL y una respuesta HTTP 429. La dependencia esta
conectada al formulario publico y a los endpoints sensibles de autenticacion.

## Opciones evaluadas

### Opcion A: Ventana fija en PostgreSQL

- **Ventajas:** estado compartido por procesos y sin un servicio adicional; la
  operacion atomica evita incrementos perdidos.
- **Desventajas:** cada solicitud agrega una escritura y el limite puede
  reiniciarse en el borde entre ventanas.

### Opcion B: Contador en memoria del proceso

- **Ventajas:** no agrega escrituras a la base.
- **Desventajas:** cada proceso mantiene un contador distinto y se pierde al
  reiniciar.

### Opcion C: Servicio distribuido dedicado

- **Ventajas:** escala el conteo sin cargar la base relacional.
- **Desventajas:** agrega infraestructura y operacion para el volumen previsto
  del MVP.

## Decision implementada

Uso un contador compartido en PostgreSQL con ventana fija para el MVP. Para
`POST /api/v1/legajos`, el limite implementado es **10 solicitudes por IP en una
hora**, de acuerdo con NFR-S06. Al exceder el limite, la dependencia responde
con HTTP 429 y `Retry-After`.

La clave persistida se guarda como hash y debe incluir el alcance de la ruta.
Cada endpoint usa un alcance distinto para evitar que sus contadores interfieran
entre si. Ademas del formulario, el control protege:

- `POST /api/v1/auth/login`: 10 intentos por minuto;
- `POST /api/v1/auth/recuperar-contrasena`: 5 solicitudes por hora;
- `POST /api/v1/auth/restablecer-contrasena`: 5 intentos por hora.

Los limites de autenticacion son configurables. La limpieza de ventanas vencidas
se ejecuta diariamente junto con la tarea de mantenimiento de reservas.

## Consecuencias

### Positivas

- El estado de limite se comparte entre instancias que usan la misma base.
- El MVP evita incorporar Redis u otro servicio dedicado.
- El limite puede variar por alcance sin duplicar la implementacion.

### Negativas y trade-offs

- Las solicitudes limitadas siguen generando actividad en la base.
- La ventana fija permite rafagas alrededor del cambio de hora de ventana.
- La IP observada puede ser la del proxy si la aplicacion esta detras de uno.

## Riesgos y mitigaciones

| Riesgo | Mitigacion |
|---|---|
| Limite no aplicado a una ruta sensible | Conectar explicitamente la dependencia y probar el umbral y la respuesta 429 |
| IP de origen incorrecta tras un proxy | Confiar cabeceras de proxy solo desde proxies configurados y de confianza |
| Acumulacion de contadores vencidos | Ejecutar la limpieza diaria y monitorear su resultado |
| Cambio de ventana permite trafico en rafaga | Evaluar ventana deslizante si el riesgo o volumen lo requieren |

## Pendientes de implementacion

Hacer configurable el limite del formulario publico y verificar como se obtiene
la IP real en cada entorno de despliegue. Debo configurar proxies de confianza y
monitorear la cantidad de respuestas 429 y de contadores eliminados.

## Verificacion

Pruebo el umbral y la respuesta HTTP 429 de los endpoints con SQLite. En
PostgreSQL verifico la actualizacion atomica del contador con
`ON CONFLICT DO UPDATE` bajo concurrencia.

## Revision

Revisar ante aumento de trafico, despliegue con multiples proxies o
incorporacion de un servicio de conteo distribuido.
