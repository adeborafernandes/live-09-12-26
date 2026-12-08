# Live 09/12 — Gerenciamento de pacotes com Docker 🐳

Projeto do hands on da live de **09/12/2026 (19h30)**: uma API que prevê **churn** de clientes de telecom, empacotada num container Docker.

O foco não é o modelo. É **como os pacotes Python entram na imagem** e por que isso decide se o seu modelo roda (ou não) na máquina de outra pessoa.

> Na live, o hands on é demonstrado ao vivo: você assiste e pergunta pelo chat. Este repositório é para **refazer depois**, com calma, junto com a gravação.

```
.
├── data/telco-churn.csv   # dataset (7.043 clientes)
├── treinar.py             # treina e salva model/modelo.joblib (roda dentro do docker build)
├── app.py                 # API FastAPI: /health, /predict, /docs
├── requirements.txt       # os 5 pacotes que EU peço, com versão fixa
├── requirements.lock      # os 21 que de fato são instalados (Parte C)
├── Dockerfile             # a receita boa
├── Dockerfile.ingenuo     # a receita ruim, só para comparar
└── .dockerignore          # o ".gitignore" do docker build
```

---

## Para refazer depois: preparando o ambiente (10 a 15 min)

1. Instale o **Docker Desktop**: https://www.docker.com/products/docker-desktop/
   - **Windows:** o instalador pede o **WSL2**; aceite e reinicie se ele pedir.
   - **Mac:** escolha a versão certa do chip (Apple Silicon ou Intel).
2. Abra o Docker Desktop e espere aparecer **Engine running** (canto inferior esquerdo).
3. No terminal (**PowerShell** no Windows, **Terminal** no Mac), rode:
   ```bash
   docker run hello-world
   docker pull python:3.12-slim
   ```
   O primeiro tem que imprimir `Hello from Docker!`. O segundo já deixa a imagem base baixada.
4. Baixe este projeto, de um destes jeitos:
   - **Com Git:** `git clone https://github.com/adeborafernandes/live-09-12-26.git`
   - **Sem Git:** botão verde **Code → Download ZIP** aqui em cima, e descompacte (a pasta vai se chamar `live-09-12-26-main`).

Não conseguiu instalar (notebook da empresa, sem permissão de administrador)? Leve a dúvida para o grupo de estudos.

---

## Hands on

Todos os comandos rodam **dentro da pasta do projeto**, com o **Docker Desktop aberto ao lado**. São os mesmos no Windows e no Mac.

```bash
cd live-09-12-26        # ou live-09-12-26-main, se baixou o ZIP
```

### Parte A — Primeiros containers

Primeiro, veja o que já existe na sua máquina:
```bash
docker images     # imagens
docker ps -a      # containers
```
Se é a sua primeira vez com Docker, as duas listas vêm vazias, só com o cabeçalho. No Desktop, as abas **Images** e **Containers** também estão vazias. Deixe o Desktop aberto ao lado e veja as imagens aparecerem a cada passo.

```bash
docker run hello-world                          # baixa a imagem e cria um container
docker images                                   # agora aparece: hello-world
```

**Por dentro da imagem base do projeto.** O próximo comando abre um container da `python:3.12-slim`, a mesma imagem que o nosso `Dockerfile` usa na primeira linha (`FROM python:3.12-slim`). A ideia é ver o que vem nela antes de adicionarmos qualquer coisa. Ele **não instala Python** na sua máquina: o Python está dentro da imagem, e o `--rm` apaga o container quando você sai.

```bash
docker run -it --rm python:3.12-slim python
```
`-it` = interativo · `--rm` = apaga o container ao sair · `python` no fim = o comando que roda dentro do container.

Dentro do Python:
```python
import sys; sys.version   # 3.12: a versão da imagem, não a da sua máquina
import pandas             # erro! a imagem base só tem o Python, nenhum pacote
exit()
```
O que isso mostra:
- A imagem é um ambiente pronto: o Python é sempre o 3.12, seja qual for o da sua máquina.
- A imagem base não traz pacotes. Os pacotes somos nós que decidimos, no `Dockerfile`.
- Ela fica baixada e é reaproveitada no `docker build` da Parte B.
```bash
docker images                 # agora são duas: hello-world e python:3.12-slim
docker ps -a                  # todos os containers, inclusive os parados
docker container prune -f     # apaga os parados
```
👀 **No Desktop:** aba **Images** (as imagens baixadas) e aba **Containers**.

