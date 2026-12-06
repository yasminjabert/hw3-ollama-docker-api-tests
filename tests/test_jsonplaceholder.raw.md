```python
from pathlib import Path
import pytest
import requests
import yaml
import jsonschema

BASE_URL = "https://jsonplaceholder.typicode.com"
SPEC_PATH = Path(__file__).resolve().parent.parent / "openapi" / "jsonplaceholder-posts.yaml"

@pytest.fixture(scope="module")
def api():
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json; charset=UTF-8"})
    yield session
    session.close()

@pytest.fixture(scope="module")
def openapi_spec():
    with open(SPEC_PATH, "r") as f:
        spec = yaml.safe_load(f)
    return spec

def test_get_post_by_id_contract(api, openapi_spec):
    """Проверка статуса 200 и корректности Content-Type для GET /posts/1"""
    response = api.get(f"{BASE_URL}/posts/1", timeout=10)
    assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"
    assert "application/json" in response.headers["Content-Type"], "Content-Type не содержит application/json"
    post_schema = openapi_spec["components"]["schemas"]["Post"]
    jsonschema.validate(response.json(), post_schema)
    assert response.json()["id"] == 1, "ID поста не равен 1"

def test_create_post(api):
    """Проверка создания поста с корректными данными"""
    payload = {"title": "foo", "body": "bar", "userId": 1}
    response = api.post(f"{BASE_URL}/posts", json=payload, timeout=10)
    assert response.status_code == 201, f"Ожидался статус 201, получен {response.status_code}"
    assert response.json()["title"] == payload["title"], "Название поста не совпадает"
    assert response.json()["body"] == payload["body"], "Тело поста не совпадает"
    assert response.json()["userId"] == payload["userId"], "ID пользователя не совпадает"
    assert isinstance(response.json()["id"], int), "ID не является целым числом"
    assert response.json()["id"] == 101, "ID не равно 101"

def test_get_nonexistent_post_returns_404(api):
    """Проверка возврата 404 при запросе несуществующего поста"""
    response = api.get(f"{BASE_URL}/posts/9999", timeout=10)
    assert response.status_code == 404, f"Ожидался статус 404, получен {response.status_code}"
    assert response.json() == {}, "Тело ответа не является пустым JSON объектом"
```