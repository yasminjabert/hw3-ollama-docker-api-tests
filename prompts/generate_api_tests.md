You are a senior QA automation engineer. Generate automated API tests in Python 3 using pytest and requests, strictly based on the OpenAPI specification below.

## OpenAPI specification (source of truth)

```yaml
{{OPENAPI_SPEC}}
```

Use ONLY the endpoints, fields, status codes and facts described in this specification. Do not invent other endpoints or fields.

## Tests to write

Write exactly 3 tests, two functional tests and one contract test:

1. `test_get_post_by_id_contract` (contract test): GET /posts/1. Check status 200 and that the Content-Type header contains "application/json". Validate the response body against the `Post` schema taken from the OpenAPI file (`components.schemas.Post`) using `jsonschema.validate`; additionally check that id == 1.
2. `test_create_post` (functional test): POST /posts with the JSON payload {"title": "foo", "body": "bar", "userId": 1}. Check status 201, that the response echoes title, body and userId exactly as sent, and that `id` is an int equal to 101.
3. `test_get_nonexistent_post_returns_404` (functional, negative test): GET /posts/9999. Check status 404 and that the body is an empty JSON object {}.

## Code requirements

- Use a module-level constant `BASE_URL = "https://jsonplaceholder.typicode.com"`.
- Use a pytest fixture `api` (scope="module") that yields a `requests.Session` with the header `Content-Type: application/json; charset=UTF-8` and closes it afterwards.
- Pass `timeout=10` to every request.
- Each test has a one-line docstring in Russian that says what it checks.
- Use plain `assert` statements. EVERY assert MUST have a message in Russian after a comma, for example: `assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"`.
- The OpenAPI file is located at `Path(__file__).resolve().parent.parent / "openapi" / "jsonplaceholder-posts.yaml"`. Load it with `yaml.safe_load` in a module-scoped pytest fixture `openapi_spec`, and take the `Post` schema from `openapi_spec["components"]["schemas"]["Post"]`.
- Use only the `pytest`, `requests`, `jsonschema` and `pyyaml` (`import yaml`) libraries plus the Python standard library.
- The file must run as is with `pytest -v`: it is the only test file, there is NO conftest.py, so every fixture must be defined in this same file.

## File structure (follow this order)

1. Imports (`pathlib.Path`, `pytest`, `requests`, `yaml`, `jsonschema`).
2. `BASE_URL` and `SPEC_PATH` constants.
3. The fixtures `api` and `openapi_spec`, each decorated with `@pytest.fixture(scope="module")`, defined BEFORE the tests.
4. The three test functions; the contract test takes `api` and `openapi_spec`, the other two take `api`.

## Self-check before answering

- Are the `api` and `openapi_spec` fixtures defined in the file with `@pytest.fixture`? If not, add them.
- Are there no unused imports?
- Does every request pass `timeout=10`?
- Does every `assert` have a Russian message?

## Output format

Output ONLY the full content of the file `test_jsonplaceholder.py` inside a single ```python code block, with no explanations before or after it.
