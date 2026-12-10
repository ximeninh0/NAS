# imagem base do python 3.11 slim pra nao ficar pesada demais
FROM python:3.11-slim

# pasta onde o codigo vai ficar dentro do container
WORKDIR /app

# copia primeiro so o requirements pra aproveitar o cache do docker quando o codigo mudar
COPY requirements.txt .

# instala as dependencias sem guardar cache do pip pra economizar espaco
RUN pip install --no-cache-dir -r requirements.txt

# agora sim copia o codigo da api pro container
COPY app ./app

# porta que o fastapi vai escutar
EXPOSE 8000

# sobe o servidor uvicorn ouvindo em todas as interfaces na porta 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
