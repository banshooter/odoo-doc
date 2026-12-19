---
title: "Odoo 20.0 - Run and Deploy Guide"
---

# Odoo 20.0 - Run and Deploy Guide

> How to run this repository locally for development, and how to deploy it to
> a production server. Commands assume you are at the repository root
> (`/path/to/odoo`, the directory that contains `odoo-bin`).

## 1. Requirements

| Component | Version / notes |
| --- | --- |
| Python | **3.12 - 3.14** (`MIN_PY_VERSION`/`MAX_PY_VERSION` in `odoo/release.py`) |
| PostgreSQL | **16 or newer** (`MIN_PG_VERSION = 16`) |
| Python packages | `requirements.txt` (pinned to Ubuntu 24.04 / Debian 12-13 versions) |
| wkhtmltopdf | **0.12.6 with patched Qt** for PDF reports (optional for development) |
| System libs (to build wheels) | `libpq-dev`, `libldap2-dev`, `libsasl2-dev`, `libxml2-dev`, `libxslt1-dev`, `libjpeg-dev`, build tools |
| Chrome / Chromium | Only to run browser tests (tours) |
| Node.js | **Not required** to run Odoo. Assets are bundled by the server. |

## 2. Run locally (development)

### 2.1 macOS (Homebrew)

```sh
# PostgreSQL
brew install postgresql@16
brew services start postgresql@16
createuser -s "$USER"        # superuser role matching your login (dev only!)

# Libraries needed to build some Python packages
brew install libpq openldap libxml2 libxslt jpeg

# Python environment
cd /path/to/odoo
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip wheel
pip install -r requirements.txt
```

> If `python-ldap` or `psycopg2` fail to build, make sure Homebrew's `libpq`
> and `openldap` are on your `PATH`/`LDFLAGS`, or temporarily remove
> `python-ldap` from a local copy of the requirements (it is only needed by
> `auth_ldap`).

### 2.2 Ubuntu / Debian

```sh
sudo apt update
sudo apt install -y postgresql postgresql-client python3-venv python3-dev \
    build-essential libpq-dev libldap2-dev libsasl2-dev libxml2-dev libxslt1-dev libjpeg-dev
sudo -u postgres createuser -s "$USER"

cd /path/to/odoo
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Alternative: install all runtime deps as Debian packages
sudo ./setup/debinstall.sh
```

### 2.3 Start the server

```sh
source .venv/bin/activate

# Create a database and install the base module + an app
./odoo-bin -d odoo-dev -i base,sale --dev=all

# Open http://localhost:8069  (login: admin / password: admin on a fresh db)
```

Common flags:

| Flag | Meaning |
| --- | --- |
| `-d, --database` | Database to use (created on first `-i` if it does not exist). |
| `-i, --init mod1,mod2` | Install modules. |
| `-u, --update mod1,mod2` | Update modules (after changing fields, XML data). |
| `--addons-path=addons,../my-addons` | Where to find modules (default: `odoo/addons` + `addons`). Add your own directories here. |
| `--with-demo` / `--without-demo` | Load or skip demo data. |
| `--dev=all` | Auto-reload on Python changes, read views from XML files, verbose access errors. |
| `-p, --http-port` | HTTP port (default 8069). |
| `--stop-after-init` | Exit once install/update/tests are done. |
| `-c, --config FILE` | Read options from a config file. |
| `-s, --save` | Save current options to `~/.odoorc`. |
| `--log-level=debug` | Verbose logs. |

Using a config file is easiest:

```ini
; ~/.odoorc  (or pass with -c ./odoo-dev.conf)
[options]
db_host = False
db_port = False
db_user = False
db_password = False
addons_path = /path/to/odoo/odoo/addons,/path/to/odoo/addons,/path/to/my-addons
dev_mode = all
http_port = 8069
```

The config file can also be selected with the `ODOO_RC` environment variable,
and DB settings with the standard `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`,
`PGDATABASE` variables.

### 2.4 Other useful commands

```sh
./odoo-bin --help                         # all options
# Sub-commands always come first: ./odoo-bin <command> [options]
./odoo-bin help                           # list sub-commands
./odoo-bin shell -d odoo-dev              # Python shell with `env`
./odoo-bin scaffold my_module ../my-addons  # new module skeleton
./odoo-bin start --path ../my-addons      # quick start for a project folder

./odoo-bin module install -d odoo-dev sale_stock
./odoo-bin module upgrade -d odoo-dev sale
./odoo-bin module uninstall -d odoo-dev sale_stock

./odoo-bin db dump odoo-dev backup.zip    # db + filestore as zip
./odoo-bin db load restored backup.zip -n # restore and neutralize
./odoo-bin db duplicate odoo-dev odoo-copy
./odoo-bin db drop odoo-copy

./odoo-bin neutralize -d restored         # disable crons/mail servers etc. on a prod copy
```

