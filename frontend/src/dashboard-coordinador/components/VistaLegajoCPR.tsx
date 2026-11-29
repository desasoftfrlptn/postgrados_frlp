import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { legajosApi } from "@/shared/api/endpoints";
import { Button } from "@/shared/components/Button";
import { useTrabajoFinal } from "../hooks/useTrabajoFinal";
import { AltaTrabajoFinalModal } from "./AltaTrabajoFinalModal";

export function ListaLegajosCPR() {
  const [page, setPage] = useState(1);
  const [apellido, setApellido] = useState("");
  const busqueda = apellido.trim();
  const { data, isLoading, error } = useQuery({
    queryKey: ["legajos-cpr", page, busqueda],
    queryFn: () => legajosApi.listarParaCPR(page, busqueda.length >= 3 ? busqueda : undefined),
  });

  return <div className="space-y-4">
    <h1>Inscriptos por cohorte</h1>
    <input aria-label="Buscar por apellido" placeholder="Buscar por apellido" value={apellido}
      onChange={(e) => { setApellido(e.target.value); setPage(1); }} />
    {busqueda.length > 0 && busqueda.length < 3 && <p>Escribí al menos 3 letras del apellido.</p>}
    {isLoading && <p>Cargando legajos…</p>}
    {error && <p role="alert">No se pudieron cargar los legajos: {error.message}</p>}
    {data?.data.length === 0 && <p>No hay legajos para este filtro.</p>}
    {data && data.data.length > 0 && <>
      <div className="overflow-x-auto"><table className="w-full text-left text-sm">
        <thead><tr><th>Apellido y nombre</th><th>Carrera</th><th>Cohorte</th><th>Acciones</th></tr></thead>
        <tbody>{data.data.map((legajo) => <tr key={legajo.id}>
          <td className="py-2">{legajo.apellido}, {legajo.nombre}</td>
          <td>{legajo.carrera_elegida}</td><td>{legajo.cohorte_id}</td>
          <td><Link className="text-brand-600 hover:underline" to={`/inscriptos/${legajo.id}`}>Ver legajo</Link></td>
        </tr>)}</tbody>
      </table></div>
      <div className="flex items-center gap-3"><span>Página {data.page} de {data.pages}</span>
        <Button variant="outline" disabled={page <= 1} onClick={() => setPage(page - 1)}>Anterior</Button>
        <Button variant="outline" disabled={page >= data.pages} onClick={() => setPage(page + 1)}>Siguiente</Button>
      </div>
    </>}
  </div>;
}

export function DetalleLegajoCPR({ id: idProp }: { id?: string }) {
  const { id: idRuta } = useParams();
  const id = idProp || idRuta || "";
  const [abierto, setAbierto] = useState(false);
  const legajo = useQuery({ queryKey: ["legajo-cpr", id], queryFn: () => legajosApi.detalleParaCPR(id), enabled: Boolean(id) });
  const trabajo = useTrabajoFinal(id);

  if (legajo.isLoading) return <p>Cargando legajo…</p>;
  if (legajo.isError || !legajo.data) return <p role="alert">No se pudo cargar el legajo: {legajo.error?.message}</p>;
  const alumno = legajo.data;
  return <div className="space-y-4">
    <Link to="/inscriptos" className="text-brand-600 hover:underline">Volver a inscriptos</Link>
    <h1>{alumno.apellido}, {alumno.nombre}</h1>
    <p>Carrera: {alumno.carrera_elegida}</p>
    <p>Cohorte: {alumno.cohorte_id}</p>
    {alumno.numero_legajo && <p>Legajo: {alumno.numero_legajo}</p>}
    {trabajo.isLoading && <p>Cargando trabajo final…</p>}
    {trabajo.isError && <p role="alert">No se pudo cargar el trabajo final: {trabajo.error.message}</p>}
    {trabajo.data && <section className="space-y-1"><h2>Trabajo final</h2>
      <p>Título: {trabajo.data.titulo}</p><p>Tipo: {trabajo.data.tipo}</p>
      <p>Director: {trabajo.data.director}</p><p>Codirector: {trabajo.data.codirector ?? "—"}</p>
      <p>Fecha CPR: {trabajo.data.fecha_cpr}</p><p>Resolución: {trabajo.data.numero_resolucion}</p>
    </section>}
    {alumno.estado === "ACTIVO" && !trabajo.isLoading && !trabajo.isError && !trabajo.data &&
      <Button onClick={() => setAbierto(true)}>Trabajo final</Button>}
    <AltaTrabajoFinalModal isOpen={abierto} onClose={() => setAbierto(false)} legajoId={id} usuarioRol="cpr" />
  </div>;
}
