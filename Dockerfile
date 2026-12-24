FROM python:3.12-slim

LABEL io.modelcontextprotocol.server.name="io.github.taibaosen/editorial-doc-mcp"
LABEL org.opencontainers.image.source="https://github.com/taibaosen/editorial-doc-mcp"
LABEL org.opencontainers.image.description="Publication-grade Chinese/English 300 DPI charts, 16:9 PPTX, executive DOCX, and formula XLSX via MCP"
LABEL org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg

RUN apt-get update && apt-get install -y --no-install-recommends \
      fonts-wqy-zenhei \
      fontconfig \
    && fc-cache -fv \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src

RUN pip install --no-cache-dir .

ENTRYPOINT ["editorial-doc-mcp"]
