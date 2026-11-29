#!/bin/bash
# Runs once, on an empty data directory (docker-entrypoint-initdb.d).
# Creates apim_db + shared_db, the application user, and loads the official WSO2 schemas.
# Passwords come from the container environment (compose .env), never from this file.
set -euo pipefail
: "${MYSQL_ROOT_PASSWORD:?}" "${MYSQL_APIM_PASSWORD:?}"

mysql_root() { mysql --protocol=socket -uroot -p"$MYSQL_ROOT_PASSWORD" "$@"; }

mysql_root <<SQL
CREATE DATABASE IF NOT EXISTS apim_db   CHARACTER SET latin1;
CREATE DATABASE IF NOT EXISTS shared_db CHARACTER SET latin1;
CREATE USER IF NOT EXISTS 'apimadmin'@'%' IDENTIFIED BY '${MYSQL_APIM_PASSWORD}';
GRANT ALL PRIVILEGES ON apim_db.*   TO 'apimadmin'@'%';
GRANT ALL PRIVILEGES ON shared_db.* TO 'apimadmin'@'%';
FLUSH PRIVILEGES;
SQL

mysql_root shared_db < /wso2-dbscripts/shared/mysql.sql
mysql_root apim_db   < /wso2-dbscripts/apimgt/mysql.sql
echo "[wso2-init] apim_db and shared_db created and loaded"
