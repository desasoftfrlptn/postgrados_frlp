import { useEffect, useState, type FormEvent } from 'react';
import { Link, useLocation, useSearchParams } from 'react-router-dom';

import { extraerErrorApi } from '../shared/api/useApiClient';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export default function RecuperarContrasena() {
    const location = useLocation();
    const [searchParams] = useSearchParams();

    const emailInicial = searchParams.get('email') ?? '';
    const codigoInicial = searchParams.get('codigo') ?? '';
    const iniciaEnRestablecer =
        location.pathname === '/restablecer-contrasena' || Boolean(codigoInicial);

    const [modo, setModo] = useState<'solicitar' | 'restablecer'>(
        iniciaEnRestablecer ? 'restablecer' : 'solicitar',
    );
    const [email, setEmail] = useState(emailInicial);
    const [codigo, setCodigo] = useState(codigoInicial);
    const [nuevaContrasena, setNuevaContrasena] = useState('');
    const [confirmarContrasena, setConfirmarContrasena] = useState('');
    const [enviando, setEnviando] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [mensaje, setMensaje] = useState<string | null>(null);
    const [completado, setCompletado] = useState(false);

    useEffect(() => {
        document.title =
            modo === 'solicitar'
                ? 'Recuperar contraseña | Sistema de Posgrado'
                : 'Restablecer contraseña | Sistema de Posgrado';
    }, [modo]);

    const handleSolicitarCodigo = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        setError(null);
        setMensaje(null);
        setEnviando(true);
        try {
            const resp = await fetch(`${API_URL}/auth/recuperar-contrasena`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    Accept: 'application/json',
                },
                body: JSON.stringify({ email: email.trim() }),
            });
            if (!resp.ok) {
                throw new Error(
                    await extraerErrorApi(
                        resp,
                        'No se pudo procesar la solicitud de recuperación.',
                    ),
                );
            }
            const datos: { mensaje: string } = await resp.json();
            setMensaje(datos.mensaje);
            setModo('restablecer');
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : 'No se pudo procesar la solicitud de recuperación.',
            );
        } finally {
            setEnviando(false);
        }
    };

    const handleRestablecer = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        setError(null);
        setMensaje(null);

        if (nuevaContrasena.length < 8 || !/[A-Za-z]/.test(nuevaContrasena) || !/\d/.test(nuevaContrasena)) {
            setError('La contraseña debe tener al menos 8 caracteres e incluir letras y números.');
            return;
        }
        if (nuevaContrasena !== confirmarContrasena) {
            setError('Las contraseñas ingresadas no coinciden.');
            return;
        }

        setEnviando(true);
        try {
            const resp = await fetch(`${API_URL}/auth/restablecer-contrasena`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    Accept: 'application/json',
                },
                body: JSON.stringify({
                    email: email.trim(),
                    codigo: codigo.trim(),
                    nueva_contrasena: nuevaContrasena,
                }),
            });
            if (!resp.ok) {
                throw new Error(
                    await extraerErrorApi(
                        resp,
                        'No se pudo restablecer la contraseña. Verificá el código ingresado.',
                    ),
                );
            }
            const datos: { mensaje: string } = await resp.json();
            setMensaje(datos.mensaje);
            setCompletado(true);
            setNuevaContrasena('');
            setConfirmarContrasena('');
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : 'No se pudo restablecer la contraseña.',
            );
        } finally {
            setEnviando(false);
        }
    };

    return (
        <main className="mx-auto my-12 w-full max-w-md px-4">
            <section className="rounded-lg border border-slate-200 bg-white p-8 shadow-sm">
                <h1 className="mb-2 text-2xl font-bold">
                    {modo === 'solicitar' ? 'Recuperar contraseña' : 'Restablecer contraseña'}
                </h1>
                <p className="mb-6 text-sm text-slate-600">
                    {modo === 'solicitar'
                        ? 'Ingresá el email de tu cuenta. Si existe, te enviaremos un enlace y un código de recuperación válido por 30 minutos.'
                        : 'Ingresá el código recibido por correo electrónico junto con tu nueva contraseña.'}
                </p>

                {error && (
                    <p className="mb-4 rounded border border-red-300 bg-red-50 p-3 text-sm text-red-700" role="alert">
                        {error}
                    </p>
                )}

                {mensaje && (
                    <p className="mb-4 rounded border border-green-300 bg-green-50 p-3 text-sm text-green-800" role="status">
                        {mensaje}
                    </p>
                )}

                {completado ? (
                    <div className="space-y-4">
                        <Link
                            to="/login"
                            className="block w-full rounded bg-slate-800 px-4 py-2 text-center font-semibold text-white hover:bg-slate-700"
                        >
                            Ir a iniciar sesión
                        </Link>
                    </div>
                ) : modo === 'solicitar' ? (
                    <form className="space-y-4" onSubmit={(event) => void handleSolicitarCodigo(event)}>
                        <div>
                            <label className="mb-1 block text-sm font-semibold" htmlFor="recuperar-email">
                                Email de la cuenta
                            </label>
                            <input
                                id="recuperar-email"
                                type="email"
                                autoComplete="email"
                                required
                                placeholder="ej: usuario@frlp.utn.edu.ar"
                                value={email}
                                onChange={(event) => setEmail(event.target.value)}
                                className="w-full rounded border border-slate-300 p-2"
                            />
                        </div>
                        <button
                            type="submit"
                            disabled={enviando}
                            className="w-full rounded bg-slate-800 px-4 py-2 font-semibold text-white hover:bg-slate-700 disabled:opacity-60"
                        >
                            {enviando ? 'Enviando...' : 'Enviar código de recuperación'}
                        </button>
                        <div className="flex flex-col gap-2 pt-2 text-center text-sm">
                            <button
                                type="button"
                                onClick={() => {
                                    setError(null);
                                    setModo('restablecer');
                                }}
                                className="cursor-pointer font-medium text-slate-700 hover:text-slate-950 hover:underline"
                            >
                                Ya tengo un código de recuperación
                            </button>
                            <Link to="/login" className="text-slate-600 hover:text-slate-900 hover:underline">
                                Volver a iniciar sesión
                            </Link>
                        </div>
                    </form>
                ) : (
                    <form className="space-y-4" onSubmit={(event) => void handleRestablecer(event)}>
                        <div>
                            <label className="mb-1 block text-sm font-semibold" htmlFor="restablecer-email">
                                Email de la cuenta
                            </label>
                            <input
                                id="restablecer-email"
                                type="email"
                                autoComplete="email"
                                required
                                value={email}
                                onChange={(event) => setEmail(event.target.value)}
                                className="w-full rounded border border-slate-300 p-2"
                            />
                        </div>
                        <div>
                            <label className="mb-1 block text-sm font-semibold" htmlFor="restablecer-codigo">
                                Código de recuperación
                            </label>
                            <input
                                id="restablecer-codigo"
                                type="text"
                                required
                                placeholder="Ej: A7K3-9M2P"
                                value={codigo}
                                onChange={(event) => setCodigo(event.target.value)}
                                className="w-full rounded border border-slate-300 p-2 font-mono uppercase"
                            />
                        </div>
                        <div>
                            <label className="mb-1 block text-sm font-semibold" htmlFor="restablecer-password">
                                Nueva contraseña
                            </label>
                            <input
                                id="restablecer-password"
                                type="password"
                                autoComplete="new-password"
                                required
                                minLength={8}
                                value={nuevaContrasena}
                                onChange={(event) => setNuevaContrasena(event.target.value)}
                                className="w-full rounded border border-slate-300 p-2"
                            />
                            <p className="mt-1 text-xs text-slate-500">
                                Mínimo 8 caracteres, incluyendo letras y números.
                            </p>
                        </div>
                        <div>
                            <label className="mb-1 block text-sm font-semibold" htmlFor="restablecer-confirmar">
                                Confirmar nueva contraseña
                            </label>
                            <input
                                id="restablecer-confirmar"
                                type="password"
                                autoComplete="new-password"
                                required
                                minLength={8}
                                value={confirmarContrasena}
                                onChange={(event) => setConfirmarContrasena(event.target.value)}
                                className="w-full rounded border border-slate-300 p-2"
                            />
                        </div>
                        <button
                            type="submit"
                            disabled={enviando}
                            className="w-full rounded bg-slate-800 px-4 py-2 font-semibold text-white hover:bg-slate-700 disabled:opacity-60"
                        >
                            {enviando ? 'Guardando...' : 'Cambiar contraseña'}
                        </button>
                        <div className="flex flex-col gap-2 pt-2 text-center text-sm">
                            <button
                                type="button"
                                onClick={() => {
                                    setError(null);
                                    setMensaje(null);
                                    setModo('solicitar');
                                }}
                                className="cursor-pointer font-medium text-slate-700 hover:text-slate-950 hover:underline"
                            >
                                Solicitar un nuevo código
                            </button>
                            <Link to="/login" className="text-slate-600 hover:text-slate-900 hover:underline">
                                Volver a iniciar sesión
                            </Link>
                        </div>
                    </form>
                )}
            </section>
        </main>
    );
}
