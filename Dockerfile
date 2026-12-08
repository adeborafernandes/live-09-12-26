# 1. Imagem base: um Linux mínimo que já vem com Python 3.12.
#    "slim" = sem compiladores e extras -> imagem bem menor.
FROM python:3.12-slim

# 2. Pasta de trabalho dentro do container.
WORKDIR /app

# 3. Primeiro SÓ o requirements.txt, e instala os pacotes.
#    Essa camada fica em cache: enquanto o requirements não mudar,
#    o docker build pula o pip install (o passo mais demorado).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Dados + script de treino, e treina. O modelo passa a morar dentro da imagem.
COPY data/ data/
COPY treinar.py .
RUN python treinar.py

# 5. Por último o código da API: é o que mais muda, então fica no fim.
COPY app.py .

# 6. Documenta a porta e define o comando que roda quando o container sobe.
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
