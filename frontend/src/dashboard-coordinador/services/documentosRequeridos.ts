// Documentos requeridos del sistema y helpers compartidos.
// Vive fuera de SeccionDocumentos.tsx para que ese archivo exporte solo componentes
// (regla react-refresh/only-export-components).

import type { Documento, TipoDocumento } from "@/shared/types/types";

export interface DocRequerido {
  tipo: TipoDocumento;
  label: string;
}

// FORM_BECA y TITULO_POSGRADO son opcionales
export const DOCS_OBLIGATORIOS: DocRequerido[] = [
  { tipo: "DNI",              label: "Copia del DNI"                              },
  { tipo: "TITULO_GRADO",     label: "Copia del título de grado"                  },
  { tipo: "PARTIDA",          label: "Copia de la partida de nacimiento"           },
  { tipo: "CUIT_CUIL",        label: "Constancia de CUIT/CUIL"                    },
  { tipo: "FORM_INSCRIPCION", label: "Formulario de preinscripción firmado"        },
];

export const DOCS_OPCIONALES: DocRequerido[] = [
  { tipo: "FORM_BECA",        label: "Formulario de beca"                         },
  { tipo: "TITULO_POSGRADO",  label: "Copia del título de posgrado (si aplica)"   },
];

const DOC_FORM_BECA: DocRequerido = { tipo: "FORM_BECA", label: "Formulario de beca" };

/** Si pide beca, FORM_BECA pasa a ser obligatorio. */
export function docsObligatorios(solicitaBeca: boolean): DocRequerido[] {
  return solicitaBeca ? [...DOCS_OBLIGATORIOS, DOC_FORM_BECA] : DOCS_OBLIGATORIOS;
}

export function docsOpcionales(solicitaBeca: boolean): DocRequerido[] {
  return solicitaBeca
    ? DOCS_OPCIONALES.filter((d) => d.tipo !== "FORM_BECA")
    : DOCS_OPCIONALES;
}

export function estaSubido(tipo: TipoDocumento, documentos: Documento[]): boolean {
  return documentos.some((d) => d.tipo === tipo);
}

// Workflow lo usa para saber si puede avanzar
export function useFaltanDocs(
  documentos: Documento[],
  solicita_beca = false,
): boolean {
  return docsObligatorios(solicita_beca).some((d) => !estaSubido(d.tipo, documentos));
}