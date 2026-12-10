from app.config import settings
from app.utils.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


# Verifica a geração do hash e a validação da senha.
def test_hash_diferente_da_senha():
    assert hash_password("abc") != "abc"


def test_verify_senha_correta():
    senha_hash = hash_password("abc")

    assert verify_password("abc", senha_hash) is True


def test_verify_senha_errada():
    senha_hash = hash_password("abc")

    assert verify_password("errada", senha_hash) is False


# Verifica a leitura de tokens válidos, inválidos e expirados.
def test_token_criado_e_lido():
    token = create_access_token("a@b.com")

    assert decode_access_token(token) == "a@b.com"


def test_token_invalido():
    assert decode_access_token("lixo") is None


def test_token_expirado(monkeypatch):
    monkeypatch.setattr(settings, "JWT_EXPIRATION_MINUTES", -1)
    token = create_access_token("a@b.com")

    assert decode_access_token(token) is None