
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from psycopg import Error as PsycopgError

from app.config import obtener_settings
from app.database import obtener_conexion
from app.firebase_service import obtener_app_firebase
from app.routes import auth as rutas_auth
from app.routes import vinculacion as rutas_vinculacion
from app.routes import estudiantes as rutas_estudiantes
from app.routes import tarjetas as rutas_tarjetas
from app.routes import asistencias as rutas_asistencias
from app.routes import dashboard as rutas_dashboard
from app.routes import rfid as rutas_rfid
from app.routes import configuracion as rutas_configuracion
from app.routes import horarios as rutas_horarios
from app.routes import notificaciones as rutas_notificaciones
from app.routes import permisos_salida as rutas_permisos_salida
from app.routes import maestros as rutas_maestros
app = FastAPI(
    title="EduTrack API",
    description="API para el sistema escolar de control de acceso y asistencia.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    # El dominio de producción también queda permitido aunque CORS_ORIGINS
    # se haya sobrescrito en Render. Los previews de este proyecto Vercel
    # tienen sufijos de rama/commit y se autorizan mediante allow_origin_regex.
    allow_origins=list(dict.fromkeys([
        *obtener_settings().lista_cors_origins,
         "http://localhost:4200",
        "https://edu-track-c4ka.vercel.app",
    ])),
    allow_origin_regex=r"https://edu-track-c4ka(?:-[a-z0-9-]+)?\.vercel\.app",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Accept", "Authorization", "Content-Type", "X-Ingesta-Token"],
)

app.include_router(rutas_auth.router)
app.include_router(rutas_vinculacion.router)
app.include_router(rutas_estudiantes.router)
app.include_router(rutas_tarjetas.router)
app.include_router(rutas_asistencias.router)
app.include_router(rutas_dashboard.router)
app.include_router(rutas_dashboard.router_tutores)
app.include_router(rutas_rfid.router)
app.include_router(rutas_configuracion.router)
app.include_router(rutas_horarios.router)
app.include_router(rutas_notificaciones.router)
app.include_router(rutas_permisos_salida.router)
app.include_router(rutas_maestros.router)


@app.get("/health", tags=["Estado"])
def health_check():
    return {
        "status": "ok",
        "message": "EduTrack API funcionando correctamente",
    }

@app.get("/health/firebase", tags=["Estado"])
def comprobar_firebase():
    try:
        app_firebase = obtener_app_firebase()
    except Exception:
        app_firebase = None

    if app_firebase is None:
        return {
            "status": "error",
            "firebase": "not_configured",
            "message": "Firebase Admin no pudo inicializarse.",
        }

    return {
        "status": "ok",
        "firebase": "connected",
        "project_id": app_firebase.project_id,
    }

@app.get("/health/db", tags=["Estado"])
def comprobar_base_datos():
    try:
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("SELECT 1")
                resultado = cursor.fetchone()

        if resultado != (1,):
            raise HTTPException(
                status_code=503,
                detail="La base de datos no respondió correctamente.",
            )

        return {
            "status": "ok",
            "database": "connected",
            "message": "Conexión con PostgreSQL exitosa",
        }

    except PsycopgError:
        raise HTTPException(
            status_code=503,
            detail="No fue posible conectar con PostgreSQL. Revisa la configuración.",
        )
