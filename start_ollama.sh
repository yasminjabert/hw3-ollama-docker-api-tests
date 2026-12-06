#!/usr/bin/env bash
# Запуск Ollama в Docker и загрузка модели для генерации кода.
# Использование: ./start_ollama.sh [модель]
# По умолчанию модель: qwen2.5-coder:7b
set -euo pipefail

MODEL="${1:-qwen2.5-coder:7b}"
CONTAINER="ollama"
PORT=11434
VOLUME="ollama_data"

# 1. Docker должен быть доступен (Docker Desktop или Colima)
if ! docker info >/dev/null 2>&1; then
  if command -v colima >/dev/null 2>&1; then
    echo ">> Docker не запущен, стартую Colima..."
    colima start --cpu 4 --memory 8 --disk 30
  else
    echo "!! Docker не найден. Установите Docker Desktop или: brew install colima docker" >&2
    exit 1
  fi
fi

# 2. Запуск контейнера (или переиспользование существующего)
if docker ps -a --format '{{.Names}}' | grep -qx "$CONTAINER"; then
  echo ">> Контейнер $CONTAINER уже существует, запускаю..."
  docker start "$CONTAINER" >/dev/null
else
  echo ">> Создаю контейнер $CONTAINER из образа ollama/ollama..."
  docker run -d --name "$CONTAINER" \
    -p "${PORT}:11434" \
    -v "${VOLUME}:/root/.ollama" \
    --restart unless-stopped \
    ollama/ollama:latest >/dev/null
fi

# 3. Ожидание готовности API
echo -n ">> Жду, пока API Ollama ответит"
for _ in $(seq 1 60); do
  if curl -sf "http://localhost:${PORT}/api/tags" >/dev/null; then
    echo " — готово"
    break
  fi
  echo -n "."
  sleep 1
done
curl -sf "http://localhost:${PORT}/api/tags" >/dev/null || { echo; echo "!! API не поднялся" >&2; exit 1; }

# 4. Загрузка модели внутри контейнера
echo ">> Загружаю модель $MODEL (первый раз может занять несколько минут)..."
docker exec "$CONTAINER" ollama pull "$MODEL"

echo ">> Установленные модели:"
docker exec "$CONTAINER" ollama list
echo ">> Ollama доступна на http://localhost:${PORT}"
