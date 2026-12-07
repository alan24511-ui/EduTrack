gitgit# Manual técnico de despliegue de ASISTEC

**Documento:** instalación, operación, despliegue y recuperación<br>
**Nombre documental:** ASISTEC (provisional; confirmar con el responsable)<br>
**Nombre que usa el código y el repositorio:** EduTrack<br>
**Versión API:** 1.0.0<br>
**Versión npm del paquete:** 0.0.0<br>
**Snapshot inspeccionado:** rama local alan, commit 509a011<br>
**Remoto Git configurado:** https://github.com/alan24511-ui/EduTrack<br>
**Seguimiento Git:** origin/alan<br>
**Fecha de inspección:** 30 de noviembre de 2026

> ASISTEC aparece como marca en la interfaz; el repositorio, paquete, API y documentos usan EduTrack. Se emplea ASISTEC provisionalmente según la solicitud. El nombre oficial debe confirmarse.

## Índice

1. [Alcance y arquitectura](#1-alcance-y-arquitectura)
2. [Requisitos del entorno](#2-requisitos-del-entorno)
3. [Estructura del repositorio](#3-estructura-del-repositorio)
4. [Instalación y configuración local](#4-instalación-y-configuración-local)
5. [Backend FastAPI](#5-backend-fastapi)
6. [Frontend Angular](#6-frontend-angular)
7. [Base de datos Supabase](#7-base-de-datos-supabase)
8. [Despliegue en producción](#8-despliegue-en-producción)
9. [Hardware RFID](#9-hardware-rfid)
10. [Servicio receptor RFID](#10-servicio-receptor-rfid)
11. [Variables de entorno](#11-variables-de-entorno)
12. [Pruebas y verificación](#12-pruebas-y-verificación)
13. [Respaldo y recuperación](#13-respaldo-y-recuperación)
14. [Solución de problemas](#14-solución-de-problemas)
15. [Información pendiente de verificación](#15-información-pendiente-de-verificación)

## 1. Alcance y arquitectura

Sistema web escolar para estudiantes, tarjetas RFID, asistencia, horarios, tutores, permisos de salida, configuración del plantel y notificaciones opcionales.

~~~text
Navegador Angular ──HTTP(S)──> FastAPI ──PostgreSQL──> Supabase
                                     └──HTTPS/Auth──> Supabase Auth
RC522 ──SPI──> Arduino UNO ──serial──> HC-05
                                          │ RFCOMM, 9600 baudios
                                          v
                            bluetooth_receiver.py ──HTTP──> FastAPI
~~~

FastAPI accede a PostgreSQL mediante psycopg y valida sesiones con Supabase Auth/GoTrue mediante HTTP. Angular envía el JWT al backend usando un interceptor. El receptor Python abre el puerto RFCOMM y entrega UID; el backend no abre directamente el hardware. No se encontró uso de una clave service_role.

| Tecnología | Versión declarada/resuelta |
|---|---|
| Python | README solicita 3.11 o posterior. |
| FastAPI | 0.148.0. |
| PostgreSQL | Supabase; conexión directa con psycopg. |
| Angular | package declara ^22.1.0; lockfile resuelve 22.2.2. |
| Angular CLI/build | 22.2.2. |
| TypeScript / RxJS / Vitest | 6.0.3 / 7.8.2 / 4.1.12. |
| UI | Bootstrap 5.3.3 por CDN, no como dependencia npm. Google Fonts Inter y Lalezar. |
| Firebase Web | SDK compat 11.10.0 por CDN. |
| Backend auxiliar | httpx 0.28.1, psycopg[binary] 3.3.6, pydantic-settings 2.16.0, python-dotenv 1.2.4. |
| Integraciones opcionales | firebase-admin >=6.5,<8; resend >=2,<3. |
| RFID | Arduino UNO, MFRC522, HC-05 y Python pyserial/requests. |
| Hosting declarado | Render para API y Vercel para frontend; no se consultaron las cuentas. |

El paquete declara packageManager npm@11.19.0, pero no fija versión Node ni engines. En el equipo de inspección se observaron Node v26.13.1, npm 12.2.3, Python 3.14.10 y Linux x86_64/CachyOS; esto no establece las versiones oficiales del servidor.

## 2. Requisitos del entorno

| Requisito | Base comprobable | Verificación |
|---|---|---|
| Linux/Windows | Angular y backend son multiplataforma en código. RFCOMM se documenta para Fedora/BlueZ. Windows para el receptor no está verificado. | Linux: uname -a. Windows: Get-ComputerInfo. |
| Python | README: 3.11 o posterior. | python3 --version / py --version |
| Node.js/npm | Node no fijado; npm declarado 11.19.0. | node --version; npm --version |
| PostgreSQL/Supabase | Host/puerto configurables; default local 5432. | psql --version; luego GET /health/db |
| Arduino | UNO indicado por el firmware. IDE, core AVR y versión MFRC522 sin fijar. | Pendiente de validar con placa. |
| Lector | RC522 a 3.3 V, HC-05, host Linux con RFCOMM. | rfcomm -a; ls -l /dev/rfcomm0 |
| Puertos | Angular dev 4200; API local 8000; PostgreSQL default 5432; RFCOMM /dev/rfcomm0 a 9600 bps. | ss -lntp; rfcomm -a |

Comandos de versiones:

~~~bash
python3 --version
node --version
npm --version
psql --version
~~~

PowerShell:

~~~powershell
py --version
node --version
npm --version
psql --version
~~~

## 3. Estructura del repositorio

Raíz auditada: **/home/chato/EduTrack**.

| Ruta | Función |
|---|---|
| README.md | Resumen y arranque local. |
| ARQUITECTURA.md | Diagrama de componentes. |
| DEPLOYMENT.md | Supabase, Render, Vercel, Firebase, tokens y despliegue documentado. |
| HARDWARE.md | Cableado y operación de lector. |
| IMPLEMENTACION_PENDIENTE.md | Limitaciones y validaciones pendientes. |
| backend/app/main.py | FastAPI, CORS, routers y health checks. |
| backend/app/routes/ | Rutas API. |
| backend/app/security.py, supabase_auth.py | Validación JWT y roles; cliente GoTrue. |
| backend/app/config.py, database.py, schemas.py | Settings, PostgreSQL y esquemas Pydantic. |
| backend/requirements.txt | Dependencias backend; no declara pytest. |
| backend/migrations/ | Una migración aditiva y una propuesta; no hay esquema inicial completo. |
| backend/tests/ | Tests de reglas, auth, acceso, RFID, importación y permisos. |
| src/app/ | Aplicación Angular, guards, páginas y servicios. |
| src/environments/environment.ts | URL API local/runtime config y Firebase Web. |
| public/ | Activos, service worker y runtime-config.js. |
| package.json / package-lock.json / angular.json | Scripts, dependencias y compilación Angular. |
| scripts/build-vercel.mjs / vercel.json | Config runtime de build y despliegue SPA. |
| render.yaml | Declaración del servicio FastAPI en Render. |
| reader_service/ | Receptor Python, dependencias, tests y firmware Arduino. |
| Device/Simulador.py | Simulador auxiliar, no es receptor de producción. |

El remoto Git configurado apunta al repositorio de portada. La rama local alan sigue origin/alan. No hay tags locales en el listado inspeccionado. Rama conectada a producción: pendiente de verificar en Render y Vercel.

## 4. Instalación y configuración local

### 4.1 Clonar

~~~bash
git clone https://github.com/alan24511-ui/EduTrack.git
cd EduTrack
git checkout alan
~~~

La rama alan es la checkout auditada, no una rama de producción confirmada. Para reproducir el snapshot exacto:

~~~bash
git checkout 509a011
~~~

PowerShell:

~~~powershell
git clone https://github.com/alan24511-ui/EduTrack.git
Set-Location EduTrack
git checkout alan
~~~

### 4.2 Backend

Linux/macOS, desde el clon en la ruta documentada:

~~~bash
cd /home/chato/EduTrack/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
~~~

Edita backend/.env con PostgreSQL y Supabase de desarrollo. Ese archivo está excluido por .gitignore. La API necesita PostgreSQL accesible y, para Auth, SUPABASE_URL y SUPABASE_ANON_KEY.

PowerShell, sustituye la ruta por la ubicación real:

~~~powershell
Set-Location C:\ruta\a\EduTrack
py -3 -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
~~~

Arranque (desde backend):

~~~bash
cd /home/chato/EduTrack/backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
~~~

API local: http://localhost:8000; Swagger: http://localhost:8000/docs; OpenAPI: http://localhost:8000/openapi.json.

### 4.3 Frontend

En otra terminal:

~~~bash
cd /home/chato/EduTrack
npm ci
npm start
~~~

Abrir http://localhost:4200. En desarrollo environment.ts usa http://localhost:8000 si runtime config no entrega una URL.

### 4.4 Orden

1. Configurar PostgreSQL/Supabase y variables locales.
2. Iniciar Uvicorn.
3. Consultar /health y /health/db.
4. Instalar e iniciar Angular.
5. Iniciar sesión con cuenta de la instalación.
6. Para RFID, compilar/cargar el firmware, conectar RFCOMM, iniciar receptor y usar un código de dispositivo activo existente.

## 5. Backend FastAPI

### 5.1 Dependencias y módulos

Ruta: **/home/chato/EduTrack/backend**. ASGI: **app.main:app**. Metadata FastAPI: 1.0.0.

| Paquete | Versión declarada |
|---|---|
| fastapi | 0.148.0 |
| httpx | 0.28.1 |
| psycopg[binary] | 3.3.6 |
| pydantic-settings | 2.16.0 |
| python-multipart | 0.0.20 |
| python-dotenv | 1.2.4 |
| email-validator | 2.3.0 |
| resend | >=2.0.0,<3.0.0 |
| firebase-admin | >=6.5,<8.0 |
| uvicorn[standard] | 0.54.0 |

No hay comando build backend. Tests usan pytest pero no está incluido en requirements.

### 5.2 Seguridad

- Login, OTP, recovery, refresh, logout y validación de JWT se delegan a Supabase Auth/GoTrue.
- JWT llega como Authorization: Bearer y se valida contra Supabase Auth.
- Los roles se consultan en PostgreSQL, no se aceptan del navegador: administrador, superadministrador o tutor.
- Rutas protegidas requieren email verificado. Rutas administrativas usan usuario_administrador.
- RFID normal usa INGESTA_TOKEN en X-Ingesta-Token. Heartbeat/captura usa RFID_INGEST_TOKEN / X-Reader-Token.
- SUPABASE_ANON_KEY se usa para Auth; no se necesita service_role en este cliente.
- El interceptor Angular solo agrega JWT a solicitudes cuyo URL empieza con la URL del backend.

### 5.3 CORS

main.py mezcla CORS_ORIGINS con http://localhost:4200 y https://edu-track-c4ka.vercel.app. Métodos: GET, POST, PUT, PATCH, DELETE. Headers: Accept, Authorization, Content-Type y X-Ingesta-Token. X-Reader-Token no está permitido para navegador; el receptor Python lo manda servidor a servidor. Actualizar CORS_ORIGINS y revisar también los orígenes fijos del código al cambiar dominio.

### 5.4 Endpoints montados

Las rutas no llevan prefijo global. Consultar /docs de la instancia para modelos exactos.

| Método y ruta | Función / acceso observado |
|---|---|
| GET /health | Liveness API; no prueba dependencias. |
| GET /health/db | SELECT 1 en PostgreSQL. |
| GET /health/firebase | Estado Firebase Admin opcional. |
| POST /auth/register-tutor, /auth/verify-otp, /auth/resend-otp | Alta, verificación y reenvío OTP. |
| POST /auth/recover, /auth/reset-password | Recuperación. |
| POST /auth/refresh, /auth/login, /auth/logout | Sesión Supabase. |
| GET /auth/me, PATCH /auth/me, POST /auth/me/password | Perfil y contraseña autenticados. |
| GET /vinculacion/buscar, POST /vinculacion/confirmar | Búsqueda/vínculo de tutor. |
| GET /estudiantes, GET /estudiantes/{id_estudiante} | Consulta con alcance por rol. |
| POST /estudiantes, PATCH /estudiantes/{id_estudiante} | Administración de estudiantes. |
| POST /estudiantes/importar/validar, /estudiantes/importar/confirmar | Importación administrativa. |
| GET/POST /tarjetas, PUT /tarjetas/{id_tarjeta} | Credenciales RFID; escritura admin. |
| GET /asistencias | Historial con filtros y alcance por rol. |
| GET /dashboard, GET /tutores/dashboard | Dashboard admin/tutor. |
| GET /rfid/reader/events, GET /rfid/reader/status | Eventos/estado; admin. |
| POST /rfid/reader/associate/{id_estudiante}, /rfid/reader/cancel | Captura de asociación; admin. |
| POST /rfid/reader/capture | Receptor autenticado por X-Reader-Token. |
| POST /rfid/heartbeat | Heartbeat de dispositivo autenticado. |
| POST /rfid/lecturas | Ingesta de asistencia con X-Ingesta-Token. |
| GET/POST /horarios, PATCH/DELETE /horarios/{id_horario} | Consulta autenticada; cambios admin. |
| GET/PUT /tutores/me/preferencias | Preferencias del tutor autenticado. |
| GET/PUT /configuracion/plantel | Configuración administrativa. |
| PUT/DELETE /notificaciones/dispositivo | Registrar/desactivar FCM; solo tutor, depende de tabla Dispositivos_FCM. |
| GET /permisos-salida/lector | Estado de captura; admin. |
| POST /permisos-salida/lector/iniciar, /cancelar | Control de flujo RFID; admin. |
| GET /permisos-salida | Historial por fecha/búsqueda; admin. |
| GET /permisos-salida/alumno/{id_alumno} | Historial por alumno; admin. |
| POST /permisos-salida | Registro resolviendo UID de maestra/alumno; admin. |

### 5.5 Ejemplos ficticios

Liveness y conexión DB:

~~~bash
curl -i http://localhost:8000/health
curl -i http://localhost:8000/health/db
~~~

Login con datos deliberadamente ficticios:

~~~bash
curl -i http://localhost:8000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"correo":"persona@example.invalid","password":"valor-ficticio-no-valido"}'
~~~

Consulta administrativa; reemplazar JWT solo localmente:

~~~bash
curl -i 'http://localhost:8000/permisos-salida?desde=2026-11-01&hasta=2026-11-30&q=Ana' \
  -H 'Authorization: Bearer <JWT_DE_SESION>'
~~~

La siguiente solicitud escribe un permiso; usar solo staging con dispositivo y tarjetas ficticios previamente creados:

~~~bash
curl -i http://localhost:8000/permisos-salida \
  -H 'Authorization: Bearer <JWT_ADMIN_DE_DESARROLLO>' \
  -H 'Content-Type: application/json' \
  -d '{"uid_maestro":"04A1B2C3","uid_alumno":"04D4E5F6","codigo_dispositivo":"lector-desarrollo"}'
~~~

POST /rfid/lecturas también escribe y puede alterar asistencia; nunca probar con UID real en producción sin aprobación.

## 6. Frontend Angular

### 6.1 Configuración y scripts

Ruta: **/home/chato/EduTrack/src**. Configuración CLI: angular.json; entrypoint src/main.ts; rutas src/app/app.routes.ts; configuración providers/interceptor src/app/app.config.ts. El lockfile resuelve Angular 22.2.2, TypeScript 6.0.3, RxJS 7.8.2 y Vitest 4.1.12.

environment.ts obtiene API de window.__EDUTRACK_CONFIG__.apiUrl; fallback de desarrollo http://localhost:8000; fallback producción es cadena vacía. src/index.html importa Firebase compat 11.10.0, Bootstrap CDN 5.3.3 y fuentes Google. Bootstrap no está en package.json.

Scripts exactos de package.json:

| Script | Comando |
|---|---|
| ng | ng |
| start | ng serve |
| build | ng build |
| build:vercel | node scripts/build-vercel.mjs |
| watch | ng build --watch --configuration development |
| test | ng test |

Uso:

~~~bash
cd /home/chato/EduTrack
npm ci
npm start
npm test
npm run build
~~~

### 6.2 Navegación

| Ruta | Protección |
|---|---|
| /login, /registro, /verificar-otp, /recuperar-password | Autenticación/OTP. |
| /admin, /estudiantes, /tarjetas, /admin/importar-estudiantes, /configuracion | adminGuard. |
| /permisos-salida | adminGuard: administrador o superadministrador. |
| /historial | authGuard; backend filtra alcance por rol. |
| /horarios | authGuard; backend restringe mutaciones a admin. |
| /vinculacion, /dashboard-papas, /configuracion-papas | tutorGuard. |
| /dashboard | authGuard. |
| / | inicioGuard elige destino por rol; wildcard vuelve a inicio. |

### 6.3 Vercel

vercel.json declara build npm run build:vercel, output dist/EduTrack/browser, rewrite global SPA hacia /index.html y CSP. scripts/build-vercel.mjs exige EDUTRACK_API_URL como URL absoluta HTTP/HTTPS; escribe runtime-config.js temporal, ejecuta build Angular production y restaura el placeholder. Firebase Web se inyecta desde variables públicas opcionales.

No se pudo ejecutar la compilación en este entorno. La configuración conectada, raíz, rama Production y variables efectivas deben revisarse en la consola de Vercel. Si Network muestra CSP distinto al repo, revisar cabeceras agregadas por el panel/proxy: políticas duplicadas se intersectan.

## 7. Base de datos Supabase

No se consultó el proyecto Supabase. El repo carece de dump completo. Los nombres entre comillas dobles son identificadores case-sensitive de PostgreSQL.

| Tabla | Campos/relación comprobables en código o definición proporcionada |
|---|---|
| Estudiantes | Código usa Id_Estudiante, Nombre, Matricula, Grupo, Correo_Institucional. |
| Credenciales_rfid | id_Tarjeta, UID_tarjeta, Id_Estudiante, Propietario, Vigencia_inicio, Vigencia_termino. Join a Estudiantes por Id_Estudiante. |
| Asistencia | id_asistencia, Fecha, Hora_Entrada, Hora_Salida, Asistencia, Estado, Id_Estudiante. |
| Registros_accesos | Código inserta Fecha_Hora, Id_Dispositivo, Id_Estudiante, Id_Tarjeta, Tipo_Evento, Resultado. |
| Dispositivos | Id_Dispositivo, Codigo_Dispositivo, Nombre, Estado, Ultimo_Contacto usados por código. |
| Horarios | id_Horario, Dia_semana, Grupo, Hora_de_entrada, Hora_de_salida, Tolerancia. |
| Tutores | Id_Tutor, Nombre, Telefono, Correo, auth_user_id. |
| Administradores | auth_user_id y Rol usados por seguridad. |
| Estudiante_Tutor | Id_Estudiante, Id_Tutor, Parentesco, Autorizado. |
| Maestros | Definición aportada por responsable: Id_Maestro INTEGER PK identity; Nombre VARCHAR(150) NOT NULL; UID_tarjeta VARCHAR(100) UNIQUE NOT NULL; Estado VARCHAR(20) con valores activo/inactivo. No hay SQL de esta tabla versionado. |
| Permisos_Salida | Definición aportada por responsable: Id_Permiso BIGINT PK; Id_Maestro BIGINT → Maestros.Id_Maestro; Id_Alumno INTEGER → Estudiantes.Id_Estudiante; Fecha_Hora TIMESTAMPTZ DEFAULT NOW(); Codigo_Dispositivo TEXT → Dispositivos.Codigo_Dispositivo; Estado TEXT DEFAULT autorizado. No hay SQL de esta tabla versionado. |
| Preferencias_Tutor | Migración define auth_user_id PK/FK auth.users ON DELETE CASCADE y notificaciones_habilitadas. |
| Configuracion_Plantel | Migración define id, nombre, direccion, telefono, correo. |
| Dispositivos_FCM | Solo propuesta SQL, no asumir que exista/aplicó. |
| auth.users | Tabla administrada por Supabase Auth, referenciada por migraciones. |

La estructura de Maestros y Permisos_Salida procede del esquema aportado por el responsable en la conversación anterior, no de SQL del repo. El código asocia permisos con maestro, estudiante y código de dispositivo; las restricciones/ON DELETE reales requieren verificación del panel.

### 7.1 RLS y SQL

- backend/migrations/20261108_preferencias_y_configuracion_plantel.sql crea Preferencias_Tutor y Configuracion_Plantel y activa RLS en ambas; no crea policies.
- backend/migrations/PROPUESTA_dispositivos_fcm.sql está explícitamente marcada propuesta/no ejecutar sin aprobación. Crea tabla, índice y activa RLS; no crea policy.
- No se encontraron definiciones SQL versionadas de funciones/triggers, ni migración inicial de las tablas escolares. Eso no demuestra que estén ausentes en remoto.
- FastAPI se conecta directamente a PostgreSQL; revisar el rol y cómo RLS afecta esa conexión.

Antes de aplicar SQL: consultar Tables, Policies, Functions y Triggers de Supabase; comparar estado; hacer backup y probar restauración staging; aprobar y registrar migración. El repositorio no contiene Supabase CLI/configuración de migraciones automáticas.

### 7.2 Conexión

DATABASE_HOST/PORT/NAME/USER/PASSWORD configuran psycopg (timeout 10 s; defaults local localhost:5432/edutrack). SUPABASE_URL y SUPABASE_ANON_KEY configuran el cliente Auth. Obtener valores en Project Settings de Supabase y cargarlos en secreto, no en Git.

## 8. Despliegue en producción

DEPLOYMENT.md documenta API https://edutrack-api-i61z.onrender.com y frontend https://edu-track-c4ka.vercel.app. No se verificó su disponibilidad, titularidad ni estado de despliegue.

### 8.1 Render backend

render.yaml declara:

| Campo | Configuración |
|---|---|
| Servicio | web, nombre edutrack-api, runtime python. |
| Root directory | backend. |
| Build command | pip install -r requirements.txt |
| Start command | uvicorn app.main:app --host 0.0.0.0 --port $PORT |
| Health check | /health |
| Variables | PostgreSQL, Supabase Auth, CORS, RFID, Firebase Admin, Resend. |

DATABASE_PORT=5432, DATABASE_NAME=postgres, CORS_ORIGINS=https://edu-track-c4ka.vercel.app y RFID_DEBOUNCE_SECONDS=5 tienen valores en YAML; variables secretas aparecen sync:false. Configurar en Render Environment, revisar Logs, desplegar commit aprobado y probar /health, /health/db y /docs. La rama y variables efectivas deben confirmarse en el panel.

### 8.2 Vercel frontend

vercel.json declara npm run build:vercel y dist/EduTrack/browser; fallback de rutas Angular a index. EDUTRACK_API_URL es obligatoria para build. Variables Firebase_WEB_* son opcionales/públicas. Revisar Preview antes de promover a Production. El repo no revela proyecto conectado, raíz efectiva ni rama de producción.

### 8.3 Actualización y rollback

No hay workflow CI, Docker ni script de rollback. Publicar commit aprobado en rama conectada y revisar build/logs. Para volver atrás, seleccionar deployment anterior en el proveedor o desplegar un commit verificado, comprobando compatibilidad con esquema actual. Procedimiento de aprobación y commit productivo pendiente.

## 9. Hardware RFID

### 9.1 Conexiones

Firmware principal: reader_service/arduino/lector_rfid/lector_rfid.ino. Comentario/código usa Arduino UNO. HARDWARE.md menciona UNO/Nano; Nano no se verificó. Sketch usa SPI, SoftwareSerial y MFRC522.

| Módulo | Señal | UNO | Observación |
|---|---|---|---|
| RC522 | SDA/SS | D10 | PIN_SS=10 |
| RC522 | SCK | D13 | SPI |
| RC522 | MOSI | D11 | SPI |
| RC522 | MISO | D12 | SPI |
| RC522 | RST | D9 | PIN_RST=9 |
| RC522 | VCC | 3.3 V | No alimentar señales a 5 V según HARDWARE.md. |
| RC522 | GND | GND | Tierra común |
| HC-05 | TXD | D2 / RX SoftwareSerial | PIN_BT_RX=2 |
| HC-05 | RXD | D3 / TX SoftwareSerial | PIN_BT_TX=3; usar divisor de voltaje. |
| HC-05 | GND | GND | Tierra común |
| HC-05 | VCC | Según placa | Modelo/voltaje exacto pendiente. |

Arduino manda UID:<HEX> en mayúsculas. Baud 9600; UID admitidos 8/14/20 caracteres hex (4/7/10 bytes). REARM_DELAY_MS es 400 ms. HC-05 lleva lectura serial por Bluetooth RFCOMM; FastAPI recibe HTTP desde el proceso Python.

### 9.2 Compilar y verificar

Abrir reader_service/arduino/lector_rfid/lector_rfid.ino en Arduino IDE, instalar MFRC522 desde el gestor del IDE, seleccionar Arduino UNO y puerto correcto, usar Verificar y Subir. No hay versiones IDE/core/MFRC522 fijadas ni arduino-cli configurado; no se certifica comando de compilación reproducible. Verificar lectura con HC-05/receptor y logs; prueba física pendiente.

## 10. Servicio receptor RFID

### 10.1 Arranque

Archivo: **/home/chato/EduTrack/reader_service/bluetooth_receiver.py**. Dependencias: pyserial>=3.5,<4.0 y requests==2.34.2. Abre RFCOMM, lee UID, consulta primero /rfid/reader/capture, y si no se consume manda /rfid/lecturas. Heartbeat cada 15 s; timeout serial 1 s; reconecta cada 3 s; deduplicación local 2 s.

Instalar en Fedora según HARDWARE.md:

~~~bash
cd /home/chato/EduTrack
python3 -m venv .venv-reader
source .venv-reader/bin/activate
pip install -r reader_service/requirements.txt
sudo dnf install bluez bluez-tools
sudo systemctl enable --now bluetooth
~~~

Emparejar el módulo con bluetoothctl usando MAC/PIN reales (no verificados). Mantener RFCOMM en una terminal:

~~~bash
sudo rfcomm release 0 2>/dev/null || true
sudo rfcomm connect 0 <MAC_HC05> 1
~~~

Verificar:

~~~bash
rfcomm -a
ls -l /dev/rfcomm0
~~~

En otra terminal, API local:

~~~bash
cd /home/chato/EduTrack
source .venv-reader/bin/activate
export EDUTRACK_API_URL=http://localhost:8000
export EDUTRACK_DEVICE_CODE=CODIGO_DE_DISPOSITIVO_ACTIVO
export EDUTRACK_INGESTA_TOKEN=TOKEN_INGESTA_DE_DESARROLLO
export EDUTRACK_RFID_TOKEN=TOKEN_RFID_DE_DESARROLLO
python reader_service/bluetooth_receiver.py --port /dev/rfcomm0 --baud 9600
~~~

El código debe existir y estar activo en Dispositivos. Para API remota usar HTTPS. El proceso registra logs en stdout/stderr. No hay unidad systemd, supervisor ni arranque automático versionado. No iniciar dos receptores sobre el mismo puerto.

Estado backend: GET /rfid/reader/status (admin, heartbeat reciente); eventos: GET /rfid/reader/events?after=0. El receptor muestra conexión, UID y errores HTTP/serial.

## 11. Variables de entorno

Fuentes: backend/.env.example, render.yaml, app/config.py, database.py, scripts/build-vercel.mjs y bluetooth_receiver.py.

| Variable | Componente | Descripción | Obligatoria |
|---|---|---|---|
| DATABASE_HOST | API | Host PostgreSQL. | Sí para endpoints de datos. |
| DATABASE_PORT | API | Puerto; default 5432. | Según DB. |
| DATABASE_NAME | API | Base; default local edutrack; YAML Render postgres. | Sí. |
| DATABASE_USER | API | Usuario PostgreSQL. | Sí. |
| DATABASE_PASSWORD | API | Contraseña DB. | Sí en entorno real. |
| SUPABASE_URL | API | URL proyecto Auth. | Sí para Auth. |
| SUPABASE_ANON_KEY | API | Clave anon para GoTrue. | Sí para Auth. |
| RFID_INGEST_TOKEN | API/receptor | Captura y heartbeat; receptor EDUTRACK_RFID_TOKEN. | Sí para ese flujo. |
| INGESTA_TOKEN | API | Header X-Ingesta-Token para RFID normal. | Sí para ingesta normal. |
| RFID_DEBOUNCE_SECONDS | API | Antirrebote; default 5, mínimo 1. | No. |
| CORS_ORIGINS | API | Orígenes separados por coma; código suma local y dominio Vercel. | No. |
| VINCULACION_CODIGO_EXPIRACION_MINUTOS | Render/env example | Declarada como 15, sin lectura encontrada en código. | No según código observado. |
| FIREBASE_PROJECT_ID | API | Firebase Admin. | Opcional; requerido con credenciales para push. |
| FIREBASE_CLIENT_EMAIL | API | Cuenta servicio Firebase. | Opcional. |
| FIREBASE_PRIVATE_KEY | API | Clave privada Firebase; permite saltos \n. | Opcional; secreto. |
| FIREBASE_SERVICE_ACCOUNT_PATH | API | JSON externo; default ~/.config/edutrack/firebase-service-account.json. | Opcional. |
| RESEND_API_KEY | API | Correo iniciado por app. | Opcional. |
| EMAIL_FROM | API | Remitente Resend. | Opcional. |
| EDUTRACK_API_URL | Vercel build | URL absoluta de API, obligatoria para build script. | Sí en Vercel. |
| FIREBASE_WEB_API_KEY | Vercel/frontend | Firebase Web público. | Opcional. |
| FIREBASE_WEB_AUTH_DOMAIN | Vercel/frontend | Firebase Web. | Opcional. |
| FIREBASE_WEB_PROJECT_ID | Vercel/frontend | Firebase Web. | Opcional. |
| FIREBASE_WEB_STORAGE_BUCKET | Vercel/frontend | Firebase Web. | Opcional. |
| FIREBASE_WEB_MESSAGING_SENDER_ID | Vercel/frontend | Firebase Messaging. | Opcional. |
| FIREBASE_WEB_APP_ID | Vercel/frontend | Firebase Web. | Opcional. |
| FIREBASE_WEB_VAPID_KEY | Vercel/frontend | Clave pública Web Push. | Opcional para FCM Web. |
| EDUTRACK_BT_PORT | Receptor | Puerto serial, default /dev/rfcomm0; opción --port. | No si default. |
| EDUTRACK_BT_BAUD | Receptor | Baud, default 9600; opción --baud. | No si default. |
| EDUTRACK_API_URL | Receptor | URL API; default localhost:8000; opción --api-url. | Sí si API remota. |
| EDUTRACK_DEVICE_CODE | Receptor | Código dispositivo activo; opción --device-code. | Sí. |
| EDUTRACK_INGESTA_TOKEN | Receptor | Igual valor que INGESTA_TOKEN; opción --token. | Sí. |
| EDUTRACK_RFID_TOKEN | Receptor | Igual que RFID_INGEST_TOKEN; fallback token ingesta. | Recomendado/requerido si no comparte fallback. |

Ejemplo ficticio local:

~~~dotenv
DATABASE_HOST=db.proyecto-ficticio.supabase.co
DATABASE_PORT=5432
DATABASE_NAME=postgres
DATABASE_USER=usuario_desarrollo
DATABASE_PASSWORD=REEMPLAZAR_LOCALMENTE
SUPABASE_URL=https://proyecto-ficticio.supabase.co
SUPABASE_ANON_KEY=CLAVE_ANON_FICTICIA
INGESTA_TOKEN=GENERAR_TOKEN_ALEATORIO
RFID_INGEST_TOKEN=GENERAR_TOKEN_RFID
RFID_DEBOUNCE_SECONDS=5
CORS_ORIGINS=http://localhost:4200,https://frontend.example.invalid
~~~

SMTP OTP se configura en Supabase Auth, no en una variable SMTP backend. Firebase Web API key/VAPID son públicos; Firebase private key, DB password y tokens son secretos. No incluir contraseñas, tokens ni service_role en el frontend/documentación.

**Hallazgo:** backend/.env.example versionado contiene un valor literal con apariencia de token RFID. No se reproduce. Si fue válido alguna vez, revocarlo y generar otro; considerar reemplazarlo por un marcador ficticio.

## 12. Pruebas y verificación

Comandos disponibles:

~~~bash
# Backend, desde backend; pytest no está en requirements.txt
cd /home/chato/EduTrack/backend
python -m pytest

# Frontend, desde raíz
cd /home/chato/EduTrack
npm test
npm run build

# Dos pruebas receptor seguras que no invocan el bucle de arranque:
cd /home/chato/EduTrack/reader_service/tests
PYTHONPATH=.. python -m unittest \
  test_bluetooth_receiver.BluetoothReceiverTests.test_extrae_y_valida_uids \
  test_bluetooth_receiver.BluetoothReceiverTests.test_envia_al_endpoint_existente_y_suprime_repeticion -v

# Sintaxis Python, no sustituye tests
python3 -m compileall -q backend/app backend/tests reader_service
~~~

| Prueba | Comando/procedimiento | Esperado | Observado en esta inspección |
|---|---|---|---|
| Suite backend | cd backend && python -m pytest | Corre backend/tests. | No disponible: falta módulo pytest. |
| Reglas asistencia/auth/roles/import | Tests en backend/tests. | Comportamiento de tests mockeados. | No ejecutado por falta de pytest/dependencias. |
| Permisos RFID | backend/tests/test_permisos_salida.py | Rechazo UID inválido, estado y filtros. | No ejecutado por falta de pytest. |
| Receptor | Dos pruebas específicas sin main(), listadas arriba. | Parser y cliente HTTP con mocks. | Pasaron las dos en el checkout. Suite completa pasó en copia temporal aislada sin reader_service/.env. |
| Angular | npm test | Pruebas Angular con builder unit-test. | Falló antes de ejecutar: ng: command not found. |
| Build Angular | npm run build | Compilación configurada por angular.json. | Falló antes de compilar: ng: command not found. |
| DB | GET /health/db | status ok y SELECT 1. | No probado contra DB real. |
| Supabase Auth | Login/OTP staging y /auth/me | JWT y perfil válidos. | No probado contra proyecto. |
| RFID físico/asistencia | Tarjeta con receptor/API/DB staging. | Heartbeat y registro esperado. | Pendiente; hardware no conectado. |
| Sintaxis Python | python3 -m compileall -q ... | Sin errores sintácticos. | Pasó en revisión. |
| JSON Vercel | node -e con JSON.parse(vercel.json) | Parseo válido. | Pasó en revisión. |
| Git whitespace | git diff --check | Sin errores whitespace. | Pasó antes de crear este documento; repetir al integrar. |

La suite completa del receptor tiene una precaución: test_no_inicia_sin_token_de_ingesta llama main(), y cargar_configuracion_local() lee reader_service/.env aun si el test limpia el entorno del proceso. Si ese archivo contiene tokens, la prueba puede entrar al bucle de reconexión, abrir RFCOMM e intentar contactar la API. En esta revisión la ejecución directa se interrumpió; la suite completa se pasó después en una copia temporal sin ese archivo local. No ejecutar la suite completa en un equipo operativo sin aislarla o corregir ese test. No se marcan como aprobados tests/build que no llegaron a ejecutarse. npm ci offline no pudo instalar dependencias porque faltaba un paquete en caché. No se hicieron escrituras de prueba en Supabase.

## 13. Respaldo y recuperación

El repo no contiene jobs de respaldo, retención, restauración, RPO/RTO ni automatización de rollback. Revisar Supabase → Database → Backups y acordar dichos objetivos. Para dump adicional hace falta pg_dump compatible y acceso DB. Ejemplo Bash que toma credenciales locales protegidas y crea formato custom con umask restrictivo:

~~~bash
cd /home/chato/EduTrack
set -a
source backend/.env
set +a
read -rsp 'DATABASE_PASSWORD: ' PGPASSWORD
printf '\n'
export PGPASSWORD
umask 077
pg_dump --host "$DATABASE_HOST" --port "$DATABASE_PORT" \
  --username "$DATABASE_USER" --dbname "$DATABASE_NAME" \
  --format=custom --no-owner \
  --file "backup-edutrack-$(date +%Y%m%d-%H%M%S).dump"
unset PGPASSWORD
~~~

Prueba restauración solo a destino aislado/aprobado. --clean/--if-exists elimina objetos destino:

~~~bash
read -rsp 'DATABASE_PASSWORD de destino: ' PGPASSWORD
printf '\n'
export PGPASSWORD
pg_restore --host "$DATABASE_HOST" --port "$DATABASE_PORT" \
  --username "$DATABASE_USER" --dbname "$DATABASE_NAME" \
  --no-owner --clean --if-exists \
  backup-edutrack-AAAAMMDD-HHMMSS.dump
unset PGPASSWORD
~~~

Validar primero staging, objetos, datos, constraints y RLS. Confirmar que permisos de PostgreSQL y alcance del dump cubran los datos necesarios; no asumir que incluye objetos Auth gestionados.

Recuperación:

- **API:** checkout del commit aprobado, instalar requirements, reponer secretos en gestor del entorno y validar /health y /health/db.
- **Web:** checkout commit, npm ci, configurar Vercel variables, npm run build:vercel y validar Preview antes de promover.
- **Firmware/receptor:** recuperar fuentes del commit elegido, reconstruir con versiones de Arduino verificadas, recrear venv y configurar secretos/dispositivo por fuera de Git.
- **Cloud rollback:** seleccionar deployment anterior en panel o volver a desplegar commit conocido. Confirmar compatibilidad con DB.
- **Verificación final:** health, DB, login/rol, consulta autorizada, heartbeat y flujo controlado en staging.

## 14. Solución de problemas

| Síntoma | Diagnóstico y acción |
|---|---|
| CORS en navegador | Comparar Origin con CORS_ORIGINS y orígenes fijos en main.py; revisar preflight/métodos/headers; desplegar cambio exacto. |
| /health bien, /health/db 503 | Revisar DATABASE_HOST/PORT/NAME/USER/PASSWORD, red y configuración del proveedor; revisar logs API. |
| Auth 401/configuración | Revisar SUPABASE_URL, SUPABASE_ANON_KEY, JWT, OTP y correo verificado. |
| Auth 403 | Revisar rol persistido en Administradores o existencia en Tutores. No confiar en rol frontend. |
| ng no encontrado | Ejecutar npm ci desde raíz y revisar versión de Node/npm y logs de instalación. |
| Runtime config vacío/API URL no válida | Vercel build requiere EDUTRACK_API_URL absoluta HTTP/HTTPS; validar runtime-config.js por Network/MIME. |
| Script bloqueado CSP | Repo permite self y www.gstatic.com; inspeccionar cabecera efectiva y políticas adicionales agregadas por proxy/Vercel. |
| Firebase no configurado | Opcional: configurar archivo fuera del repo o las tres variables Admin; revisar /health/firebase. |
| Registro FCM 503 | Dispositivos_FCM es propuesta SQL, comprobar existencia; no aplicar sin aprobación. |
| HC-05 no aparece | Revisar Bluetooth, emparejamiento, MAC/PIN, rfcomm -a, /dev/rfcomm0 y permisos. |
| Receptor no abre serial | Mantener rfcomm connect corriendo; comprobar EDUTRACK_BT_PORT/BAUD; no abrir puerto desde otro proceso. |
| Dispositivo RFID inactivo/desconocido | EDUTRACK_DEVICE_CODE debe coincidir con registro activo; comprobar heartbeat y /rfid/reader/status. |
| RFID 401 | Alinear INGESTA_TOKEN con EDUTRACK_INGESTA_TOKEN para /rfid/lecturas. Para heartbeat/captura alinear RFID_INGEST_TOKEN con EDUTRACK_RFID_TOKEN. |
| UID no llega | Revisar SPI, 3.3 V RC522, D10-D13/D9, TX/RX HC-05 D2/D3, firmware y logs. Solo 4/7/10-byte UID admitido. |
| Error guardando permiso | Comparar tablas/tipos/defaults/FK reales, estado maestro y vigencia/asociación de tarjeta; revisar secuencia/identity de Id_Permiso. No cambiar esquema a ciegas. |
| OTP no llega | SMTP/plantillas corresponden a Supabase Auth; consultar CONFIGURAR_GMAIL_SUPABASE.md y logs Auth. |

Logs locales de Uvicorn/receptor van a stdout/stderr. En producción revisar Logs de Render según DEPLOYMENT.md. No hay stack central de logs en el repo.

## 15. Información pendiente de verificación

1. Nombre oficial ASISTEC/EduTrack.
2. Rama conectada a producción y ramas reales de Render/Vercel.
3. Disponibilidad, titularidad y configuración efectiva de las URLs cloud documentadas.
4. Esquema Supabase íntegro: columnas, tipos, defaults, PK/FK, constraints, índices, RLS/policies, funciones y triggers. En particular Maestros, Permisos_Salida, identidad de Id_Permiso y estado de las migraciones.
5. Rol PostgreSQL y conexión/SSL requeridos en hosting.
6. Eliminar/revocar el valor con apariencia de token versionado en backend/.env.example si pudo ser válido.
7. Versión Node oficialmente soportada; repo no fija engines aunque declara npm 11.19.0.
8. Dependencias de test: pytest falta en requirements; ejecutar suites una vez disponible.
9. Versión Arduino IDE/CLI, core AVR y biblioteca MFRC522; compilar en placa real.
10. Variante eléctrica HC-05, voltaje VCC/RXD y cableado instalado.
11. MAC/PIN del módulo, emparejamiento RFCOMM y permisos de usuario.
12. Prueba de extremo a extremo en staging de heartbeat, asistencia, asociación, permiso, desconexión y antirrebote.
13. Confirmar si VINCULACION_CODIGO_EXPIRACION_MINUTOS está obsoleta: declarada en env/YAML pero sin uso encontrado.
14. Cabecera CSP efectiva del deployment; no se consultó Vercel/proxy.
15. Política de backup, retención, RPO/RTO y restauración Supabase.
16. Automatización/reinicio/monitor de servicio receptor; no hay unidad de sistema versionada.
17. Configuración SMTP, Firebase y Resend en proyectos de staging/producción.
18. Repetir tests y build Angular en entorno con dependencias; backend no ejecutó por falta de pytest y Angular por falta de ng/node_modules.

