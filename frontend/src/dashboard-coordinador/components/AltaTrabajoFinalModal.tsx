import { useState } from "react";
import VentanaEmergente from "@/shared/components/VentanaEmergente";
import { Input } from "@/shared/components/Input";
import { Button } from "@/shared/components/Button";
import { useCrearTrabajoFinal } from "../hooks/useTrabajoFinal";
import { isApiError } from "@/shared/api/client";
import { erroresDeTrabajoFinal } from "./erroresTrabajoFinal";
import type { Rol, TipoTrabajoFinal } from "@/shared/types/types";
 
const TIPOS: { value: TipoTrabajoFinal; label: string }[] = [
  { value: "TFI", label: "Trabajo Final Integrador" },
  { value: "Maestria", label: "Maestría" },
  { value: "Doctorado", label: "Doctorado" },
];
 
interface AltaTrabajoFinalModalProps {
  isOpen: boolean;
  onClose: () => void;
  legajoId: string;
  usuarioRol: Rol;
}
 
export function AltaTrabajoFinalModal({
  isOpen,
  onClose,
  legajoId,
  usuarioRol,
}: AltaTrabajoFinalModalProps) {
  const [tipo, setTipo] = useState<TipoTrabajoFinal>("TFI");
  const [titulo, setTitulo] = useState("");
  const [director, setDirector] = useState("");
  const [codirector, setCodirector] = useState("");
  const [fechaCpr, setFechaCpr] = useState("");
  const [numeroResolucion, setNumeroResolucion] = useState("");
  const [erroresCampo, setErroresCampo] = useState<Record<string, string>>({});
 
  const crear = useCrearTrabajoFinal(legajoId);
 
  const puedeCrear = usuarioRol === "cpr";
 
  function limpiarYcerrar() {
    setTipo("TFI");
    setTitulo("");
    setDirector("");
    setCodirector("");
    setFechaCpr("");
    setNumeroResolucion("");
    setErroresCampo({});
    crear.reset();
    onClose();
  }
 
  function validar(): boolean {
    const errores: Record<string, string> = {};
    if (!titulo.trim()) errores.titulo = "El título es obligatorio.";
    if (!director.trim()) errores.director = "El director es obligatorio.";
    if (!fechaCpr) errores.fecha_cpr = "La fecha CPR es obligatoria.";
    if (!numeroResolucion.trim()) errores.numero_resolucion = "El N.º de resolución es obligatorio.";
    setErroresCampo(errores);
    return Object.keys(errores).length === 0;
  }
 
  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!validar()) return;
 
    crear.mutate(
      {
        tipo,
        titulo: titulo.trim(),
        director: director.trim(),
        codirector: codirector.trim() || null,
        fecha_cpr: fechaCpr,
        numero_resolucion: numeroResolucion.trim(),
      },
      { onSuccess: limpiarYcerrar, onError: (error) => setErroresCampo(erroresDeTrabajoFinal(error)) }
    );
  }
 
  const es403 = crear.isError && isApiError(crear.error) && crear.error.isForbidden;

  function limpiarError(campo: string) {
    setErroresCampo((actuales) => {
      const siguientes = { ...actuales };
      delete siguientes[campo];
      return siguientes;
    });
  }
 
  return (
    <VentanaEmergente isOpen={isOpen} onClose={limpiarYcerrar} title="Alta de Trabajo Final / Tesis">
      {!puedeCrear ? (
        <div className="space-y-3">
          <p className="text-sm text-semaforo-rojo">
            No tenés permisos para registrar un trabajo final. Esta acción está reservada al rol CPR.
          </p>
          <div className="flex justify-end">
            <Button type="button" variant="ghost" onClick={limpiarYcerrar}>
              Cerrar
            </Button>
          </div>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="flex flex-col gap-1">
            <label htmlFor="tipo-trabajo" className="text-sm font-medium text-ink-secondary">
              Tipo
            </label>
            <select id="tipo-trabajo" value={tipo} aria-invalid={Boolean(erroresCampo.tipo)}
              aria-describedby={erroresCampo.tipo ? "tipo-trabajo-error" : undefined}
              onChange={(e) => { setTipo(e.target.value as TipoTrabajoFinal); limpiarError("tipo"); }}>
              {TIPOS.map((t) => (
                <option key={t.value} value={t.value}>
                  {t.label}
                </option>
              ))}
            </select>
            {erroresCampo.tipo && <span id="tipo-trabajo-error" role="alert" className="text-xs text-semaforo-rojo">{erroresCampo.tipo}</span>}
          </div>
 
          <Input
            label="Título"
            value={titulo}
            onChange={(e) => { setTitulo(e.target.value); limpiarError("titulo"); }}
            required
            error={erroresCampo.titulo}
          />
          <Input
            label="Director"
            value={director}
            onChange={(e) => { setDirector(e.target.value); limpiarError("director"); }}
            required
            error={erroresCampo.director}
          />
          <Input
            label="Codirector"
            value={codirector}
            onChange={(e) => { setCodirector(e.target.value); limpiarError("codirector"); }}
            hint="Opcional"
            error={erroresCampo.codirector}
          />
          <Input
            label="Fecha CPR"
            type="date"
            value={fechaCpr}
            onChange={(e) => { setFechaCpr(e.target.value); limpiarError("fecha_cpr"); }}
            required
            error={erroresCampo.fecha_cpr}
          />
          <Input
            label="N.º Resolución"
            value={numeroResolucion}
            onChange={(e) => { setNumeroResolucion(e.target.value); limpiarError("numero_resolucion"); }}
            required
            error={erroresCampo.numero_resolucion}
          />
 
          {crear.isError && (
            <p role="alert" className="text-sm text-semaforo-rojo">
              {es403
                ? "No tenés permisos para realizar esta acción."
                : `No se pudo guardar: ${(crear.error as Error).message}`}
            </p>
          )}
 
          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="ghost" onClick={limpiarYcerrar}>
              Cancelar
            </Button>
            <Button type="submit" isLoading={crear.isPending}>
              Guardar
            </Button>
          </div>
        </form>
      )}
    </VentanaEmergente>
  );
}

