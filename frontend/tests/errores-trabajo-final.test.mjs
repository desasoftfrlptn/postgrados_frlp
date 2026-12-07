import assert from "node:assert/strict";
import { afterAll, beforeAll, test } from "vitest";
import { createServer } from "vite";

let servidor;
let trabajoFinalApi;
let erroresDeTrabajoFinal;
let ApiError;
let fetchOriginal;

beforeAll(async () => {
  servidor = await createServer({ server: { middlewareMode: true, hmr: false, ws: false, watch: null }, appType: "custom" });
  ({ trabajoFinalApi } = await servidor.ssrLoadModule("/src/shared/api/endpoints.ts"));
  ({ erroresDeTrabajoFinal } = await servidor.ssrLoadModule("/src/dashboard-coordinador/components/erroresTrabajoFinal.ts"));
  const cliente = await servidor.ssrLoadModule("/src/shared/api/client.ts");
  ApiError = cliente.ApiError;
  cliente.configureApiClient({ getToken: () => "token-prueba", getRefreshToken: () => null });
  fetchOriginal = globalThis.fetch;
});

afterAll(async () => {
  globalThis.fetch = fetchOriginal;
  await servidor.close();
});

test("el 422 del backend conserva los errores de todos los campos del formulario", async () => {
  const campos = ["tipo", "titulo", "director", "codirector", "fecha_cpr", "numero_resolucion"];
  globalThis.fetch = async () => new Response(JSON.stringify({
    detail: campos.map((campo) => ({ loc: ["body", campo], msg: `Valor inválido: ${campo}`, type: "value_error" })),
  }), { status: 422, headers: { "content-type": "application/json" } });
  await assert.rejects(trabajoFinalApi.crear("legajo-1", {}), (error) => {
    const errores = erroresDeTrabajoFinal(error);
    assert.deepEqual(Object.keys(errores), campos);
    for (const campo of campos) assert.equal(errores[campo], `Valor inválido: ${campo}`);
    return true;
  });
});

test("errores ajenos al formulario y errores generales no se asignan a campos", () => {
  const error = new ApiError({ statusCode: 422, message: "Datos inválidos", fieldErrors: { desconocido: "Error" } });
  assert.deepEqual(erroresDeTrabajoFinal(error), {});
  assert.deepEqual(erroresDeTrabajoFinal(new ApiError({ statusCode: 422, message: "Error general" })), {});
});

test("errores de sesión, permisos, recurso y conflicto conservan su tratamiento general", () => {
  for (const statusCode of [401, 403, 404, 409]) {
    const error = new ApiError({ statusCode, message: "Error general", fieldErrors: { titulo: "No corresponde" } });
    assert.deepEqual(erroresDeTrabajoFinal(error), {});
    assert.equal(error.message, "Error general");
  }
});
