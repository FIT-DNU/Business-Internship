#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

exec 9>>.odoo-wsl.lock
if ! flock -n 9 || python3 scripts/odoo_process.py status --quiet; then
    printf '%s\n' 'Odoo đã chạy hoặc đang khởi tạo. Dùng ./status.sh để kiểm tra.' >&2
    exit 1
fi

packages=(curl ca-certificates postgresql postgresql-client build-essential
          libldap2-dev libsasl2-dev libpq-dev libxml2-dev libxslt1-dev libffi-dev)
missing=()
for package in "${packages[@]}"; do
    if [[ $(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null) != installed ]]; then
        missing+=("$package")
    fi
done
if ((${#missing[@]})); then
    sudo apt-get update
    sudo apt-get install -y "${missing[@]}"
fi

if ! pg_isready -q; then
    sudo systemctl start postgresql
    pg_isready
fi
db_user=$(id -un)
if ! psql -d postgres -Atqc 'SELECT 1' >/dev/null 2>&1; then
    sudo -u postgres createuser --createdb "$db_user"
fi

uv_bin=$(command -v uv || true)
if [[ -z $uv_bin ]]; then
    uv_bin="$HOME/.local/bin/uv"
fi
if [[ ! -x $uv_bin ]]; then
    curl -fsSL https://astral.sh/uv/install.sh |
        env UV_INSTALL_DIR="$HOME/.local/bin" UV_NO_MODIFY_PATH=1 sh
    uv_bin="$HOME/.local/bin/uv"
fi

if [[ ! -x venv/bin/python ]]; then
    "$uv_bin" venv --python 3.12 venv
fi
requirements_hash=$(sha256sum requirements.txt | cut -d ' ' -f 1)
stamp=venv/.ttdn-requirements
if [[ ! -f $stamp || $(cat "$stamp") != "$requirements_hash" ]]; then
    "$uv_bin" pip install --python venv/bin/python -r requirements.txt
    printf '%s\n' "$requirements_hash" > "$stamp"
fi

config=odoo-wsl.conf
if [[ ! -e $config ]]; then
    database=${ODOO_DATABASE:-ttdn_odoo20}
    port=${ODOO_HTTP_PORT:-8069}
    if [[ ! $database =~ ^[a-z_][a-z0-9_]{0,62}$ || ! $port =~ ^[0-9]{1,5}$ ]] ||
       ((10#$port < 1024 || 10#$port > 65535)); then
        printf 'Set a valid ODOO_DATABASE name and ODOO_HTTP_PORT (1024-65535).\n' >&2
        exit 2
    fi
    (umask 077; cat > "$config" <<EOF
[options]
addons_path = addons
db_user = $db_user
db_name = $database
list_db = False
http_interface = 127.0.0.1
http_port = $port
EOF
    )
fi

database=$(venv/bin/python -c 'import configparser, sys; c = configparser.ConfigParser(); c.read(sys.argv[1]); print(c.get("options", "db_name"))' "$config")
installed=$(psql -d "$database" -Atqc "SELECT count(*) FROM ir_module_module
    WHERE state = 'installed' AND name IN ('nhan_su', 'quan_ly_van_ban', 'auto_backup', 'muk_web_theme')" 2>/dev/null || true)
if [[ $installed != 4 ]]; then
    venv/bin/python odoo-bin.py -c "$config" -d "$database" \
        -i nhan_su,quan_ly_van_ban,auto_backup,muk_web_theme \
        --without-demo --stop-after-init
fi

exec venv/bin/python odoo-bin.py -c "$config"
