import { useState, useEffect, useCallback, useRef } from "react";
import type { EstudianteRiesgo } from "./useEstudiantesEnRiesgo";
import type { LogCambioSemaforo } from "../types/semaforo.types";
import type { Notificacion } from "@/AlertasNotificaciones/types/notificacion.types";
import { ejecutarRecalculoSemaforoDiario } from "../services/recalcularSemaforo";

const STORAGE_KEY_ESTUDIANTES = "fenix_estudiantes_semaforo";
const STORAGE_KEY_LOGS = "fenix_semaforo_logs";
const STORAGE_KEY_ULTIMA_EJECUCION = "fenix_semaforo_ultima_ejecucion";

function leerJSON<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch (error) {
    console.error(`Error al leer "${key}" de localStorage:`, error);
    return fallback;
  }
}

function guardar(key: string, valor: string): void {
  try {
    localStorage.setItem(key, valor);
  } catch (error) {
    console.error(`Error al guardar "${key}" en localStorage:`, error);
  }
}

const fechaDeHoy = () => new Date().toISOString().split("T")[0]; // YYYY-MM-DD

export function useSemaforoTareaProgramada(
  estudiantesIniciales: EstudianteRiesgo[],
  onNuevaNotificacion?: (notificaciones: Notificacion[]) => void
) {
  // Lo guardado en localStorage tiene prioridad sobre los datos iniciales (mock / React Query).
  // Los iniciales se derivan en el render; no hace falta copiarlos al estado con un effect.
  const [estudiantesLocales, setEstudiantesLocales] = useState<EstudianteRiesgo[] | null>(() => {
    const guardados = leerJSON<EstudianteRiesgo[]>(STORAGE_KEY_ESTUDIANTES, []);
    return Array.isArray(guardados) && guardados.length > 0 ? guardados : null;
  });
  const estudiantes = estudiantesLocales ?? estudiantesIniciales;

  const [logs, setLogs] = useState<LogCambioSemaforo[]>(() =>
    leerJSON<LogCambioSemaforo[]>(STORAGE_KEY_LOGS, [])
  );

  const [ultimaEjecucion, setUltimaEjecucion] = useState<string | null>(() => {
    try {
      return localStorage.getItem(STORAGE_KEY_ULTIMA_EJECUCION);
    } catch {
      return null;
    }
  });

  const [ejecutando, setEjecutando] = useState(false);

  // Guarda el día de la última corrida en una ref: se actualiza de forma síncrona,
  // así StrictMode (doble effect) o un re-render no dispara la tarea dos veces el mismo día.
  const ultimaFechaRef = useRef<string | null>(ultimaEjecucion?.split("T")[0] ?? null);

  // Sincronizar con localStorage (sistema externo: acá un effect sí corresponde)
  useEffect(() => {
    if (estudiantes.length > 0) {
      guardar(STORAGE_KEY_ESTUDIANTES, JSON.stringify(estudiantes));
    }
  }, [estudiantes]);

  useEffect(() => {
    guardar(STORAGE_KEY_LOGS, JSON.stringify(logs));
  }, [logs]);

  const ejecutarTareaProgramadaAhora = useCallback(() => {
    setEjecutando(true);

    try {
      const resultado = ejecutarRecalculoSemaforoDiario(estudiantes);
      // Se marca "hoy" aunque fechaEjecucion venga en otro formato, para no reintentar en bucle
      ultimaFechaRef.current = fechaDeHoy();
      setEstudiantesLocales(resultado.estudiantesActualizados);
      setLogs((prev) => [...resultado.logsCreados, ...prev]);
      setUltimaEjecucion(resultado.fechaEjecucion);
      guardar(STORAGE_KEY_ULTIMA_EJECUCION, resultado.fechaEjecucion);

      // US-C-004: Notificar alertas generadas
      if (resultado.notificacionesGeneradas.length > 0) {
        onNuevaNotificacion?.(resultado.notificacionesGeneradas);
      }
    } catch (error) {
      console.error("Error al ejecutar la tarea programada del semáforo:", error);
    } finally {
      setEjecutando(false);
    }
  }, [estudiantes, onNuevaNotificacion]);

  // Tarea diaria: corre una vez por día al haber estudiantes cargados.
  // Se agenda con un timeout en lugar de llamarla directo: así el setState ocurre
  // en un callback y no de forma síncrona dentro del effect (set-state-in-effect).
  // El cleanup cancela la corrida pendiente si el effect se re-ejecuta (StrictMode,
  // cambio de estudiantes), por lo que la tarea no se duplica.
  useEffect(() => {
    if (estudiantes.length === 0) return;
    if (ultimaFechaRef.current === fechaDeHoy()) return;

    const timeoutId = setTimeout(ejecutarTareaProgramadaAhora, 0);
    return () => clearTimeout(timeoutId);
  }, [estudiantes, ejecutarTareaProgramadaAhora]);

  const asignarVerdeManual = useCallback(
    (estudianteId: string, motivo: string = "Asignado manualmente por coordinador") => {
      const estudiante = estudiantes.find((est) => est.id === estudianteId);
      if (!estudiante) return;

      const nuevoLog: LogCambioSemaforo = {
        id: `log-manual-${Date.now()}`,
        estudianteId: estudiante.id,
        estudianteNombre: estudiante.nombre,
        estadoAnterior: estudiante.estado,
        estadoNuevo: "verde",
        timestamp: new Date().toISOString(),
        motivo: `BR-008 (Manual): ${motivo}`,
        esManual: true,
      };

      // Dos actualizaciones independientes: ningún setState dentro de otro updater
      setEstudiantesLocales(
        estudiantes.map((est) =>
          est.id === estudianteId ? { ...est, estado: "verde" as const } : est
        )
      );
      setLogs((prev) => [nuevoLog, ...prev]);
    },
    [estudiantes]
  );

  return {
    estudiantes,
    logs,
    ultimaEjecucion,
    ejecutando,
    ejecutarTareaProgramadaAhora,
    asignarVerdeManual,
  };
}
