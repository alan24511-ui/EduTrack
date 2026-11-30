"""Pruebas de notificaciones sin credenciales Firebase ni base de datos real."""

import unittest
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException

from app.routes.notificaciones import (
    RegistroDispositivo,
    eliminar_dispositivo,
    registrar_dispositivo,
)
from app import firebase_service


class NotificacionesTests(unittest.TestCase):
    def setUp(self):
        self.usuario = {"id": "tutor-1"}
        self.token = "fcm-token-de-prueba-1234567890"

    def _db_mock(self, fetchone=(1,)):
        cursor = MagicMock()
        cursor.fetchone.return_value = fetchone
        cursor.__enter__.return_value = cursor

        @contextmanager
        def conexion():
            yield SimpleNamespace(cursor=lambda: cursor)

        return cursor, conexion

    def test_registra_token_de_tutor(self):
        cursor, conexion = self._db_mock()
        with patch("app.routes.notificaciones.obtener_rol", return_value="tutor"), patch(
            "app.routes.notificaciones.obtener_conexion", conexion
        ):
            respuesta = registrar_dispositivo(
                RegistroDispositivo(token=self.token), self.usuario
            )

        self.assertEqual(respuesta, {"registrado": True})
        self.assertIn("ON CONFLICT (token)", cursor.execute.call_args.args[0])
        self.assertEqual(cursor.execute.call_args.args[1], ("tutor-1", self.token))

    def test_rechaza_dispositivo_asociado_a_otra_cuenta(self):
        _, conexion = self._db_mock(fetchone=None)
        with patch("app.routes.notificaciones.obtener_rol", return_value="tutor"), patch(
            "app.routes.notificaciones.obtener_conexion", conexion
        ), self.assertRaises(HTTPException) as error:
            registrar_dispositivo(RegistroDispositivo(token=self.token), self.usuario)

        self.assertEqual(error.exception.status_code, 409)

    def test_solo_tutores_pueden_registrar_dispositivos(self):
        with patch("app.routes.notificaciones.obtener_rol", return_value="administrador"), self.assertRaises(HTTPException) as error:
            registrar_dispositivo(RegistroDispositivo(token=self.token), self.usuario)

        self.assertEqual(error.exception.status_code, 403)

    def test_desactiva_token_del_usuario_actual(self):
        cursor, conexion = self._db_mock()
        with patch("app.routes.notificaciones.obtener_rol", return_value="tutor"), patch(
            "app.routes.notificaciones.obtener_conexion", conexion
        ):
            respuesta = eliminar_dispositivo(
                RegistroDispositivo(token=self.token), self.usuario
            )

        self.assertEqual(respuesta, {"registrado": False})
        self.assertEqual(cursor.execute.call_args.args[1], ("tutor-1", self.token))

    def test_no_envia_si_firebase_no_esta_configurado_o_no_hay_tokens(self):
        with patch.object(firebase_service, "obtener_app_firebase", return_value=None):
            self.assertEqual(firebase_service.enviar_a_tokens([self.token], "t", "c"), 0)
        with patch.object(firebase_service, "obtener_app_firebase", return_value=object()):
            self.assertEqual(firebase_service.enviar_a_tokens([], "t", "c"), 0)

    def test_envia_y_desactiva_token_expirado(self):
        app = object()
        messaging = MagicMock()
        messaging.MulticastMessage.side_effect = lambda **kwargs: kwargs
        messaging.Notification.side_effect = lambda **kwargs: kwargs
        messaging.WebpushConfig.side_effect = lambda **kwargs: kwargs
        messaging.WebpushNotification.side_effect = lambda **kwargs: kwargs
        messaging.send_each_for_multicast.return_value = SimpleNamespace(
            success_count=1,
            responses=[
                SimpleNamespace(success=True, exception=None),
                SimpleNamespace(
                    success=False,
                    exception=SimpleNamespace(code="messaging/registration-token-not-registered"),
                ),
            ],
        )
        cursor, conexion = self._db_mock()

        with patch.object(firebase_service, "obtener_app_firebase", return_value=app), patch.object(
            firebase_service, "messaging", messaging
        ), patch.object(firebase_service, "obtener_conexion", conexion):
            enviados = firebase_service.enviar_a_tokens(
                ["token-valido", "token-expirado"], "Aviso", "Mensaje", {"eventoId": "42"}
            )

        self.assertEqual(enviados, 1)
        self.assertEqual(messaging.send_each_for_multicast.call_args.kwargs["app"], app)
        self.assertEqual(cursor.execute.call_args.args[1], (["token-expirado"],))


if __name__ == "__main__":
    unittest.main()
