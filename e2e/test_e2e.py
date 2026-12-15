"""
Testes E2E (ponta a ponta) do NAS.

Testam o sistema inteiro ja implantado no Minikube, passando pelo Ingress,
do mesmo jeito que um usuario usaria pelo navegador:
    Ingress -> 3 pods do frontend (nginx) -> backend (FastAPI) -> MySQL + volume

URL base: variavel de ambiente BASE_URL
    - no CI:      http://<minikube ip>
    - no Windows: http://127.0.0.1 (com "minikube tunnel" rodando)

Para rodar: pip install pytest requests && python -m pytest e2e -v
"""

import os
import time
import uuid

import pytest
import requests

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1").rstrip("/")
API = f"{BASE_URL}/api"  # o nginx do frontend repassa /api/ para o backend
TIMEOUT = 10  # segundos por requisicao


@pytest.fixture(scope="session", autouse=True)
def esperar_sistema_no_ar():
    """O Ingress demora um pouco para responder depois do deploy.
    Tenta o /api/health ate 30 vezes (5s de intervalo) antes dos testes."""
    for _ in range(30):
        try:
            r = requests.get(f"{API}/health", timeout=TIMEOUT)
            if r.status_code == 200:
                return
        except requests.RequestException:
            pass
        time.sleep(5)
    pytest.fail(f"Sistema nao respondeu em {API}/health")


def test_site_carrega_pelo_ingress():
    """O frontend (React servido pelo nginx) abre pelo Ingress."""
    r = requests.get(f"{BASE_URL}/", timeout=TIMEOUT)

    assert r.status_code == 200
    assert '<div id="root">' in r.text


def test_fluxo_completo_usuario():
    """Cadastro -> login -> upload -> listagem -> download, tudo pelo Ingress."""
    email = f"{uuid.uuid4().hex}@teste.com"
    senha = "senha-e2e"
    conteudo = b"arquivo de teste E2E"

    # cadastro
    r = requests.post(
        f"{API}/auth/register",
        json={"name": "Usuario E2E", "email": email, "password": senha},
        timeout=TIMEOUT,
    )
    assert r.status_code == 201

    # login
    r = requests.post(
        f"{API}/auth/login",
        json={"email": email, "password": senha},
        timeout=TIMEOUT,
    )
    assert r.status_code == 200
    headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

    # upload (campo multipart "upload", igual ao frontend)
    r = requests.post(
        f"{API}/files/upload",
        files={"upload": ("teste.txt", conteudo, "text/plain")},
        headers=headers,
        timeout=TIMEOUT,
    )
    assert r.status_code == 201
    file_id = r.json()["id"]

    # listagem (com a barra no final)
    r = requests.get(f"{API}/files/", headers=headers, timeout=TIMEOUT)
    assert r.status_code == 200
    assert any(f["id"] == file_id and f["filename"] == "teste.txt" for f in r.json())

    # download: o conteudo tem que ser o mesmo que foi enviado
    r = requests.get(f"{API}/files/{file_id}/download", headers=headers, timeout=TIMEOUT)
    assert r.status_code == 200
    assert r.content == conteudo
    print("quero ferias")


def test_ingress_balanceia_entre_pods():
    """O Ingress distribui as requisicoes entre os 3 pods do frontend.
    Cada pod responde com o header X-Served-By = nome do pod."""
    pods = set()
    for _ in range(30):
        r = requests.get(f"{BASE_URL}/", timeout=TIMEOUT)
        assert r.status_code == 200
        pods.add(r.headers.get("X-Served-By"))

    pods.discard(None)
    print(f"Pods que responderam: {pods}")
    assert len(pods) >= 2, f"Esperava pelo menos 2 pods diferentes, vieram: {pods}"
