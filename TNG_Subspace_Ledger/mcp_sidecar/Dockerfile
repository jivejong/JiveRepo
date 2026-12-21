# Built with context ./mcp_sidecar (keeps the root .dockerignore untouched).
FROM python:3.14-slim AS build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.14-slim
COPY --from=build /install /usr/local
COPY *.py /app/mcp_sidecar/
WORKDIR /app
ENV MCP_TRANSPORT=streamable-http
ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=8090
USER nobody
CMD ["python", "-m", "mcp_sidecar.server"]
