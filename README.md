# Agenda de Citas — Proyecto Docker (Equipo 6)

Aplicación web (Python/Flask) para **registrar y consultar citas** (solicitante, motivo, fecha y hora), conectada a **MariaDB**, contenerizada con **Docker Compose** sobre Ubuntu Server 24.04.

**Integrantes:** Aaron Guardia · Angel Zhang · Felipe Nuñez

## Arquitectura

```
Navegador (PC anfitrión)
   │  http://<IP-VM>:8080
   ▼
Ubuntu Server 24.04 (VM VMware)
   │  puerto 8080 publicado  →  5000 del contenedor
   ▼
┌──────────── red_interna (bridge) ────────────┐
│  web (imagen propia agenda-citas:1.0)        │
│     │  DB_HOST=db : 3306  (DNS interno)      │
│     ▼                                        │
│  db (mariadb:11.4)  ── 3306 NO publicado     │
│     │                                        │
└─────┼────────────────────────────────────────┘
      ▼
volumen nombrado datos_mariadb → /var/lib/mysql
```

## Estructura

```
proyecto-docker-equipo6/
├── app/
│   ├── app.py              # Flask: listar (GET /) y crear (POST /citas)
│   ├── requirements.txt    # Flask + PyMySQL
│   └── templates/index.html
├── db/init.sql             # Crea la tabla citas en el primer arranque
├── Dockerfile              # Imagen de la app web
├── compose.yaml            # Servicios web + db, red, volumen, variables
├── .env.example            # Plantilla de variables (sin claves reales)
└── README.md
```

## Requisitos

- Ubuntu Server 24.04 con Docker Engine y el plugin `docker-compose-plugin` (repositorio oficial apt de Docker, no snap).
- Usuario en el grupo docker: `sudo usermod -aG docker $USER` y volver a iniciar sesión.

## Levantar el proyecto desde cero

```bash
git clone https://github.com/Mashir06/proyecto-docker-equipo6.git proyecto-docker-equipo6
cd proyecto-docker-equipo6
cp .env.example .env
nano .env                       # cambiar las contraseñas
docker compose up -d --build
docker compose ps               # web: 0.0.0.0:8080->5000 ; db: 3306/tcp (sin flecha = no publicado)
hostname -I                     # IP de la VM
```

Abrir en el navegador del PC anfitrión: `http://<IP-DE-LA-VM>:8080`

## Pruebas obligatorias

| # | Prueba | Comandos |
|---|--------|----------|
| 1 | Construcción de imagen | `docker compose build` · `docker images` (ver `agenda-citas:1.0`) |
| 2 | Ciclo de vida y logs | `docker compose up -d` · `docker compose ps` · `docker compose logs web db` · `docker network ls` · `docker volume ls` |
| 3 | End-to-End | Registrar 2+ citas desde el navegador y verlas en la tabla |
| 4 | Persistencia | `docker compose down` (**sin -v**) · `docker compose up -d` · recargar el navegador: las citas siguen |
| 5 | Fallo y diagnóstico | Ver abajo |

Comprobar los datos directamente en MariaDB (desde dentro de la red, sin publicar 3306):

```bash
docker compose exec db mariadb -u agenda_user -p agenda -e "SELECT * FROM citas;"
```

### Prueba 5 — Simulación de fallo (BD detenida)

```bash
docker compose stop db            # provocar el fallo
# Navegador: la página da error 500 (Internal Server Error)
docker compose ps                 # db aparece detenido / no listado
docker compose logs --tail=20 web # pymysql.err.OperationalError: Can't connect to MySQL server on 'db'
docker compose start db           # corrección
# Recargar el navegador: vuelve a funcionar y los datos siguen ahí
```

Alternativa (puerto ocupado): `sudo ss -tulpn | grep 8080` muestra qué proceso usa el puerto; se libera o se cambia el mapeo en `compose.yaml`.

## Editar, eliminar y estado de las citas

- Cada fila tiene **Editar** (cambia datos y estado) y **Eliminar** (pide confirmación).
- Estados: `pendiente` (por defecto), `confirmada`, `cancelada`. Se filtran con los enlaces sobre la tabla (`/?estado=confirmada`).

### Migración si ya tienes datos

`init.sql` solo corre con el volumen vacío. Para añadir la columna `estado` sin perder citas:

```bash
docker compose exec db mariadb -u agenda_user -p agenda -e "ALTER TABLE citas ADD COLUMN estado ENUM('pendiente','confirmada','cancelada') NOT NULL DEFAULT 'pendiente';"
```

## Detener

```bash
docker compose down        # elimina contenedores y red; los datos se conservan en el volumen
docker compose down -v     # ⚠ también borra el volumen = se pierden TODAS las citas
```
