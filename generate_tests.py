"""Генерация API-тестов через локальную Ollama (в Docker).

Читает промпт из prompts/generate_api_tests.md, подставляет в него
OpenAPI-спецификацию из openapi/jsonplaceholder-posts.yaml, отправляет в Ollama
(/api/generate), вырезает код из ответа и сохраняет в tests/.

Пример:
    python generate_tests.py
    python generate_tests.py --model qwen2.5-coder:7b --out tests/test_jsonplaceholder.py
"""

import argparse
import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
DEFAULT_PROMPT = ROOT / "prompts" / "generate_api_tests.md"
DEFAULT_OUT = ROOT / "tests" / "test_jsonplaceholder.py"
DEFAULT_SPEC = ROOT / "openapi" / "jsonplaceholder-posts.yaml"


def extract_code(text: str) -> str:
    """Достаёт содержимое первого блока ```python ... ``` (или весь текст)."""
    match = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.DOTALL)
    return (match.group(1) if match else text).strip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="http://localhost:11434")
    parser.add_argument("--model", default="qwen2.5-coder:7b")
    parser.add_argument("--prompt", type=Path, default=DEFAULT_PROMPT)
    parser.add_argument("--spec", type=Path, default=DEFAULT_SPEC)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--temperature", type=float, default=0.0)
    args = parser.parse_args()

    spec = args.spec.read_text(encoding="utf-8").strip()
    prompt = args.prompt.read_text(encoding="utf-8").replace("{{OPENAPI_SPEC}}", spec)
    print(f"Модель: {args.model}; промпт: {args.prompt.name}")

    started = time.time()
    resp = requests.post(
        f"{args.host}/api/generate",
        json={
            "model": args.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": args.temperature, "seed": 42},
        },
        timeout=900,
    )
    resp.raise_for_status()
    answer = resp.json()["response"]
    print(f"Ответ получен за {time.time() - started:.1f} с")

    code = extract_code(answer)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(code, encoding="utf-8")
    raw = args.out.with_suffix(".raw.md")
    raw.write_text(answer, encoding="utf-8")
    print(f"Тесты сохранены в {args.out} (сырой ответ: {raw.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
