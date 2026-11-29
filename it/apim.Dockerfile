# Integration-test flavour of the image under test: same image, MySQL deployment.toml baked in
# (no bind mount needed, works from Jenkins through the Docker API).
ARG IMAGE=sab4r/wso2am-custom:local
FROM ${IMAGE}
COPY --chown=wso2carbon:wso2 conf/deployment.toml /home/wso2carbon/wso2am-4.7.0/repository/conf/deployment.toml
