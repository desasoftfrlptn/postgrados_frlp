// @vitest-environment jsdom

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { legajosFixture } from "@/mocks/data/legajos";
import { documentosApi, legajosApi } from "@/shared/api/endpoints";
import type { DocumentoConEstado, Legajo, TipoDocumento } from "@/shared/types/types";
import { Workflow } from "./Workflow";

const legajo = legajosFixture[0];
const tiposObligatorios: TipoDocumento[] = [
  "DNI", "TITULO_GRADO", "PARTIDA", "CUIT_CUIL", "FORM_INSCRIPCION",
];
const documentosSinBeca: DocumentoConEstado[] = tiposObligatorios.map((tipo) => ({
  id: tipo,
  legajo_id: legajo.id,
  tipo,
  nombre_original: `${tipo}.pdf`,
  tamanio_bytes: 1024,
  fecha_subida: "2026-04-01T10:00:00Z",
  estado: "APROBADO",
}));

function renderWorkflow(datos: Legajo) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={queryClient}>
      <Workflow legajo={datos} />
    </QueryClientProvider>,
  );
}

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe("Workflow del legajo", () => {
  it("impide enviar a revisión si se solicitó beca y falta su formulario", async () => {
    vi.spyOn(documentosApi, "listar").mockResolvedValue(documentosSinBeca);
    const cambiarEstado = vi.spyOn(legajosApi, "cambiarEstado");
    renderWorkflow({ ...legajo, estado: "PENDIENTE", solicita_beca: true });

    await screen.findByText(/no podés enviar a revisión/i);
    const boton = screen.getByRole<HTMLButtonElement>("button", { name: "Documentación incompleta" });
    expect(boton.disabled).toBe(true);
    fireEvent.click(boton);
    expect(cambiarEstado).not.toHaveBeenCalled();
  });

  it("activa la matrícula y muestra el enlace para el estudiante", async () => {
    const url = "https://example.test/activar-cuenta/token-de-prueba";
    vi.spyOn(documentosApi, "listar").mockResolvedValue(documentosSinBeca);
    const cambiarEstado = vi.spyOn(legajosApi, "cambiarEstado").mockResolvedValue({
      ...legajo,
      estado: "ACTIVO",
      email_alternativo: legajo.email_alternativo ?? null,
      titulo_posgrado: legajo.titulo_posgrado ?? null,
      solicita_beca: false,
      tipo_beca: null,
      domicilio_direccion: legajo.domicilio.direccion,
      domicilio_ciudad: legajo.domicilio.ciudad,
      domicilio_provincia: legajo.domicilio.provincia,
      domicilio_pais: legajo.domicilio.pais,
      url_activacion: url,
    });
    renderWorkflow({ ...legajo, estado: "COMPLETADO", solicita_beca: false });

    fireEvent.click(screen.getByRole("button", { name: "Activar matrícula" }));

    const enlace = await screen.findByRole<HTMLInputElement>("textbox", { name: "Enlace de activación" });
    expect(enlace.value).toBe(url);
    expect(cambiarEstado).toHaveBeenCalledExactlyOnceWith(legajo.id, {
      estado: "ACTIVO",
      comentario: null,
    });
  });
});
