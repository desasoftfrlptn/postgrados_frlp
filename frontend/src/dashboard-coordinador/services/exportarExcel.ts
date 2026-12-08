import type { EstudianteRiesgo } from "../hooks/useEstudiantesEnRiesgo";

const formateadorFecha = new Intl.DateTimeFormat("es-AR", {
  day: "2-digit", month: "2-digit", year: "numeric",
});
const formateadorFechaHora = new Intl.DateTimeFormat("es-AR", {
  dateStyle: "short", timeStyle: "medium",
});

export function formatearFecha(iso: string | null): string {
  if (!iso) return "No disponible";
  const fecha = new Date(`${iso}T00:00:00`);
  return Number.isNaN(fecha.getTime()) ? "No disponible" : formateadorFecha.format(fecha);
}

export async function exportarExcel(
  estudiantes: EstudianteRiesgo[],
  nombreArchivo: string,
  usuarioExportador: string
) {
  const XLSX = await import("xlsx-js-style");

  const filas = estudiantes.map((estudiante) => ({
    Nombre: estudiante.nombre,
    Carrera: estudiante.carrera,
    "Fecha de inscripción": formatearFecha(estudiante.fechaInscripcion),
    "Seminarios adeudados": estudiante.seminariosAdeudados ?? "No disponible",
    "Días sin avance": estudiante.diasSinAvance ?? "No disponible",
    "Estado Semáforo": estudiante.estado.toUpperCase(),
  }));

  const hoja = XLSX.utils.json_to_sheet(filas);
  hoja["!cols"] = [
    { wch: 30 },
    { wch: 30 },
    { wch: 22 },
    { wch: 22 },
    { wch: 18 },
    { wch: 18 },
  ];

  if (filas.length > 0) {
    hoja["!autofilter"] = {
      ref: `A1:F${filas.length + 1}`,
    };
  }

  const headers = ["A1", "B1", "C1", "D1", "E1", "F1"];
  headers.forEach((celda) => {
    if (hoja[celda]) {
      hoja[celda].s = { font: { bold: true } };
    }
  });

  const fechaGeneracion = new Date();
  const metadatos = [
    {
      Campo: "Fecha de generación",
      Valor: formateadorFechaHora.format(fechaGeneracion),
    },
    {
      Campo: "Filtro aplicado",
      Valor: "Semáforo ROJO; todas las páginas de la API",
    },
    {
      Campo: "Cantidad de estudiantes exportados",
      Valor: estudiantes.length,
    },
    {
      Campo: "Usuario que exportó",
      Valor: usuarioExportador || "Usuario no identificado",
    },
  ];

  const hojaMetadatos = XLSX.utils.json_to_sheet(metadatos);
  hojaMetadatos["!cols"] = [{ wch: 35 }, { wch: 45 }];

  const libro = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(libro, hoja, "Estudiantes en seguimiento");
  XLSX.utils.book_append_sheet(libro, hojaMetadatos, "Metadatos");

  const fechaArchivo = fechaGeneracion.toISOString().slice(0, 10);
  XLSX.writeFile(libro, `${nombreArchivo}-${fechaArchivo}.xlsx`);
}