# Integration test runner (pytest), attached to the compose network (reaches apim:9443 and mysql:3306).
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /it
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --from=scripts wait-for-apim.sh /usr/local/bin/wait-for-apim.sh
COPY conftest.py test_api_lifecycle.py ./
RUN chmod +x /usr/local/bin/wait-for-apim.sh && useradd -m tester && mkdir -p /reports && chown tester /reports
USER tester
ENTRYPOINT ["sh", "-c", "wait-for-apim.sh \"$APIM_URL\" \"${WAIT_TIMEOUT:-600}\" && pytest -v --junitxml=/reports/junit-it.xml -o junit_suite_name=integration"]
