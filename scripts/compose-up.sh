#!/bin/sh
# Start MySQL + WSO2 APIM (image under test) with the MySQL deployment.toml, through the Docker API only.
set -eu
docker compose up -d --build mysql
docker compose create apim
CID=$(docker compose ps -a -q apim)
MSYS_NO_PATHCONV=1 docker cp conf/deployment.toml "$CID:/home/wso2carbon/wso2am-4.7.0/repository/conf/deployment.toml"
docker compose up -d apim
