"""Permisos de salida registrados con dos lecturas RFID consecutivas."""

import threading
import time
from datetime import date, datetime, time as hora, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query
from psycopg import Error as PsycopgError

from app.database import obtener_conexion
from app.schemas import PermisoSalidaCrear
from app.security import usuario_administrador

router = APIRouter(prefix="/permisos-salida", tags=["Permisos de salida"])
ZONA = ZoneInfo("America/Mexico_City")
_lock = threading.Lock()
_sesion: dict | None = None
_ultima_lectura: tuple[str, float] | None = None


def _vista(sesion: dict | None) -> dict:
    if not sesion:
        return {"estado": "inactivo", "maestra": None, "alumno": None,
                "permiso": None, "codigoDispositivo": None, "expiraEn": None}
    restante = max(0, round(sesion["deadline"] - time.monotonic())) if sesion.get("deadline") else None
    return {"estado": sesion["estado"], "maestra": sesion.get("maestra"),
            "alumno": sesion.get("alumno"), "permiso": sesion.get("permiso"),
            "codigoDispositivo": sesion.get("codigo"), "expiraEn": restante,
            "error": sesion.get("error")}


@router.get("/lector")
def estado_permiso(_: dict = Depends(usuario_administrador)):
    global _sesion
    with _lock:
        if _sesion and _sesion.get("estado") == "esperando_alumno" and time.monotonic() >= _sesion["deadline"]:
            _sesion.update(estado="operacion_cancelada", absorberHasta=time.monotonic() + 2)
        return _vista(_sesion)


@router.post("/lector/iniciar")
def iniciar_permiso(_: dict = Depends(usuario_administrador)):
    global _sesion
    try:
        with obtener_conexion() as conn, conn.cursor() as cur:
            cur.execute('SELECT "Codigo_Dispositivo" FROM "Dispositivos" WHERE lower("Estado")=%s AND "Ultimo_Contacto">=%s ORDER BY "Ultimo_Contacto" DESC LIMIT 1',
                        ("activo", datetime.now(ZONA) - timedelta(seconds=45)))
            dispositivo = cur.fetchone()
        if not dispositivo:
            raise HTTPException(status_code=503, detail="No hay un lector Bluetooth activo.")
    except PsycopgError as error:
        raise HTTPException(status_code=503, detail="No fue posible consultar el lector RFID.") from error
    with _lock:
        _sesion = {"estado": "esperando_maestra", "codigo": dispositivo[0], "maestra": None,
                   "alumno": None, "permiso": None, "deadline": None, "absorberHasta": None}
        return _vista(_sesion)


@router.post("/lector/cancelar")
def cancelar_permiso(_: dict = Depends(usuario_administrador)):
    global _sesion
    with _lock:
        if _sesion and _sesion["estado"] in {"esperando_maestra", "esperando_alumno", "registrando"}:
            _sesion.update(estado="operacion_cancelada", absorberHasta=time.monotonic() + 2)
        return _vista(_sesion)


