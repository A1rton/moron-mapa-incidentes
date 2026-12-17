#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
test -n "${DEMO_ADMIN_PASSWORD:-}" || { echo 'Falta DEMO_ADMIN_PASSWORD'; exit 1; }
export MORON_PUBLIC_ORIGIN="${RENDER_EXTERNAL_URL:-${DEMO_PUBLIC_ORIGIN:-}}"
[[ "$MORON_PUBLIC_ORIGIN" == https://* ]] || { echo 'Configurá el origen HTTPS'; exit 1; }
export MORON_APP_ENV=production MORON_PORTFOLIO_DEMO=1
unset ADMIN_SETUP_TOKEN
export PORT="${PORT:-10000}"
[[ "$PORT" =~ ^[0-9]{2,5}$ ]] || exit 1
(( 10#$PORT >= 1024 && 10#$PORT <= 65535 )) || exit 1
sed -i "s/^Listen 80$/Listen $PORT/" /etc/apache2/ports.conf
sed -i "s/<VirtualHost \*:80>/<VirtualHost *:$PORT>/" /etc/apache2/sites-available/000-default.conf
state=$(mktemp -d /tmp/moron-demo.XXXXXXXX)
chmod 755 "$state"
install -d -o mysql -g mysql "$state/db" "$state/run"
mariadb-install-db --user=mysql --datadir="$state/db" --auth-root-authentication-method=socket --skip-test-db >/dev/null
mariadbd --user=mysql --datadir="$state/db" --socket="$state/run/db.sock" --pid-file="$state/run/db.pid" --bind-address=127.0.0.1 --port=3306 --innodb-buffer-pool-size=64M --key-buffer-size=8M --max-connections=20 --performance-schema=OFF --tmp-table-size=8M --max-heap-table-size=8M --skip-log-bin --log-error="$state/db/server.log" &
db_pid=$!
web_pid=
finish() {
  if [[ -n "$web_pid" ]]; then kill "$web_pid" 2>/dev/null || true; fi
  kill "$db_pid" 2>/dev/null || true
  wait || true
}
trap finish EXIT
trap 'exit 0' TERM INT
for ((i=0;i<60;i++)); do
  mariadb-admin --socket="$state/run/db.sock" ping --silent && break
  kill -0 "$db_pid" || exit 1
  sleep 1
done
mariadb-admin --socket="$state/run/db.sock" ping --silent
# The supplied schema is installed into this brand-new private database only.
mariadb --socket="$state/run/db.sock" < /opt/demo/schema.sql
dbpass=$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')
mariadb --socket="$state/run/db.sock" <<SQL
CREATE USER 'moron_demo'@'127.0.0.1' IDENTIFIED BY '$dbpass';
GRANT SELECT, INSERT, UPDATE, DELETE ON moron_incidentes.* TO 'moron_demo'@'127.0.0.1';
SQL
export DB_HOST=127.0.0.1 DB_PORT=3306 DB_NAME=moron_incidentes DB_USER=moron_demo DB_PASSWORD="$dbpass"
php /opt/demo/seed.php
unset DEMO_ADMIN_PASSWORD dbpass
# PHP/Apache processes serve the app with the canonical origin (Render terminates TLS).
umask 022
apache2-foreground &
web_pid=$!
wait -n "$db_pid" "$web_pid"
