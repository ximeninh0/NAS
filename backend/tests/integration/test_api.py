def test_register_e_login(client, usuario):
    cadastro = client.post("/auth/register", json=usuario)
    assert cadastro.status_code == 201, cadastro.text

    login = client.post(
        "/auth/login",
        json={"email": usuario["email"], "password": usuario["password"]},
    )
    assert login.status_code == 200, login.text
    assert login.json()["access_token"]


def test_email_duplicado(client, usuario):
    primeiro = client.post("/auth/register", json=usuario)
    assert primeiro.status_code == 201, primeiro.text

    segundo = client.post("/auth/register", json=usuario)
    assert segundo.status_code == 400, segundo.text


def test_listar_sem_token(client):
    resposta = client.get("/files/")

    assert resposta.status_code == 401, resposta.text


def test_upload_e_listagem(client, token):
    headers = {"Authorization": f"Bearer {token}"}

    # O campo multipart se chama "upload", como na rota do backend.
    upload = client.post(
        "/files/upload",
        headers=headers,
        files={"upload": ("teste.txt", b"oi", "text/plain")},
    )
    assert upload.status_code == 201, upload.text
    arquivo_enviado = upload.json()

    listagem = client.get("/files/", headers=headers)
    assert listagem.status_code == 200, listagem.text
    assert any(
        arquivo["id"] == arquivo_enviado["id"]
        and arquivo["filename"] == "teste.txt"
        and arquivo["size_bytes"] == 2
        for arquivo in listagem.json()
    )