def _registrar_desde_uids(uid_maestra: str, uid_alumno: str, codigo: str) -> dict:
    """Resuelve ambas tarjetas y registra el permiso en una sola transacción."""
    ahora = datetime.now(ZONA)
    try:
        with obtener_conexion() as conn, conn.cursor() as cur:
            cur.execute('SELECT "Id_Dispositivo" FROM "Dispositivos" WHERE "Codigo_Dispositivo"=%s AND lower("Estado")=%s FOR UPDATE', (codigo, "activo"))
            if not cur.fetchone():
                raise HTTPException(status_code=403, detail="El lector está inactivo o no está registrado.")
            cur.execute('SELECT m."Id_Maestro", m."Nombre" FROM "Maestros" m WHERE upper(m."UID_tarjeta")=%s AND lower(m."Estado")=%s AND NOT EXISTS (SELECT 1 FROM "Credenciales_rfid" c WHERE upper(c."UID_tarjeta")=upper(m."UID_tarjeta"))', (uid_maestra.upper(), "activo"))
            maestra = cur.fetchone()
            if not maestra:
                raise HTTPException(status_code=404, detail="La tarjeta de maestra no está registrada o está inactiva.")
            cur.execute('SELECT c."Id_Estudiante", c."Vigencia_inicio", c."Vigencia_termino", e."Nombre" FROM "Credenciales_rfid" c JOIN "Estudiantes" e ON e."Id_Estudiante"=c."Id_Estudiante" WHERE upper(c."UID_tarjeta")=%s', (uid_alumno.upper(),))
            alumno = cur.fetchone()
            if not alumno:
                # Si existe como maestra, se comunica como rol incorrecto y no se registra.
                cur.execute('SELECT 1 FROM "Maestros" WHERE upper("UID_tarjeta")=%s', (uid_alumno.upper(),))
                if cur.fetchone():
                    raise HTTPException(status_code=422, detail="Esta tarjeta es de maestra, acerca una tarjeta de alumno.")
                raise HTTPException(status_code=404, detail="La tarjeta de alumno no está registrada o no está asociada a un estudiante.")
            id_alumno, inicio, termino, nombre_alumno = alumno
            if inicio and inicio > ahora.date() or termino and termino < ahora.date():
                raise HTTPException(status_code=422, detail="La tarjeta del alumno está fuera de su vigencia.")
            if uid_maestra.upper() == uid_alumno.upper():
                raise HTTPException(status_code=422, detail="Una tarjeta de maestra no puede usarse como tarjeta de alumno.")
            cur.execute('INSERT INTO "Permisos_Salida" ("Id_Maestro", "Id_Alumno", "Fecha_Hora", "Codigo_Dispositivo", "Estado") VALUES (%s,%s,%s,%s,%s) RETURNING "Id_Permiso"',
                        (maestra[0], id_alumno, ahora, codigo, "autorizado"))
            permiso_id = cur.fetchone()[0]
        return {"id": permiso_id, "maestra": maestra[1], "alumno": nombre_alumno,
                "fechaHora": ahora.isoformat(), "codigoDispositivo": codigo, "estado": "autorizado"}
    except HTTPException:
        raise
    except PsycopgError as error:
        raise HTTPException(status_code=503, detail="No fue posible guardar el permiso de salida.") from error


def capturar_lectura_permiso(uid: str, codigo: str) -> bool | None:
    """Consume UID del HC-05 cuando hay un flujo activo; None deja seguir asistencia."""
    global _sesion, _ultima_lectura
    uid = uid.upper()
    with _lock:
        if not _sesion:
            return None
        if _sesion["estado"] not in {"esperando_maestra", "esperando_alumno", "validando_maestra", "registrando"}:
            if _sesion.get("absorberHasta") and time.monotonic() < _sesion["absorberHasta"]:
                return True
            return None
        if _sesion["estado"] in {"validando_maestra", "registrando"}:
            return True
        if codigo != _sesion["codigo"]:
            return True
        ahora_mono = time.monotonic()
        if _ultima_lectura and _ultima_lectura[0] == uid and ahora_mono - _ultima_lectura[1] < 2:
            return True
        _ultima_lectura = (uid, ahora_mono)
        fase = _sesion["estado"]
        if fase == "esperando_alumno" and ahora_mono >= _sesion["deadline"]:
            _sesion.update(estado="operacion_cancelada", absorberHasta=time.monotonic() + 2)
            return True
        if fase == "esperando_alumno" and uid == _sesion["uid_maestra"]:
            _sesion.update(estado="tarjeta_no_registrada",
                           error="La tarjeta de maestra no puede usarse como tarjeta de alumno.",
                           deadline=None, absorberHasta=time.monotonic() + 2)
            return True
        _sesion["estado"] = "validando_maestra" if fase == "esperando_maestra" else "registrando"
        uid_maestra = _sesion.get("uid_maestra")
    try:
        if fase == "esperando_maestra":
            with obtener_conexion() as conn, conn.cursor() as cur:
                cur.execute('SELECT m."Nombre" FROM "Maestros" m WHERE upper(m."UID_tarjeta")=%s AND lower(m."Estado")=%s AND NOT EXISTS (SELECT 1 FROM "Credenciales_rfid" c WHERE upper(c."UID_tarjeta")=upper(m."UID_tarjeta"))', (uid, "activo"))
                fila = cur.fetchone()
            if not fila:
                raise HTTPException(status_code=404, detail="Tarjeta no registrada como maestra activa.")
            with _lock:
                _sesion.update(estado="esperando_alumno", maestra=fila[0], uid_maestra=uid,
                               deadline=time.monotonic() + 15)
        else:
            permiso = _registrar_desde_uids(uid_maestra, uid, codigo)
            with _lock:
                _sesion.update(estado="permiso_autorizado", alumno=permiso["alumno"], permiso=permiso,
                               deadline=None, absorberHasta=time.monotonic() + 2)
    except HTTPException as error:
        with _lock:
            if _sesion:
                _sesion.update(estado="tarjeta_no_registrada", error=str(error.detail), deadline=None,
                               absorberHasta=time.monotonic() + 2)
    except PsycopgError:
        with _lock:
            if _sesion:
                _sesion.update(estado="tarjeta_no_registrada", error="No fue posible validar la tarjeta.", deadline=None,
                               absorberHasta=time.monotonic() + 2)
    return True