### 2.5 Run tests

```sh
./odoo-bin -d test_db -i sale --test-enable --stop-after-init --without-demo
./odoo-bin -d test_db -u sale --test-tags /sale:TestSaleOrder --stop-after-init
```

Use a dedicated, throwaway database for tests.

## 3. Deploy to production

### 3.1 Choose an installation method

| Method | When to use |
| --- | --- |
| **Source checkout + venv** (this repo) | You run custom modules, follow the 20.0 branch, or want full control. Described below. |
| **Debian/Ubuntu package** | Official nightly `.deb` from <https://nightly.odoo.com>, or build it yourself with `setup/package.py`. Installs `/usr/bin/odoo`, `/etc/odoo/odoo.conf`, a systemd unit and an `odoo` system user (see `debian/`). |
| **Docker** | The official image `odoo:20.0` on Docker Hub, maintained outside this repo. (`setup/docker/` here only contains packaging build images, not a runtime image.) |
| **Odoo.sh / Odoo Online** | Managed hosting by Odoo S.A. |

### 3.2 Source install on Ubuntu 24.04 (step by step)

```sh
# 1. System user and directories
sudo adduser --system --group --home /opt/odoo --shell /bin/bash odoo
sudo mkdir -p /var/lib/odoo /var/log/odoo /etc/odoo
sudo chown odoo:odoo /var/lib/odoo /var/log/odoo

# 2. PostgreSQL (role WITHOUT superuser rights)
sudo apt install -y postgresql
sudo -u postgres createuser --createdb --no-superuser --no-createrole odoo

# 3. Code and dependencies
sudo -u odoo git clone --depth 1 --branch 20.0 https://github.com/odoo/odoo.git /opt/odoo/odoo
sudo apt install -y python3-venv python3-dev build-essential libpq-dev \
    libldap2-dev libsasl2-dev libxml2-dev libxslt1-dev libjpeg-dev
sudo -u odoo python3 -m venv /opt/odoo/venv
sudo -u odoo /opt/odoo/venv/bin/pip install -r /opt/odoo/odoo/requirements.txt

# 4. wkhtmltopdf 0.12.6 (patched Qt) for PDF reports
#    Download the .deb for your distribution from
#    https://github.com/wkhtmltopdf/packaging/releases and install it:
# sudo apt install ./wkhtmltox_0.12.6.1-*.deb
```

### 3.3 Production configuration

`/etc/odoo/odoo.conf` (owned by `odoo`, mode `640`):

```ini
[options]
; --- database
db_host = False          ; False = local unix socket
db_port = False
db_user = odoo
db_password = False
dbfilter = ^%d$          ; one database per (sub)domain; or a fixed name
list_db = False          ; hide database manager
admin_passwd = <long random master password>  ; hashed automatically when set from the UI

; --- paths
addons_path = /opt/odoo/odoo/odoo/addons,/opt/odoo/odoo/addons,/opt/odoo/custom-addons
data_dir = /var/lib/odoo
logfile = /var/log/odoo/odoo-server.log

; --- network
http_interface = 127.0.0.1   ; only the reverse proxy talks to Odoo
http_port = 8069
gevent_port = 8072
proxy_mode = True            ; trust X-Forwarded-* headers from the proxy

; --- multiprocessing
workers = 5                  ; ~ (2 x CPU cores) + 1
max_cron_threads = 1
limit_memory_soft = 2147483648   ; 2 GiB
limit_memory_hard = 2684354560   ; 2.5 GiB
limit_time_cpu = 600
limit_time_real = 1200
limit_request = 65536
```

Sizing rule of thumb: `workers = 2 * CPUs + 1`, each worker handling roughly 6
concurrent users; budget ~150 MB RAM per worker typical, up to `limit_memory_hard` peak.

**`workers > 0` is mandatory in production** so that the gevent process for
websockets (`/websocket`, live chat, notifications) is started.

### 3.4 systemd service

`/etc/systemd/system/odoo.service` (based on `debian/odoo.service`):

