import { isApiError } from "@/shared/api/client";

const CAMPOS = ["tipo", "titulo", "director", "codirector", "fecha_cpr", "numero_resolucion"] as const;

/** Conserva solo los errores de validación correspondientes al formulario. */
export function erroresDeTrabajoFinal(error: unknown): Record<string, string> {
  if (!isApiError(error) || !error.isValidation || !error.fieldErrors) return {};
  const errores: Record<string, string> = {};
  for (const campo of CAMPOS) {
    if (error.fieldErrors[campo]) errores[campo] = error.fieldErrors[campo];
  }
  return errores;
}
