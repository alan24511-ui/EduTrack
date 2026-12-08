"""Administración de llaves RFID de maestras."""

from fastapi import APIRouter, Depends, HTTPException
from psycopg import Error as PsycopgError

from app.database import obtener_conexion
from app.schemas import MaestroCrear
from app.security import usuario_administrador

router = APIRouter(prefix="/maestros", tags=["Maestras"])


def _traducir(error: PsycopgError):
    if getattr(error, "sqlstate", None) == "23505":
        raise HTTPException(status_code=409, detail="El UID ya está registrado como llave maestra o tarjeta de alumno.") from error
    raise HTTPException(status_code=503, detail="No fue posible completar la operación.") from error


def _fila(row):
    return {"id": row[0], "nombre": row[1], "uid": row[2], "estado": row[3]}


@router.get("")
def listar_maestras(_: dict = Depends(usuario_administrador)):
    try:
        with obtener_conexion() as conn, conn.cursor() as cur:
            cur.execute('SELECT "Id_Maestro", "Nombre", "UID_tarjeta", "Estado" FROM "Maestros" ORDER BY "Nombre"')
            return [_fila(row) for row in cur.fetchall()]
    except PsycopgError as error:
        _traducir(error)


@router.post("", status_code=201)
def crear_maestra(datos: MaestroCrear, _: dict = Depends(usuario_administrador)):
    uid = datos.uid_tarjeta.upper()
    try:
        with obtener_conexion() as conn, conn.cursor() as cur:
            cur.execute('SELECT 1 FROM "Credenciales_rfid" WHERE upper("UID_tarjeta")=%s', (uid,))
            if cur.fetchone():
                raise HTTPException(status_code=409, detail="Ese UID ya está asociado a un alumno.")
            cur.execute('INSERT INTO "Maestros" ("Nombre", "UID_tarjeta", "Estado") VALUES (%s,%s,%s) RETURNING "Id_Maestro", "Nombre", "UID_tarjeta", "Estado"', (datos.nombre.strip(), uid, datos.estado))
            return _fila(cur.fetchone())
    except HTTPException:
        raise
    except PsycopgError as error:
        _traducir(error)


@router.put("/{id_maestro}")
def actualizar_maestra(id_maestro: int, datos: MaestroCrear, _: dict = Depends(usuario_administrador)):
    uid = datos.uid_tarjeta.upper()
    try:
        with obtener_conexion() as conn, conn.cursor() as cur:
            cur.execute('SELECT 1 FROM "Credenciales_rfid" WHERE upper("UID_tarjeta")=%s', (uid,))
            if cur.fetchone():
                raise HTTPException(status_code=409, detail="Ese UID ya está asociado a un alumno.")
            cur.execute('UPDATE "Maestros" SET "Nombre"=%s, "UID_tarjeta"=%s, "Estado"=%s WHERE "Id_Maestro"=%s RETURNING "Id_Maestro", "Nombre", "UID_tarjeta", "Estado"', (datos.nombre.strip(), uid, datos.estado, id_maestro))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Llave maestra no encontrada.")
            return _fila(row)
    except HTTPException:
        raise
    except PsycopgError as error:
        _traducir(error)
