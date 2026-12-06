import { useState, useEffect, useCallback } from 'react';
import type { Notificacion } from '../types/notificacion.types';

interface UseNotificacionesReturn {
  notificaciones: Notificacion[];
  loading: boolean;
  marcarLeido: (id: string) => void;
  marcarTodosLeidos: () => void;
  eliminar: (id: string) => void;
  refetch: () => void;
}

export function useNotificaciones(
  usuarioId: string,
  mock?: Notificacion[],
): UseNotificacionesReturn {
  const [notificaciones, setNotificaciones] = useState<Notificacion[]>(mock ?? []);
  const [loading, setLoading] = useState(!mock);

  // Carga inicial
  useEffect(() => {
    if (mock) return;

    let cancelled = false;

    const cargar = async () => {
      try {
        // Cuando el backend esté listo:
        // const res = await fetch(`/api/notificaciones?usuarioId=${usuarioId}`);
        // const data: Notificacion[] = await res.json();
        // if (!cancelled) setNotificaciones(data);
      } catch (err) {
        console.error('Error cargando notificaciones:', err);
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    cargar();

    return () => {
      cancelled = true;
    };
  }, [usuarioId, mock]);

  // Actualización manual
  const fetchNotificaciones = useCallback(async () => {
    if (mock) return;

    setLoading(true);

    try {
      // Cuando el backend esté listo:
      // const res = await fetch(`/api/notificaciones?usuarioId=${usuarioId}`);
      // const data: Notificacion[] = await res.json();
      // setNotificaciones(data);
    } catch (err) {
      console.error('Error cargando notificaciones:', err);
    } finally {
      setLoading(false);
    }
  }, [mock]);

  const marcarLeido = useCallback((id: string) => {
    setNotificaciones(prev =>
      prev.map(n => n.id === id ? { ...n, read: true } : n)
    );
    // TODO: PATCH /api/notificaciones/:id/leer
  }, []);

  const marcarTodosLeidos = useCallback(() => {
    setNotificaciones(prev => prev.map(n => ({ ...n, read: true })));
    // TODO: PATCH /api/notificaciones/leer-todas
  }, []);

  const eliminar = useCallback((id: string) => {
    setNotificaciones(prev => prev.filter(n => n.id !== id));
    // TODO: DELETE /api/notificaciones/:id
  }, []);

  return {
    notificaciones,
    loading,
    marcarLeido,
    marcarTodosLeidos,
    eliminar,
    refetch: fetchNotificaciones,
  };
}