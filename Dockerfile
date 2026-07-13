# 本番リリース用の設計図: この1枚でどのサーバでも同じ環境が再現できる
FROM python:3.12-slim

# Claude Code(Agent SDKの土台)を導入
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && curl -fsSL https://claude.ai/install.sh | bash

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python ingest.py          # 起動前に索引を焼き込む

EXPOSE 8000
# ワーカー2つで起動(本番は同時アクセスに備えて複数)
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
