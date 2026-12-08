# 1. Imagem base: um Linux mínimo que já vem com Python 3.12.
#    "slim" = sem compiladores e extras -> imagem bem menor.
FROM python:3.12-slim

# 2. Pasta de trabalho dentro do container.
WORKDIR /app

# 3. Cria um usuário comum, sem poderes de administrador. Ele é usado no passo 7.
RUN useradd --create-home appuser

# 4. Primeiro SÓ o requirements.txt, e instala os pacotes.
#    Essa camada fica em cache: enquanto o requirements não mudar,
#    o docker build pula o pip install (o passo mais demorado).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Dados + script de treino, e treina. O modelo passa a morar dentro da imagem.
COPY data/ data/
COPY treinar.py .
RUN python treinar.py

# 6. Por último o código da API: é o que mais muda, então fica no fim.
#    Repare que cada COPY lista exatamente o que entra na imagem, nada além disso.
COPY app.py .

# 7. Daqui em diante, o container roda com o usuário comum. Sem isso, rodaria como root.
USER appuser

# 8. Documenta a porta e define o comando que roda quando o container sobe.
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
