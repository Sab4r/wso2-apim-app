# MySQL for the integration tests. The official WSO2 schema scripts are copied straight from the
# base image at build time (no copy versioned here, always in sync with wso2/wso2am:4.7.0).
# Built through the Docker API, so it also works from Jenkins (docker-outside-of-docker, no bind mount).
FROM wso2/wso2am:4.7.0 AS wso2

FROM mysql:8.0.46
COPY --from=wso2 /home/wso2carbon/wso2am-4.7.0/dbscripts/mysql.sql         /wso2-dbscripts/shared/mysql.sql
COPY --from=wso2 /home/wso2carbon/wso2am-4.7.0/dbscripts/apimgt/mysql.sql  /wso2-dbscripts/apimgt/mysql.sql
COPY 00-wso2-init.sh /docker-entrypoint-initdb.d/00-wso2-init.sh
