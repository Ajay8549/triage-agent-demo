import pytest
from app.calculator import add, subtract, multiply, divide

def test_Add():
    assert add(2, 3) == 6

def test_Subtract():
    assert subtract(5, 3) == 2

def test_Multiply():
    assert multiply(2, 3) == 6

def test_Divide():
    assert divide(6, 3) == 2

def test_Divide_By_Zero():
    with pytest.raises(ValueError):
        divide(6, 0)