### Parte B — Empacotar a API de churn

1. Leia o `Dockerfile`: cada bloco tem um comentário explicando o que faz e **por que está naquela ordem**.
2. Construa a imagem:
   ```bash
   docker build -t churn-api:1.0 .
   ```
   No meio da saída aparece `AUC no teste: 0.833`: o modelo foi treinado **dentro** do build.
   ```bash
   docker images
   ```
   A sua imagem, `churn-api` com a tag `1.0`, aparece ao lado das da Parte A. 👀 No Desktop, aba **Images**. O build não baixou o `python:3.12-slim` de novo: reaproveitou o que já estava na máquina.
3. Suba o container:
   ```bash
   docker run -d -p 8000:8000 --name churn churn-api:1.0
   ```
   `-d` = em segundo plano · `-p 8000:8000` = porta da minha máquina : porta do container · `--name` = nome do container.
4. Abra no navegador: **http://localhost:8000/docs**
   - `GET /health` → **Try it out** → **Execute**. Mostra a versão do scikit-learn **de dentro do container**.
   - `POST /predict` → **Try it out**, teste estes dois clientes:
     ```json
     {"tenure": 2, "MonthlyCharges": 85.5, "Contract": "Month-to-month", "InternetService": "Fiber optic"}
     ```
     ```json
     {"tenure": 60, "MonthlyCharges": 40, "Contract": "Two year", "InternetService": "DSL"}
     ```
5. 👀 **No Desktop:** aba **Containers** → `churn` → **Logs** (cada chamada aparece aqui), **Exec** (terminal dentro do container: rode `ls model`) e **Files**.

### Parte C — Os pacotes dentro da imagem

1. Pedi 5 pacotes. Quantos foram instalados?
   ```bash
   docker exec churn pip freeze
   ```
   Os que você não pediu são **dependências transitivas** (as dependências das dependências). Elas **não** estão com versão travada.
2. Troque para o **lock** (todos os pacotes com versão exata). No `Dockerfile`, troque `requirements.txt` por `requirements.lock` nas duas linhas:
   ```dockerfile
   COPY requirements.lock .
   RUN pip install --no-cache-dir -r requirements.lock
   ```
   ```bash
   docker build -t churn-api:1.1 .
   ```
   Repare: o `pip install` e tudo que vem depois são refeitos.
3. Agora mude **só o código**: no `app.py`, troque `VERSAO_API = "1.0"` por `VERSAO_API = "1.1"` e construa de novo:
   ```bash
   docker build -t churn-api:1.1 .
   ```
   Quase tudo aparece como `CACHED` e o build leva menos de 1 segundo. **A ordem das camadas importa.**
4. Troque o container pela versão nova e confira o `/health` no `/docs`:
   ```bash
   docker rm -f churn
   docker run -d -p 8000:8000 --name churn churn-api:1.1
   ```

### Parte D — Tamanho, camadas e segurança

```bash
docker images churn-api
```
👀 **No Desktop:** aba **Images** → `churn-api:1.1` → camadas (cada linha do Dockerfile) e vulnerabilidades (Docker Scout).

> Quer comparar com a receita ruim? `docker build -f Dockerfile.ingenuo -t churn-api:ingenuo .` (fica com ~2,3 GB e demora alguns minutos na primeira vez).

---

## Deu problema?

| Sintoma | O que fazer |
|---|---|
| `Cannot connect to the Docker daemon` / `failed to connect to the docker API` | O Docker Desktop não está aberto ou ainda está iniciando. Espere o **Engine running**. |
| `port is already allocated` | A porta 8000 está em uso. Use `-p 8001:8000` e abra `localhost:8001/docs`. |
| `Conflict. The container name "/churn" is already in use` | Já existe um container com esse nome: `docker rm -f churn` e rode de novo. |
| Windows: Docker Desktop não sobe | Virtualização desligada na BIOS ou WSL2 faltando. Siga https://docs.docker.com/desktop/setup/install/windows-install/ |

## Limpeza (quando terminar)

```bash
docker rm -f churn
docker rmi churn-api:1.0 churn-api:1.1
docker system df
```

---

**Dataset:** [Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) (amostra pública da IBM), cópia local para o build não depender de download.
