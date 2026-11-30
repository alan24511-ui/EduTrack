from datetime import date
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.routes import permisos_salida
from app.schemas import PermisoSalidaCrear


class CursorFalso:
    def __init__(self, resultado): self.resultado = resultado
    def __enter__(self): return self
    def __exit__(self, *_args): return False
    def execute(self, *_args): pass
    def fetchone(self): return self.resultado


class ConexionFalsa:
    def __init__(self, resultado): self.resultado = resultado
    def __enter__(self): return self
    def __exit__(self, *_args): return False
    def cursor(self): return CursorFalso(self.resultado)


def test_schema_rechaza_uids_iguales():
    with pytest.raises(ValueError):
        PermisoSalidaCrear(uid_maestro="04123456", uid_alumno="04123456", codigo_dispositivo="lector")


def test_lectura_de_maestra_avanza_a_esperar_alumno(monkeypatch):
    monkeypatch.setattr(permisos_salida, "obtener_conexion", lambda: ConexionFalsa(("Maestra Ana",)))
    monkeypatch.setattr(permisos_salida, "_sesion", {
        "estado": "esperando_maestra", "codigo": "lector-1", "maestra": None,
        "alumno": None, "permiso": None, "deadline": None,
    })
    monkeypatch.setattr(permisos_salida, "_ultima_lectura", None)

    assert permisos_salida.capturar_lectura_permiso("04123456", "lector-1") is True
    assert permisos_salida._sesion["estado"] == "esperando_alumno"
    assert permisos_salida._sesion["maestra"] == "Maestra Ana"
    assert permisos_salida._sesion["deadline"] > 0


def test_tarjeta_no_registrada_de_maestra_finaliza_el_intento(monkeypatch):
    monkeypatch.setattr(permisos_salida, "obtener_conexion", lambda: ConexionFalsa(None))
    monkeypatch.setattr(permisos_salida, "_sesion", {
        "estado": "esperando_maestra", "codigo": "lector-1", "maestra": None,
        "alumno": None, "permiso": None, "deadline": None,
    })
    monkeypatch.setattr(permisos_salida, "_ultima_lectura", None)

    assert permisos_salida.capturar_lectura_permiso("04123456", "lector-1") is True
    assert permisos_salida._sesion["estado"] == "tarjeta_no_registrada"
    assert "maestra" in permisos_salida._sesion["error"]


def test_lecturas_fuera_de_flujo_no_se_consumen():
    assert permisos_salida.capturar_lectura_permiso("04123456", "lector-1") is None


def test_filtros_de_fecha_rechazan_rango_invertido():
    with pytest.raises(HTTPException) as error:
        permisos_salida._query_historial(date(2026, 12, 2), date(2026, 12, 1), "", None)
    assert error.value.status_code == 422
