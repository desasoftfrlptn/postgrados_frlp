import assert from "node:assert/strict";
import { afterAll, beforeAll, test } from "vitest";
import { createServer } from "vite";

let servidor;
let riesgoApi;
let configureApiClient;
let ApiError;
let fetchOriginal;
let sesionesVencidas = 0;

beforeAll(async () => {
  servidor = await createServer({ server: { middlewareMode: true, hmr: false, ws: false, watch: null }, appType: "custom" });
  ({ riesgoApi } = await servidor.ssrLoadModule("/src/shared/api/endpoints.ts"));
  ({ configureApiClient, ApiError } = await servidor.ssrLoadModule("/src/shared/api/client.ts"));
  fetchOriginal = globalThis.fetch;
  configureApiClient({ getToken: () => "token-prueba", getRefreshToken: () => null,
    onUnauthorized: () => { sesionesVencidas++; } });
});

afterAll(async () => {
  globalThis.fetch = fetchOriginal;
  await servidor.close();
});

function respuesta(status, datos) {
  return new Response(JSON.stringify(datos), { status, headers: { "content-type": "application/json" } });
}

test("recorre todas las páginas y elimina duplicados por identificador", async () => {
  const paginas = [];
  globalThis.fetch = async (url, opciones) => {
    const parametros = new URL(url, "http://prueba").searchParams;
    const pagina = Number(parametros.get("page"));
    paginas.push(pagina);
    assert.equal(parametros.get("limit"), "100");
    assert.equal(opciones.headers.get("Authorization"), "Bearer token-prueba");
    return respuesta(200, { data: pagina === 1 ? [{ id: "a" }, { id: "b" }] : [{ id: "b" }, { id: "c" }], page: pagina, limit: 100, total: 3, pages: 2 });
  };
  const resultado = await riesgoApi.listarTodos();
  assert.deepEqual(paginas, [1, 2]);
  assert.deepEqual(resultado.map((item) => item.id), ["a", "b", "c"]);
});

test("lista vacía consulta una página y devuelve un arreglo vacío", async () => {
  let llamadas = 0;
  globalThis.fetch = async () => { llamadas++; return respuesta(200, { data: [], page: 1, limit: 100, total: 0, pages: 0 }); };
  assert.deepEqual(await riesgoApi.listarTodos(), []);
  assert.equal(llamadas, 1);
});

test("una consulta posterior devuelve los datos actualizados", async () => {
  let version = 0;
  globalThis.fetch = async () => respuesta(200, { data: [{ id: ++version === 1 ? "anterior" : "nuevo" }], page: 1, limit: 100, total: 1, pages: 1 });
  assert.equal((await riesgoApi.listarTodos())[0].id, "anterior");
  assert.equal((await riesgoApi.listarTodos())[0].id, "nuevo");
});

test("errores 401 y 403 se propagan sin presentar una lista vacía", async () => {
  for (const status of [401, 403]) {
    globalThis.fetch = async () => respuesta(status, { detail: "Acceso denegado" });
    await assert.rejects(riesgoApi.listarTodos(), (error) => error instanceof ApiError && error.statusCode === status);
  }
  assert.equal(sesionesVencidas, 1);
});
