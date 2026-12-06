import pytest
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"

@pytest.fixture(scope="module")
def api():
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json; charset=UTF-8"})
    yield session
    session.close()

def test_get_post_by_id_contract(api):
    """Проверяет, что GET /posts/1 возвращает статус 200, правильный Content-Type и корректный JSON"""
    response = api.get(f"{BASE_URL}/posts/1", timeout=10)
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"
    assert "application/json" in response.headers["Content-Type"], "Content-Type is not application/json"
    post = response.json()
    assert set(post.keys()) == {"userId", "id", "title", "body"}, "Incorrect keys in response"
    assert isinstance(post["userId"], int), "userId is not an integer"
    assert isinstance(post["id"], int), "id is not an integer"
    assert isinstance(post["title"], str) and post["title"], "title is not a non-empty string"
    assert isinstance(post["body"], str) and post["body"], "body is not a non-empty string"
    assert post["id"] == 1, "id is not equal to 1"

def test_create_post(api):
    """Проверяет, что POST /posts с корректным JSON возвращает статус 201 и правильный ответ"""
    payload = {"title": "foo", "body": "bar", "userId": 1}
    response = api.post(f"{BASE_URL}/posts", json=payload, timeout=10)
    assert response.status_code == 201, f"Expected status code 201, got {response.status_code}"
    created_post = response.json()
    assert created_post["title"] == payload["title"], "Title does not match"
    assert created_post["body"] == payload["body"], "Body does not match"
    assert created_post["userId"] == payload["userId"], "UserId does not match"
    assert isinstance(created_post["id"], int), "id is not an integer"
    assert created_post["id"] == 101, "id is not equal to 101"

def test_get_nonexistent_post_returns_404(api):
    """Проверяет, что GET /posts/9999 возвращает статус 404 и пустой JSON"""
    response = api.get(f"{BASE_URL}/posts/9999", timeout=10)
    assert response.status_code == 404, f"Expected status code 404, got {response.status_code}"
    assert response.json() == {}, "Response body is not an empty JSON object"
