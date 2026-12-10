from io import BytesIO

import pytest
from fastapi import UploadFile

from app.config import settings
from app.services.storage_service import delete_file, get_file_path, save_file


def test_bloqueia_path_traversal(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "STORAGE_PATH", str(tmp_path))

    # O caminho tenta sair da pasta de armazenamento.
    with pytest.raises(ValueError):
        get_file_path("../../etc/passwd")


def test_save_e_delete_file(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "STORAGE_PATH", str(tmp_path))

    with BytesIO(b"oi") as arquivo:
        upload = UploadFile(file=arquivo, filename="a.txt")
        caminho_relativo, tamanho = save_file(owner_id=1, upload=upload)

    caminho = get_file_path(caminho_relativo)
    assert tamanho == 2
    assert caminho.read_bytes() == b"oi"

    delete_file(caminho_relativo)

    assert not caminho.exists()