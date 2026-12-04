
import ExcelJS from "exceljs";

export type TipoReporteSeminario =
  | "estudiantes"
  | "asistencia"
  | "acta";

export interface AlumnoSeminarioExcel {
  dni_pasaporte: string;
  apellido: string;
  nombre: string;
  correo_electronico: string;
  carrera_elegida: string;
  asistencias: number;
  total_clases: number;
  porcentaje_asistencia: number | null;
  nota_final: number | null;
  estado: string;
}

export interface AsistenciaSeminarioExcel {
  seminario_id: string;
  dni_pasaporte: string;
  alumno: string;
  carrera_elegida: string;
  fecha: string;
  presente: boolean;
  porcentaje_asistencia: number | null;
}

function formatearFecha(fecha: string): string {
  const [anio, mes, dia] = fecha.split("-");
  return `${dia}/${mes}/${anio}`;
}

function configurarEncabezado(
  hoja: ExcelJS.Worksheet,
  columnas: Partial<ExcelJS.Column>[]
): void {
  hoja.columns = columnas;
  const encabezado = hoja.getRow(1);

  encabezado.font = { bold: true, color: { argb: "FFFFFFFF" } };
  encabezado.fill = {
    type: "pattern",
    pattern: "solid",
    fgColor: { argb: "FF1D4ED8" },
  };
  encabezado.alignment = { vertical: "middle", horizontal: "center" };

  hoja.views = [{ state: "frozen", ySplit: 1 }];
  hoja.autoFilter = {
    from: "A1",
    to: `${String.fromCharCode(64 + columnas.length)}1`,
  };
}

export async function exportarSeminarioExcel(
  nombreSeminario: string,
  alumnos: AlumnoSeminarioExcel[],
  asistencias: AsistenciaSeminarioExcel[],
  tipoReporte: TipoReporteSeminario | "todos" = "todos"
): Promise<void> {
  const libro = new ExcelJS.Workbook();
  libro.creator = "Sistema de Gestión de Posgrados";
  libro.created = new Date();

  if (tipoReporte === "estudiantes" || tipoReporte === "todos") {
  // Hoja 1: Estudiantes
  const hojaEstudiantes = libro.addWorksheet("Estudiantes");

  configurarEncabezado(hojaEstudiantes, [
    { header: "DNI / Pasaporte", key: "dni", width: 20 },
    { header: "Apellido", key: "apellido", width: 22 },
    { header: "Nombre", key: "nombre", width: 22 },
    { header: "Correo electrónico", key: "correo", width: 32 },
    { header: "Carrera", key: "carrera", width: 30 },
  ]);

  hojaEstudiantes.addRows(
    alumnos.map((alumno) => ({
      dni: alumno.dni_pasaporte,
      apellido: alumno.apellido,
      nombre: alumno.nombre,
      correo: alumno.correo_electronico,
      carrera: alumno.carrera_elegida,
    }))
  );

  }

  if (tipoReporte === "acta" || tipoReporte === "todos") {
  // Hoja 2: Calificaciones
  const hojaCalificaciones = libro.addWorksheet("Calificaciones");

  configurarEncabezado(hojaCalificaciones, [
    { header: "DNI / Pasaporte", key: "dni", width: 20 },
    { header: "Apellido", key: "apellido", width: 22 },
    { header: "Nombre", key: "nombre", width: 22 },
    { header: "Nota final", key: "nota", width: 15 },
    { header: "% Asistencia", key: "asistencia", width: 18 },
    { header: "Estado", key: "estado", width: 20 },
  ]);

  hojaCalificaciones.addRows(
    alumnos.map((alumno) => ({
      dni: alumno.dni_pasaporte,
      apellido: alumno.apellido,
      nombre: alumno.nombre,
      nota: alumno.nota_final,
      asistencia: alumno.porcentaje_asistencia,
      estado: alumno.estado,
    }))
  );

  hojaCalificaciones.getColumn("asistencia").numFmt = '0.00"%"';

  }

  if (tipoReporte === "asistencia" || tipoReporte === "todos") {
  // Hoja 3: Asistencias
  const hojaAsistencias = libro.addWorksheet("Asistencias");

  configurarEncabezado(hojaAsistencias, [
    { header: "DNI / Pasaporte", key: "dni", width: 20 },
    { header: "Estudiante", key: "alumno", width: 30 },
    { header: "Carrera", key: "carrera", width: 30 },
    { header: "Fecha", key: "fecha", width: 16 },
    { header: "Asistencia", key: "presente", width: 16 },
    { header: "% Acumulado", key: "porcentaje", width: 18 },
  ]);

  hojaAsistencias.addRows(
    asistencias.map((asistencia) => ({
      dni: asistencia.dni_pasaporte,
      alumno: asistencia.alumno,
      carrera: asistencia.carrera_elegida,
      fecha: formatearFecha(asistencia.fecha),
      presente: asistencia.presente ? "Presente" : "Ausente",
      porcentaje: asistencia.porcentaje_asistencia,
    }))
  );

  hojaAsistencias.getColumn("porcentaje").numFmt = '0.00"%"';

  }

  // Generar y descargar el archivo
  const buffer = await libro.xlsx.writeBuffer();
  const blob = new Blob([new Uint8Array(buffer).buffer as ArrayBuffer], {
    type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  });

  const url = URL.createObjectURL(blob);
  const enlace = document.createElement("a");
  const nombreArchivo = nombreSeminario
    .trim()
    .replace(/[^a-zA-Z0-9áéíóúÁÉÍÓÚñÑ_-]+/g, "_");

  enlace.href = url;
  enlace.download = `Reporte_${nombreArchivo}.xlsx`;
  document.body.appendChild(enlace);
  enlace.click();
  enlace.remove();

  window.setTimeout(() => {
    URL.revokeObjectURL(url);
  }, 1000);
}
