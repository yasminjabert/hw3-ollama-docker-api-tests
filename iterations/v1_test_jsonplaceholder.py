import pytest
import requests
from requests.exceptions import Timeout

BASE_URL = "https://jsonplaceholder.typicode.com"

def test_get_post_by_id_contract(api):
    """Проверка получения поста по ID (контрактный тест)"""
    response = api.get(f"{BASE_URL}/posts/1", timeout=10)
    assert response.status_code == 200, "Статус-код должен быть 200"
    assert "application/json" in response.headers["Content-Type"], "Content-Type должен быть application/json"
    post = response.json()
    assert set(post.keys()) == {"userId", "id", "title", "body"}, "Ключи в ответе должны быть {userId, id, title, body}"
    assert isinstance(post["userId"], int), "userId должен быть int"
    assert isinstance(post["id"], int), "id должен быть int"
    assert isinstance(post["title"], str) and post["title"], "title должен быть непустой str"
    assert isinstance(post["body"], str) and post["body"], "body должен быть непустой str"
    assert post["id"] == 1, "id должен быть равен 1"

def test_create_post(api):
    """Создание поста (функциональный тест)"""
    payload = {"title": "foo", "body": "bar", "userId": 1}
    response = api.post(f"{BASE_URL}/posts", json=payload, timeout=10)
    assert response.status_code == 201, "Статус-код должен быть 201"
    created_post = response.json()
    assert created_post["title"] == payload["title"], "title в ответе должен совпадать с отправленным"
    assert created_post["body"] == payload["body"], "body в ответе должен совпадать с отправленным"
    assert created_post["userId"] == payload["userId"], "userId в ответе должен совпадать с отправленным"
    assert isinstance(created_post["id"], int) and created_post["id"] == 101, "id в ответе должен быть int и равен 101"

def test_get_nonexistent_post_returns_404(api):
    """Получение несуществующего поста (функциональный, отрицательный тест)"""
    response = api.get(f"{BASE_URL}/posts/9999", timeout=10)
    assert response.status_code == 404, "Статус-код должен быть 404"
    assert response.json() == {}, "Тело ответа должно быть пустым JSON-объектом"