```ini
[Unit]
Description=Odoo
After=network.target postgresql.service

[Service]
Type=simple
User=odoo
Group=odoo
ExecStart=/opt/odoo/venv/bin/python3 /opt/odoo/odoo/odoo-bin --config /etc/odoo/odoo.conf
KillMode=mixed
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```sh
sudo systemctl daemon-reload
sudo systemctl enable --now odoo
sudo journalctl -u odoo -f          # or tail -f /var/log/odoo/odoo-server.log
```

Initialize the first database (or use the web database manager before setting `list_db = False`):

```sh
sudo -u odoo /opt/odoo/venv/bin/python3 /opt/odoo/odoo/odoo-bin \
    -c /etc/odoo/odoo.conf -d mycompany -i base --without-demo --stop-after-init
```

### 3.5 Reverse proxy (nginx + HTTPS)

```nginx
upstream odoo      { server 127.0.0.1:8069; }
upstream odoochat  { server 127.0.0.1:8072; }

map $http_upgrade $connection_upgrade {
    default upgrade;
    ''      close;
}

server {
    listen 80;
    server_name erp.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name erp.example.com;

    ssl_certificate     /etc/letsencrypt/live/erp.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/erp.example.com/privkey.pem;

    proxy_read_timeout 720s;
    proxy_connect_timeout 720s;
    proxy_send_timeout 720s;
    client_max_body_size 100m;

    # Websocket (bus) -> gevent worker
    location /websocket {
        proxy_pass http://odoochat;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $connection_upgrade;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Everything else -> HTTP workers
    location / {
        proxy_pass http://odoo;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_redirect off;
    }

    gzip on;
    gzip_types text/css text/plain text/xml application/xml application/javascript application/json;
}
```

Get a certificate with `certbot --nginx -d erp.example.com`.

### 3.6 Alternative: WSGI server

`setup/odoo-wsgi.example.py` shows how to run Odoo under gunicorn/uwsgi
(`gunicorn odoo.http:root --pythonpath . -c odoo-wsgi.py`). In that mode crons
and websockets are **not** handled; you must run a separate
`odoo-bin --no-http` process for crons and handle long polling separately.
The built-in prefork server is the recommended setup.

### 3.7 Docker (quick reference)

```yaml
# docker-compose.yml - uses the official image published on Docker Hub
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: odoo
      POSTGRES_PASSWORD: odoo
      POSTGRES_DB: postgres
    volumes: [db-data:/var/lib/postgresql/data]
  odoo:
    image: odoo:20.0
    depends_on: [db]
    ports: ["8069:8069", "8072:8072"]
    environment:
      HOST: db
      USER: odoo
      PASSWORD: odoo
    volumes:
      - odoo-data:/var/lib/odoo
      - ./custom-addons:/mnt/extra-addons
volumes:
  db-data:
  odoo-data:
```

To run *this checkout* in Docker instead, mount it over the image's Odoo
sources or build your own image from a Python base + `requirements.txt`.

### 3.8 Deploying a subset of apps (e.g. Inventory only)

Odoo is a **modular monolith**: every app (Inventory, Sales, Accounting, ...)
is a module running in the same server process against the same database.
Apps cannot be deployed as separate services, but you choose which modules
are **installed** in a database. Modules that are not installed have no
tables, no menus, and cost no memory or load time.

**Install only what you need.** Do the normal deployment above, then create
the database with just the app you want:

```sh
./odoo-bin -c /etc/odoo/odoo.conf -d warehouse -i stock --without-demo --stop-after-init
```

Odoo resolves the dependency tree from the module manifests. For `stock`
this installs 18 modules:

`base, web, bus, mail, portal, product, uom, resource, barcodes,
barcodes_gs1_nomenclature, base_address_extended, base_setup, auth_signup,
digest, html_editor, http_routing, web_tour, stock`

plus roughly 15-20 small `auto_install` helpers whose dependencies are now
present (`base_import`, `auth_totp`, `rpc`, `mail_bot`, ...): about 35 of
the ~650 modules. Accounting, Sales, Purchase, Manufacturing, Website, etc.
are not installed.

To see the direct dependencies of any app, read the `depends` key of its
`addons/<module>/__manifest__.py`.

**Optional: ship only that code.** To shrink an image or the code to audit,
copy just the required module directories into a separate folder and use it
in `addons_path`:

```ini
addons_path = /opt/odoo/odoo/odoo/addons,/opt/odoo/stock-only-addons
```

This is rarely worth it: if a dependency or an `auto_install` module is
missing, installation fails, and adding apps later means copying more
modules. Installing only `stock` gives the same runtime result.

**Add apps later** in the same database, from the Apps menu or with:

```sh
./odoo-bin module install -c /etc/odoo/odoo.conf -d warehouse purchase
```

Bridge modules install themselves automatically when both sides are present
(installing `purchase` next to `stock` adds `purchase_stock`).

**Scale parts independently** by running several processes on the same
code and database, each with a different role (each still loads every
installed module):

| Role | How |
| --- | --- |
| Web traffic | `workers = N` on one or more servers behind a load balancer; the data directory (filestore, sessions) must be shared between them. |
| Background jobs only | `odoo-bin -c ... --no-http --max-cron-threads=2` on a separate machine; set `max_cron_threads = 0` on the web servers. |
| Read-only queries | A PostgreSQL replica configured with `db_replica_host` / `db_replica_port`. |

**A truly separate Inventory service** means a separate Odoo instance (its
own database) with only `stock` installed, integrated with your other
systems through the JSON-2 API (`/json/2/<model>/<method>`, with an API
key). Records are then not shared between the two instances.

## 4. Operations

### 4.1 Updating the code

```sh
sudo -u odoo git -C /opt/odoo/odoo pull --ff-only
sudo -u odoo /opt/odoo/venv/bin/pip install -r /opt/odoo/odoo/requirements.txt
sudo systemctl restart odoo
```

Stable (20.0) fixes are designed to work after a simple pull + restart.
Update modules (`-u`) only when a release note or your own module change
requires it, and **always on a copy first**:

```sh
sudo systemctl stop odoo
sudo -u odoo /opt/odoo/venv/bin/python3 /opt/odoo/odoo/odoo-bin -c /etc/odoo/odoo.conf \
    -d mycompany -u my_module --stop-after-init
sudo systemctl start odoo
```

Upgrading to a **new major version** (e.g. 20.0 -> 21.0) requires a database
migration (Odoo's upgrade service, <https://upgrade.odoo.com>, or OpenUpgrade
for community); it is not a plain `git pull`.

### 4.2 Backups

A backup is **database + filestore** (`<data_dir>/filestore/<db>`):

```sh
# All-in-one zip (same format as the web database manager)
# (the sub-command comes first: odoo-bin db -c <conf> dump ...)
sudo -u odoo /opt/odoo/venv/bin/python3 /opt/odoo/odoo/odoo-bin db -c /etc/odoo/odoo.conf \
    dump mycompany /backups/mycompany-$(date +%F).zip

# Or manually
pg_dump -Fc mycompany > /backups/mycompany.dump
tar czf /backups/mycompany-filestore.tgz -C /var/lib/odoo/filestore mycompany
```

Restore to a staging copy with `odoo-bin db load staging backup.zip -n`
(`-n` neutralizes: disables outgoing mail, crons, payment providers, etc.).

### 4.3 Security checklist

- [ ] Strong `admin_passwd` (master password); `list_db = False`; `dbfilter` set.
- [ ] Odoo listens on `127.0.0.1` only; HTTPS terminated at the proxy; `proxy_mode = True`.
- [ ] PostgreSQL role is **not** a superuser; never run Odoo as `root`.
- [ ] Firewall: only 80/443 (and SSH) open.
- [ ] Regular, tested, off-site backups of DB **and** filestore.
- [ ] Change the default `admin` user password; enable 2FA for administrators.
- [ ] Keep the 20.0 checkout updated (security fixes land there).
- [ ] Consider `setup/sandboxing/` (bwrap/firejail) to confine the process.

### 4.4 Troubleshooting

| Symptom | Likely cause / fix |
| --- | --- |
| `psycopg2.OperationalError: could not connect` | PostgreSQL not running, or wrong `db_host`/`db_user`; check `pg_hba.conf`. |
| `role "xyz" does not exist` | Create the PostgreSQL role matching `db_user` (or your login in dev). |
| Live updates / chat not working, `/websocket` 404/400 | `workers = 0`, or nginx not routing `/websocket` to port 8072 with Upgrade headers. |
| Wrong redirect URLs (http instead of https) | `proxy_mode = True` missing, or proxy not sending `X-Forwarded-*`. |
| PDF reports are blank / unstyled | wkhtmltopdf missing or not the patched-Qt build; `web.base.url` must be reachable from the server. |
| Workers killed, `virtual memory limit reached` | Raise `limit_memory_soft/hard` or reduce load per worker. |
| Changed a field/view but nothing happens | Restart the server and update the module with `-u my_module` (or use `--dev=all` in development). |
| Module not found | Its parent directory is missing from `addons_path`; then "Update Apps List" in Apps. |
