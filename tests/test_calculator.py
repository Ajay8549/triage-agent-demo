import pytest
from app.calculator import add, subtract, multiply, divide
from app import app

def test_Add():
    assert add(2, 3) == 5

def test_Subtract():
    assert subtract(5, 3) == 2

def test_Multiply():
    assert multiply(2, 3) == 6

def test_Divide():
    assert divide(6, 3) == 2

def test_Divide_By_Zero():
    with pytest.raises(ValueError):
        divide(6, 0)

def test_health():
    r = app.test_client().get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}

def test_status():
    r = app.test_client().get("/status")
    assert r.status_code == 200
    assert r.get_json() == {"status": "active"}

def test_version():
    r = app.test_client().get("/version")
    assert r.status_code == 200
    assert "commit" in r.get_json()
    