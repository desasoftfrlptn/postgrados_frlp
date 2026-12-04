
// Página responsable de generar y descargar reportes de los seminarios del docente.

import { useEffect, useState } from "react";
import { api } from "../../../../shared/api/client";
import { useAuth } from "../../../manejo-sesion/useAuth";
import {
  exportarSeminarioExcel,
  type AlumnoSeminarioExcel,
  type AsistenciaSeminarioExcel,
  type TipoReporteSeminario,
} from "../utils/exportarSeminarioExcel";

interface SeminarioDocente {
  id: string;
  nombre: string;
  carrera_nombre: string;
}

export default function ReportesPage() {
  const { user } = useAuth();

  const [seminarios, setSeminarios] = useState<SeminarioDocente[]>([]);
  const [seminarioId, setSeminarioId] = useState("");
  const [tipoReporte, setTipoReporte] = useState<TipoReporteSeminario>("acta");
  const [cargando, setCargando] = useState(false);
  const [mensaje, setMensaje] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function cargarSeminarios() {
      if (!user?.token) return;

      try {
        const lista = await api.get<SeminarioDocente[]>(
          "/seminarios/mis-seminarios",
          user.token
        );

        setSeminarios(lista);

        if (lista.length > 0) {
          setSeminarioId(lista[0].id);
        }
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Error al cargar seminarios."
        );
      }
    }

    cargarSeminarios();
  }, [user?.token]);

  // Descarga CSV: conserva la implementación original.
  const handleDescargarCsv = async () => {
    setMensaje(null);
    setError(null);

    if (!user?.token || !seminarioId) {
      setError("Seleccioná un seminario antes de descargar.");
      return;
    }

    setCargando(true);

    try {
      const alumnos = await api.get<AlumnoSeminarioExcel[]>(
        `/seminarios/${seminarioId}/estudiantes`,
        user.token
      );

      const sem = seminarios.find((s) => s.id === seminarioId);

      const celda = (valor: unknown) =>
        `"${String(valor ?? "").replaceAll('"', '""')}"`;

      const fila = (valores: unknown[]) =>
        valores.map(celda).join(";");

      let Encabezado: string;
      let filas: string[];

      if (tipoReporte === "estudiantes") {
        Encabezado = "DNI;Apellido;Nombre;Correo;Carrera";

        filas = alumnos.map((a) =>
          fila([
            a.dni_pasaporte,
            a.apellido,
            a.nombre,
            a.correo_electronico,
            a.carrera_elegida,
          ])
        );
      } else if (tipoReporte === "asistencia") {
        const asistencias =
          await api.get<AsistenciaSeminarioExcel[]>(
            "/seminarios/mis-asistencias",
            user.token
          );

        Encabezado =
          "DNI;Estudiante;Carrera;Fecha;Presente;% Acumulado";

        filas = asistencias
          .filter((a) => a.seminario_id === seminarioId)
          .map((a) =>
            fila([
              a.dni_pasaporte,
              a.alumno,
              a.carrera_elegida,
              a.fecha,
              a.presente ? "Sí" : "No",
              a.porcentaje_asistencia,
            ])
          );
      } else {
        Encabezado =
          "DNI;Apellido y Nombre;Correo;Carrera;Asistencias;Total Clases;% Asistencia;Nota Final;Estado";

        filas = alumnos.map((a) =>
          fila([
            a.dni_pasaporte,
            `${a.apellido}, ${a.nombre}`,
            a.correo_electronico,
            a.carrera_elegida,
            a.asistencias,
            a.total_clases,
            a.porcentaje_asistencia,
            a.nota_final,
            a.estado,
          ])
        );
      }

      const contenidoCsv = "\uFEFF" + [Encabezado, ...filas].join("\n");

      const blob = new Blob([contenidoCsv], {
        type: "text/csv;charset=utf-8;",
      });

      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = url;
      link.download = `${tipoReporte}_${(sem?.nombre ?? "seminario").replace(/\s+/g, "_")}.csv`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.setTimeout(() => {
        URL.revokeObjectURL(url);
      }, 1000);

      setMensaje(
        `Planilla CSV descargada con éxito (${alumnos.length} estudiante/s).`
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "No se pudo generar el reporte CSV."
      );
    } finally {
      setCargando(false);
    }
  };

  // Descarga Excel: genera un libro con tres hojas.
  const handleDescargarExcel = async (
    event: React.FormEvent
  ) => {
    event.preventDefault();

    setMensaje(null);
    setError(null);

    if (!user?.token || !seminarioId) {
      setError("Seleccioná un seminario antes de descargar.");
      return;
    }

    setCargando(true);

    try {
      const [alumnos, todasLasAsistencias] = await Promise.all([
        api.get<AlumnoSeminarioExcel[]>(
          `/seminarios/${seminarioId}/estudiantes`,
          user.token
        ),
        api.get<AsistenciaSeminarioExcel[]>(
          "/seminarios/mis-asistencias",
          user.token
        ),
      ]);

      const seminario = seminarios.find(
        (item) => item.id === seminarioId
      );

      if (!seminario) {
        throw new Error("No se encontró el seminario seleccionado.");
      }

      const asistenciasDelSeminario = todasLasAsistencias.filter(
        (asistencia) => asistencia.seminario_id === seminarioId
      );

      await exportarSeminarioExcel(
        seminario.nombre,
        alumnos,
        asistenciasDelSeminario,
        tipoReporte
      );

      setMensaje(
        `Excel descargado correctamente. ${alumnos.length} estudiante/s y ${asistenciasDelSeminario.length} registro/s de asistencia.`
      );
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "No se pudo generar el archivo Excel."
      );
    } finally {
      setCargando(false);
    }
  };

  return (
    <section className="perfil-pagina animate-fade-in">
      <header className="perfil-pagina-encabezado">
        <h1>Reportes y Planillas</h1>
        <p>
          Generá y descargá listados y actas de los seminarios que dictás.
        </p>
      </header>

      {mensaje && (
        <p
          role="status"
          className="mt-4 p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-md text-sm"
        >
          {mensaje}
        </p>
      )}

      {error && (
        <p
          role="alert"
          className="mt-4 p-3 bg-red-50 border border-red-200 text-red-800 rounded-md text-sm"
        >
          {error}
        </p>
      )}

      <article className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden mt-6 p-6">
        <form onSubmit={handleDescargarExcel} className="space-y-6">
          <fieldset className="border border-slate-200 p-5 rounded-md bg-slate-50">
            <legend className="text-sm font-bold text-slate-700 px-3 bg-slate-50 border border-slate-200 rounded-md">
              Configuración de descarga
            </legend>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-2">
              <div className="flex flex-col">
                <label
                  htmlFor="seminario"
                  className="text-sm font-bold text-slate-700 mb-2"
                >
                  Seleccionar Seminario{" "}
                  <span className="text-red-500" aria-hidden="true">
                    *
                  </span>
                </label>

                <select
                  id="seminario"
                  name="seminario"
                  required
                  value={seminarioId}
                  onChange={(event) => setSeminarioId(event.target.value)}
                  disabled={seminarios.length === 0 || cargando}
                  className="border border-slate-300 rounded-md p-2 text-slate-700 bg-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  {seminarios.length === 0 && (
                    <option value="">Sin seminarios asignados</option>
                  )}

                  {seminarios.map((seminario) => (
                    <option key={seminario.id} value={seminario.id}>
                      {seminario.nombre} ({seminario.carrera_nombre})
                    </option>
                  ))}
                </select>
              </div>

              <div className="flex flex-col">
                <label
                  htmlFor="tipoReporte"
                  className="text-sm font-bold text-slate-700 mb-2"
                >
                  Tipo de Planilla{" "}
                  <span className="text-red-500" aria-hidden="true">
                    *
                  </span>
                </label>

                <select
                  id="tipoReporte"
                  name="tipoReporte"
                  required
                  value={tipoReporte}
                  onChange={(event) =>
                    setTipoReporte(event.target.value as TipoReporteSeminario)
                  }
                  disabled={cargando}
                  className="border border-slate-300 rounded-md p-2 text-slate-700 bg-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="estudiantes">
                    Listado de Estudiantes (CSV / Excel)
                  </option>
                  <option value="asistencia">
                    Planilla de Asistencias (CSV / Excel)
                  </option>
                  <option value="acta">
                    Acta de Calificaciones (CSV / Excel)
                  </option>
                </select>
              </div>
            </div>
          </fieldset>

          <footer className="flex flex-wrap justify-end gap-3 pt-2">
            <button
              type="button"
              onClick={handleDescargarCsv}
              disabled={!seminarioId || cargando}
              className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-400 text-white font-bold rounded-md transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            >
              ↓ Descargar CSV
            </button>

            <button
              type="submit"
              disabled={!seminarioId || cargando}
              className="px-6 py-2 bg-green-600 hover:bg-green-700 disabled:bg-slate-400 text-white font-bold rounded-md transition-colors focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2"
            >
              ↓ Descargar Excel
            </button>
          </footer>
        </form>
      </article>
    </section>
  );
}
