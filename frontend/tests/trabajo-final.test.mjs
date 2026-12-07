import assert from "node:assert/strict";
import { afterAll, beforeAll, test } from "vitest";
import { createServer } from "vite";

let servidor;
let trabajoFinalApi;
let configureApiClient;
let ApiError;
let fetchOriginal;
let solicitudes;
let sesionExpirada;

beforeAll(async () => {
  servidor = await createServer({
    server: { middlewareMode: true, hmr: false, ws: false, watch: null },
    appType: "custom",
  });
  ({ trabajoFinalApi } = await servidor.ssrLoadModule("/src/shared/api/endpoints.ts"));
  ({ configureApiClient, ApiError } = await servidor.ssrLoadModule("/src/shared/api/client.ts"));
  fetchOriginal = globalThis.fetch;
  configureApiClient({
    getToken: () => "token-de-prueba",
    getRefreshToken: () => null,
    onUnauthorized: () => { sesionExpirada = true; },
  });
});

afterAll(async () => {
  globalThis.fetch = fetchOriginal;
  await servidor.close();
});

function responder(status, body) {
  solicitudes = [];
  sesionExpirada = false;
  globalThis.fetch = async (url, opciones) => {
    solicitudes.push({ url, opciones });
    return new Response(JSON.stringify(body), {
      status, headers: { "content-type": "application/json" },
    });
  };
}

test("legajo existente sin trabajo devuelve null y permite usar el alta", async () => {
  responder(404, { detail: "El legajo no tiene un trabajo final registrado" });
  assert.equal(await trabajoFinalApi.obtener("legajo-1"), null);
  assert.match(solicitudes[0].url, /\/legajos\/legajo-1\/trabajo-final$/);
  assert.equal(solicitudes[0].opciones.headers.get("Authorization"), "Bearer token-de-prueba");

  const datos = { tipo: "TFI", titulo: "Trabajo", director: "Ana", fecha_cpr: "2026-11-01", numero_resolucion: "123" };
  responder(201, { id: "trabajo-1", ...datos });
  assert.equal((await trabajoFinalApi.crear("legajo-1", datos)).id, "trabajo-1");
  assert.equal(solicitudes[0].opciones.method, "POST");
  assert.deepEqual(JSON.parse(solicitudes[0].opciones.body), datos);
});

test("legajo existente con trabajo devuelve sus datos", async () => {
  responder(200, { id: "trabajo-1", titulo: "Trabajo" });
  assert.deepEqual(await trabajoFinalApi.obtener("legajo-1"), { id: "trabajo-1", titulo: "Trabajo" });
});

test("legajo inexistente propaga el 404 en lugar de devolver null", async () => {
  responder(404, { detail: "El legajo indicado no existe" });
  await assert.rejects(trabajoFinalApi.obtener("inexistente"),
    (error) => error instanceof ApiError && error.isNotFound && error.message === "El legajo indicado no existe");
});

test("un 404 desconocido también se propaga", async () => {
  responder(404, { detail: "Recurso no encontrado" });
  await assert.rejects(trabajoFinalApi.obtener("legajo-1"), (error) => error instanceof ApiError && error.isNotFound);
});

test("usuario no autenticado recibe 401 y se gestiona la sesión", async () => {
  responder(401, { detail: "Sesión inválida o vencida" });
  await assert.rejects(trabajoFinalApi.obtener("legajo-1"), (error) => error instanceof ApiError && error.isUnauthorized);
  assert.equal(sesionExpirada, true);
});

test("usuario sin permisos recibe 403", async () => {
  responder(403, { detail: "No tenés permisos para realizar esta acción" });
  await assert.rejects(trabajoFinalApi.obtener("legajo-1"), (error) => error instanceof ApiError && error.isForbidden);
});
