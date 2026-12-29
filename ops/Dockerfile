ARG BASE=python:3.11-slim
FROM ${BASE}
WORKDIR /tmp/atlas
COPY bi/metrics.py bi/ops_model.py bi/ops_pages.py bi/report.py bi/locale_fa.json bi/
COPY bi/insight_model.py bi/insight_pages.py bi/
COPY artifacts/insights/ artifacts/insights/
COPY tests/ops.py tests/
ENTRYPOINT ["python3","-B","tests/ops.py"]
