import { useAuth } from "@/shared/auth/authContext";
import { Estadisticas } from "../components/Estadisticas";
import { PeriodoInscripcionCard } from "../components/PeriodoInscripcionCard";

export default function Panel() {
    const {user: user} = useAuth();

    return (
        <>
        <Estadisticas />
        {/* IMPORTANTE: queda hardcodeado el id de la cohorte 2026 temporalmente, se debe actualizar para traer la cohorte vigente */}
        {user?.rol === "coordinador" && <PeriodoInscripcionCard cohorteId="10000000-0000-4000-8000-000000000026"/>}
        </>
    )
}