def _query_historial(desde: date | None, hasta: date | None, q: str, id_alumno: int | None):
    if desde and hasta and desde > hasta:
        raise HTTPException(status_code=422, detail="La fecha inicial debe ser anterior a la final.")
    filtros, params = [], []
    if desde:
        filtros.append('p."Fecha_Hora">=%s')
        params.append(datetime.combine(desde, hora.min, ZONA))
    if hasta:
        filtros.append('p."Fecha_Hora"<%s')
        params.append(datetime.combine(hasta + timedelta(days=1), hora.min, ZONA))
    if q.strip():
        filtros.append('(m."Nombre" ILIKE %s OR e."Nombre" ILIKE %s)')
        params.extend([f"%{q.strip()}%", f"%{q.strip()}%"])
    if id_alumno is not None:
        filtros.append('p."Id_Alumno"=%s')
        params.append(id_alumno)
    where = " WHERE " + " AND ".join(filtros) if filtros else ""
    sql = ('SELECT p."Id_Permiso", m."Nombre", e."Nombre", p."Fecha_Hora", p."Codigo_Dispositivo", p."Estado", p."Id_Alumno" '
           'FROM "Permisos_Salida" p JOIN "Maestros" m ON m."Id_Maestro"=p."Id_Maestro" '
           'JOIN "Estudiantes" e ON e."Id_Estudiante"=p."Id_Alumno"' + where +
           ' ORDER BY p."Fecha_Hora" DESC LIMIT 1000')
    try:
        with obtener_conexion() as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return [{"id": r[0], "maestra": r[1], "alumno": r[2], "fechaHora": r[3].isoformat(),
                     "codigoDispositivo": r[4], "estado": r[5], "idAlumno": r[6]} for r in cur.fetchall()]
    except PsycopgError as error:
        raise HTTPException(status_code=503, detail="No fue posible consultar el historial de permisos.") from error


@router.get("")
def historial(desde: date | None = None, hasta: date | None = None,
              q: str = Query(default="", max_length=120),
              _: dict = Depends(usuario_administrador)):
    return _query_historial(desde, hasta, q, None)


@router.get("/alumno/{id_alumno}")
def historial_alumno(id_alumno: int, desde: date | None = None, hasta: date | None = None,
                     _: dict = Depends(usuario_administrador)):
    return _query_historial(desde, hasta, "", id_alumno)


@router.post("")
def crear_permiso(datos: PermisoSalidaCrear, _: dict = Depends(usuario_administrador)):
    """Registro alternativo autenticado, siempre resuelve identificadores desde UID."""
    resultado = _registrar_desde_uids(datos.uid_maestro, datos.uid_alumno, datos.codigo_dispositivo)
    return resultado
