from uuid import uuid4

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    # A aplicação se conecta ao MySQL quando é importada.
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def usuario():
    return {
        "name": "Usuário de teste",
        "email": f"{uuid4().hex}@teste.com",
        "password": "senha-teste",
    }


@pytest.fixture
def token(client, usuario):
    cadastro = client.post("/auth/register", json=usuario)
    assert cadastro.status_code == 201, cadastro.text

    login = client.post(
        "/auth/login",
        json={"email": usuario["email"], "password": usuario["password"]},
    )
    assert login.status_code == 200, login.text

    return login.json()["access_token"]