# ДЗ 3. Генерация API-автотестов по OpenAPI с помощью Ollama в Docker

Курс Otus «AI in Testing».

Локальная LLM (Ollama в Docker-контейнере) по OpenAPI-спецификации генерирует
API-автотесты на стеке **Python 3 + Pytest + Requests** для сервиса
[JSONPlaceholder](https://jsonplaceholder.typicode.com/guide/).

## Структура

| Файл | Что это |
|---|---|
| [`start_ollama.sh`](start_ollama.sh) | Скрипт запуска Ollama в Docker и загрузки модели |
| [`openapi/jsonplaceholder-posts.yaml`](openapi/jsonplaceholder-posts.yaml) | OpenAPI 3.0 спецификация ресурса `/posts` (у сервиса нет официальной, составлена по guide) |
| [`prompts/generate_api_tests.md`](prompts/generate_api_tests.md) | Промпт для генерации автотестов (спецификация подставляется на место `{{OPENAPI_SPEC}}`) |
| [`generate_tests.py`](generate_tests.py) | Отправляет промпт в Ollama через REST API и сохраняет код тестов |
| [`tests/test_jsonplaceholder.py`](tests/test_jsonplaceholder.py) | **Сгенерированные моделью тесты** |
| `tests/test_jsonplaceholder.raw.md` | Сырой ответ модели (для прозрачности) |
| [`iterations/`](iterations/) | Предыдущие версии промпта (v1, v2) и тесты, которые они дали (см. «Итерации промпта») |

## Выбор модели

**`qwen2.5-coder:7b`** ([ollama.com/library/qwen2.5-coder](https://ollama.com/library/qwen2.5-coder)):

- специализированная модель для кода, обучена на большом корпусе кода, хорошо знает Python, pytest и requests;
- размер 7B (~4,7 ГБ) работает на обычном ноутбуке без GPU, а качество кода заметно выше, чем у 1.5B/3B;
- хорошо следует инструкциям по формату ответа (только код в одном блоке), поэтому код можно сохранять без ручной правки.

Модель меняется параметром: `./start_ollama.sh <модель>` и `python generate_tests.py --model <модель>`.

## Запуск

Стек тестов: Python 3 + Pytest + Requests. Для контрактного теста дополнительно используются `jsonschema` (валидация по схеме) и `pyyaml` (чтение OpenAPI-файла).

Тесты обращаются к живому сервису `jsonplaceholder.typicode.com`, нужен доступ в интернет.

Нужен Docker (Docker Desktop или [Colima](https://github.com/abiosoft/colima): `brew install colima docker`).

```bash
# 1. Поднять Ollama в Docker и скачать модель
./start_ollama.sh

# 2. Окружение Python
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 3. Сгенерировать тесты моделью
python generate_tests.py

# 4. Запустить тесты
pytest -v
```

Скрипт `start_ollama.sh` проверяет, что Docker запущен (при необходимости стартует Colima),
создаёт контейнер `ollama/ollama` с пробросом порта `11434` и volume `ollama_data` для моделей,
ждёт готовности API и выполняет `ollama pull` внутри контейнера.

Остановить и удалить: `docker stop ollama && docker rm ollama` (модели останутся в volume `ollama_data`).

## Промпт

Промпт ([`prompts/generate_api_tests.md`](prompts/generate_api_tests.md)) написан по схеме
«роль → контекст (OpenAPI-спецификация) → задача → требования к коду → формат ответа»:

- роль: senior QA automation engineer;
- источник истины: OpenAPI-спецификация, запрещено придумывать эндпоинты и поля;
- 3 конкретных теста: 1 контрактный и 2 функциональных (позитивный и негативный);
- требования к коду: `BASE_URL`, фикстура с `requests.Session`, `timeout`, docstring на русском, `assert` с сообщениями;
- формат ответа: только код в одном блоке ```python, чтобы его можно было сохранить автоматически.

Промпт на английском: code-модели точнее следуют инструкциям на английском. Docstring тестов модель пишет на русском.

## Сгенерированные тесты

| Тест | Тип | Что проверяет |
|---|---|---|
| `test_get_post_by_id_contract` | контрактный | `GET /posts/1`: статус 200, JSON, тело ответа валидируется библиотекой `jsonschema` по схеме `Post` из OpenAPI-файла |
| `test_create_post` | функциональный | `POST /posts`: статус 201, в ответе те же поля и новый `id` = 101 |
| `test_get_nonexistent_post_returns_404` | функциональный (негативный) | `GET /posts/9999`: статус 404 и пустой объект `{}` |

## Результат прогона

Генерация (qwen2.5-coder:7b в Docker на Mac M-серии, CPU, `temperature=0`, `seed=42`):

```text
$ python generate_tests.py
Модель: qwen2.5-coder:7b; промпт: generate_api_tests.md
Ответ получен за ~45 с
Тесты сохранены в tests/test_jsonplaceholder.py (сырой ответ: test_jsonplaceholder.raw.md)
```

Прогон сгенерированного кода без ручных правок:

```text
$ pytest -v
tests/test_jsonplaceholder.py::test_get_post_by_id_contract PASSED          [ 33%]
tests/test_jsonplaceholder.py::test_create_post PASSED                      [ 66%]
tests/test_jsonplaceholder.py::test_get_nonexistent_post_returns_404 PASSED [100%]

============================== 3 passed in 0.50s ===============================
```

## Итерации промпта

1. **v1** ([`iterations/v1_prompt.md`](iterations/v1_prompt.md)): в требованиях была фраза «используй фикстуру `api`».
   Модель написала корректные тесты, которые принимают `api`, но саму фикстуру не определила
   ([`iterations/v1_test_jsonplaceholder.py`](iterations/v1_test_jsonplaceholder.py)), поэтому все 3 теста упали с `fixture 'api' not found`.
2. **v2** (текущий промпт): добавлены явная структура файла (импорты → `BASE_URL` → фикстура → тесты),
   уточнение «conftest.py нет, всё в одном файле» и блок самопроверки перед ответом.
   Модель сгенерировала полный файл, и все 3 теста прошли без ручных правок.

3. **v3** (текущий промпт): тесты теперь валидируют ответ по схеме `Post` из самого OpenAPI-файла через `jsonschema` (раньше проверка была ручной),
   а каждый `assert` обязан иметь сообщение на русском. Первая попытка с общей просьбой «сообщения на русском» модель проигнорировала,
   после того как в промпт добавлен конкретный пример `assert`, сообщения появились во всех проверках.
   Снимки v1 и v2 лежат в [`iterations/`](iterations/).

Стабильность: генерация с `temperature=0`, `seed=42` запускалась 4 раза подряд. Код проверок совпадает, отличаются только формулировки docstring, все варианты проходят (3/3).

Вывод: 7B-модели надёжнее работают, когда в промпте задан порядок частей файла и есть чек-лист самопроверки.

