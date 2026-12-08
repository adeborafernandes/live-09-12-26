# Live 09/12: Gerenciamento de pacotes com Docker 🐳

Projeto do hands on da live de **09/12/2026 (19h30)**: uma API que prevê **churn** (cancelamento) de clientes de telecom, empacotada num container Docker.

O foco não é o modelo. É **como empacotar uma aplicação de ML numa imagem Docker**, do jeito certo: pequena, segura e rápida de reconstruir. No fim, comparamos com uma receita insegura, que também funciona, para ver o que ela tem de errado.

> Na live, o hands on é demonstrado ao vivo: você assiste e pergunta pelo chat. Este repositório é para **refazer depois**, com calma, junto com a gravação. Não é preciso ler os arquivos antes: cada um é explicado no passo em que aparece.

---

## Antes de começar: de onde vem cada coisa

Neste hands on, usamos coisas que vêm de **dois lugares diferentes**:

| O quê | De onde vem | Como chega na sua máquina |
|---|---|---|
| **O projeto**: código, dados, `Dockerfile` (esta pasta) | **GitHub**, este repositório | `git clone` ou **Download ZIP** |
| **As imagens prontas**: `hello-world`, `python:3.12-slim` | **Docker Hub**, o repositório público de imagens | O próprio Docker baixa, na primeira vez que precisa |

O `Dockerfile` é o que liga as duas coisas. Ele diz: *parta da imagem `python:3.12-slim`, que vem do Docker Hub, e coloque em cima dela os pacotes e os arquivos deste projeto*. O resultado é uma **imagem nova, nossa**: a `churn-api`.

### O que tem na pasta

| Arquivo | O que é | Quando usamos |
|---|---|---|
| `Dockerfile` | A receita da nossa imagem: de qual imagem partir, o que instalar, o que copiar | Parte B |
| `requirements.txt` | A lista dos 5 pacotes que o projeto pede, cada um com versão fixa (`==`) | Parte B |
| `data/telco-churn.csv` | O dataset: 7.043 clientes | Parte B (dentro do build) |
| `treinar.py` | Treina o modelo e salva em `model/modelo.joblib` | Parte B (dentro do build) |
| `app.py` | A API: recebe um cliente e devolve a probabilidade de cancelar | Parte B |
| `.dockerignore` | O que **não** vai para dentro da imagem | Parte B |
| `.gitignore` | O que **não** vai para o GitHub (inclusive o `.env`) | Parte C |
| `Dockerfile.inseguro` | Uma receita insegura, só para comparar | Parte C |

---

## Preparando o ambiente (10 a 15 min)

1. Instale o **Docker Desktop**: https://www.docker.com/products/docker-desktop/
   - **Windows:** o instalador pede o **WSL2**; aceite e reinicie se ele pedir.
   - **Mac:** escolha a versão certa do chip (Apple Silicon ou Intel).
2. Abra o Docker Desktop e espere aparecer **Engine running** (canto inferior esquerdo).
3. No terminal (**PowerShell** no Windows, **Terminal** no Mac), confira se o Docker responde:
   ```bash
   docker version
   ```
   Tem que aparecer uma seção **Client** e outra **Server**. Se só aparecer a Client, o Docker Desktop ainda está iniciando.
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

### Parte A: primeiros containers

Antes de usar o projeto, vamos entender o básico: o que é uma imagem, o que é um container, e o que vem na imagem de onde o projeto parte.

#### A0. O que já existe na sua máquina

```bash
docker images     # lista as imagens
docker ps -a      # lista os containers, inclusive os parados
```
Se é a sua primeira vez com Docker, as duas listas vêm vazias, só com o cabeçalho. No Desktop, as abas **Images** e **Containers** também estão vazias. Deixe o Desktop aberto ao lado: a cada passo, uma imagem nova vai aparecer.

#### A1. O primeiro container

**O que estamos fazendo:** rodando a imagem mais simples que existe, a `hello-world`, para ver o ciclo completo do Docker.

```bash
docker run hello-world
docker images
```
**O que acontece:** o Docker procura a imagem `hello-world` na sua máquina e não acha. Então **baixa do Docker Hub**, cria um container a partir dela, o container imprime a mensagem `Hello from Docker!` e **termina**. Agora o `docker images` lista **uma** imagem.

👀 **No Desktop:** aba **Images** → `hello-world`. Aba **Containers** → um container parado (*Exited*) com um nome sorteado.

#### A2. A imagem base do projeto

**O que estamos fazendo:** baixando a imagem de onde o nosso projeto parte, e olhando o que vem dentro dela.

Abra o `Dockerfile` e veja a primeira instrução:
```dockerfile
FROM python:3.12-slim
```
Isso quer dizer que a nossa imagem **parte** da `python:3.12-slim`: um Linux enxuto (*slim*) que já vem com o Python 3.12. Essa imagem não está no GitHub: ela vem do **Docker Hub**. Vamos baixá-la:

```bash
docker pull python:3.12-slim
docker images
```
**O que acontece:** o `docker pull` só baixa, não roda nada. Agora são **duas** imagens: `hello-world` e `python:3.12-slim`.

Agora vamos **olhar dentro** dela, abrindo um container com o Python:
```bash
docker run -it --rm python:3.12-slim python
```
- `python:3.12-slim` → a imagem (já está na máquina, então não baixa de novo)
- `python` no fim → o comando que roda dentro do container: abre o Python interativo
- `-it` → interativo: o que você digita vai para dentro do container
- `--rm` → apaga o container quando você sair

Depois desse comando, **o terminal muda**: aparece o `>>>`. Isso quer dizer que agora você está **dentro do container**, no Python da imagem, e não mais no terminal da sua máquina. O `>>>` é o Python esperando um comando; ele não faz parte do que se digita.

Digite **uma linha de cada vez**, apertando Enter depois de cada uma:

1. Qual Python está rodando:
   ```python
   import sys; sys.version
   ```
   Resultado: `'3.12.x ...'`. É a versão da imagem, não a da sua máquina.
2. Tem pandas?
   ```python
   import pandas
   ```
   Resultado: `ModuleNotFoundError: No module named 'pandas'`. A imagem base tem só o Python, nenhum pacote.
3. Sair do Python e do container:
   ```python
   exit()
   ```
   O terminal volta ao normal, e o `--rm` apaga o container.

**Por que fazemos isso:**
- **Nada foi instalado na sua máquina.** O Python que rodou está dentro da imagem. Mesmo quem não tem Python instalado vê o 3.12.
- **A imagem base não traz pacotes.** Ela tem só o Python. Quem decide os pacotes somos nós, no `Dockerfile`, e é disso que trata a aula.
- **Ela fica baixada.** Na Parte B, o `docker build` reaproveita essa imagem, sem baixar de novo.

#### A3. Ver e limpar os containers

```bash
docker ps -a                  # o container do hello-world aparece, parado
docker container prune -f     # apaga os containers parados
```
O container do Python não aparece na lista: o `--rm` já o apagou. As imagens continuam lá: apagar um container não apaga a imagem.

👀 **No Desktop:** o mesmo pela aba **Containers** (botão de lixeira).

---

### Parte B: empacotar a API de churn

Agora usamos o projeto. O objetivo é transformar esta pasta numa imagem com tudo que a API precisa, e rodar essa imagem.

#### B1. O que o projeto faz

- **`requirements.txt`:** os 5 pacotes que o projeto pede, todos com versão fixa (`==`). Por exemplo, `scikit-learn==1.6.1` instala sempre a 1.6.1.
- **`treinar.py`:** lê o dataset, treina um modelo simples (4 colunas, regressão logística) e salva em `model/modelo.joblib`. Não é preciso rodar: ele roda **dentro** do build.
- **`app.py`:** a API, com duas rotas. `/health` devolve a versão do scikit-learn que está **dentro do container**; `/predict` recebe um cliente e devolve a probabilidade de churn.

#### B2. A receita: o `Dockerfile`, instrução por instrução

O `Dockerfile` é um arquivo de texto com a receita da imagem. Cada linha começa com uma **instrução**, em maiúsculas (`FROM`, `COPY`, `RUN`...), seguida do que ela precisa. O Docker lê de cima para baixo, e o `docker build` (B3) executa cada linha.

O nosso, sem os comentários:
```dockerfile
FROM python:3.12-slim
WORKDIR /app
RUN useradd --create-home appuser
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY data/ data/
COPY treinar.py .
RUN python treinar.py
COPY app.py .
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

**As 7 instruções, em uma linha cada:**

| Instrução | Em uma frase |
|---|---|
| `FROM` | de qual imagem partir |
| `WORKDIR` | em qual pasta, dentro da imagem, trabalhar |
| `COPY` | copiar arquivos da pasta do projeto para dentro da imagem |
| `RUN` | executar um comando **durante o build**; o resultado fica gravado na imagem |
| `USER` | com qual usuário o container roda |
| `EXPOSE` | anotar em qual porta a aplicação escuta |
| `CMD` | o comando que roda **toda vez que um container sobe** |

**Agora, linha a linha:**

**`FROM python:3.12-slim`**
Todo Dockerfile começa com `FROM`: é a imagem de partida. Aqui, a `python:3.12-slim` da A2, um Linux enxuto com o Python 3.12. O formato é `nome:tag`, e a tag é a versão. Fixamos `3.12-slim` em vez de `latest` porque `latest` muda com o tempo, e o build de amanhã partiria de outra imagem.

**`WORKDIR /app`**
Define a pasta de trabalho **dentro da imagem**. Se a pasta não existe, ela é criada. Daqui para baixo, tudo acontece em `/app`, e o `.` passa a significar `/app`. Não tem relação com as pastas da sua máquina.

**`RUN useradd --create-home appuser`**
O `RUN` executa um comando dentro da imagem, **durante o build**, e o resultado fica gravado nela (vamos ver mais dele logo abaixo). Aqui, o comando `useradd` cria um usuário comum do Linux, chamado `appuser`, sem poderes de administrador. O `--create-home` cria a pasta pessoal dele. Ele só passa a ser usado no fim, no `USER`.

**`COPY requirements.txt .`**
O `COPY` copia da **pasta do projeto, na sua máquina**, para **dentro da imagem**. O formato é `COPY origem destino`. Aqui, a origem é o `requirements.txt` do projeto e o destino é `.`, a pasta de trabalho. O arquivo vai parar em `/app/requirements.txt`.

**`RUN pip install --no-cache-dir -r requirements.txt`**
Outro `RUN`, agora com o pip:
- `pip install -r requirements.txt` → instala todos os pacotes da lista (o `-r` quer dizer "leia de um arquivo")
- `--no-cache-dir` → não guarda uma cópia dos arquivos baixados, o que deixa a imagem menor

Depois desta linha, os 5 pacotes e as dependências deles estão dentro da imagem.

**`COPY data/ data/` e `COPY treinar.py .`**
Mais dois `COPY`: a pasta `data/` inteira vai para `/app/data/`, e o `treinar.py` vai para `/app/`.

**`RUN python treinar.py`**
Outro `RUN`: treina o modelo **durante o build**. O arquivo `model/modelo.joblib` é criado dentro da imagem. Por isso quem usa a imagem não precisa treinar nada: o modelo já vem pronto.

**`COPY app.py .`**
Copia o código da API para `/app/`. Repare que cada `COPY` diz exatamente o que entra na imagem. Nada além disso vai junto, e isso vai importar na Parte C.

**`USER appuser`**
Daqui para baixo, tudo roda com o usuário `appuser`, inclusive a API. Sem esta linha, o container rodaria como `root`, o administrador do Linux, que pode tudo. Ele vem depois do treino porque o treino precisa gravar o modelo em `/app`, e essa pasta pertence ao root.

**`EXPOSE 8000`**
Anota que a API escuta na porta 8000. É uma documentação: **não abre a porta sozinho**. Quem liga a porta da sua máquina à do container é o `-p 8000:8000` do `docker run`, na B4.

**`CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]`**
O comando que roda **quando um container sobe** a partir da imagem. Ele não roda no build. Cada palavra vai entre aspas, separada por vírgula:
- `uvicorn` → o servidor que coloca a API no ar
- `app:app` → no arquivo `app.py`, use o objeto `app` (a API FastAPI)
- `--host 0.0.0.0` → aceita conexões vindas de fora do container; sem isso, o navegador da sua máquina não alcançaria a API
- `--port 8000` → escuta na porta 8000, a mesma do `EXPOSE`

**`RUN` x `CMD`:** o `RUN` roda **uma vez, no build**, e o resultado fica na imagem (os pacotes instalados, o modelo treinado). O `CMD` roda **toda vez que um container sobe** (a API no ar).

**Por que nesta ordem.** Cada instrução vira uma **camada** da imagem, e o Docker guarda as camadas em cache. Quando um arquivo muda, a camada dele e todas as que vêm depois são refeitas. Por isso a ordem vai do que muda menos para o que muda mais:

| Ordem | O que é | Muda com que frequência |
|---|---|---|
| 1 | imagem base, pasta de trabalho e usuário | quase nunca |
| 2 | pacotes (`requirements.txt` + `pip install`) | às vezes |
| 3 | dados e treino | às vezes |
| 4 | código da API (`app.py`) | o tempo todo |

Assim, quando mudamos só o código, o `pip install` não roda de novo. Vamos ver isso acontecer na C6.

**O `.dockerignore`.** Fica ao lado do Dockerfile e lista o que **não** deve ir para dentro da imagem, mesmo num `COPY`: a pasta `.git`, ambientes virtuais (`.venv/`), a pasta `model/` local e os próprios Dockerfiles. Funciona como o `.gitignore`, só que para o build.

#### B3. Construir a imagem

```bash
docker build --progress=plain -t churn-api:1.0 .
```
- `-t churn-api:1.0` → o nome da imagem (`churn-api`) e a versão, chamada de **tag** (`1.0`)
- `.` no fim → "use esta pasta" (onde está o `Dockerfile`)
- `--progress=plain` → mostra a saída completa de cada passo. Sem ele, o Docker resume a saída e esconde o que cada passo imprimiu

**O que acontece:** o Docker executa o `Dockerfile` de cima para baixo. Cada passo `[k/9]` da saída é uma instrução, e cada instrução vira uma **camada** da imagem. No passo `[8/9] RUN python treinar.py` aparece `AUC no teste: 0.833`: é o modelo sendo treinado **dentro** do build. A saída é longa; role até esse passo.

> Rodou o build uma segunda vez e o `AUC` não apareceu? Os passos vieram como `CACHED`: o Docker reaproveitou o que já tinha feito e não treinou de novo. Para ver o treino outra vez: `docker build --no-cache --progress=plain -t churn-api:1.0 .`

```bash
docker images
```
A sua imagem, `churn-api` com a tag `1.0`, aparece ao lado das da Parte A. O build não baixou o `python:3.12-slim` de novo: reaproveitou o que já estava na máquina desde a A2.

👀 **No Desktop:** aba **Images** → `churn-api:1.0`.

#### B4. Subir o container e usar a API

```bash
docker run -d -p 8000:8000 --name churn churn-api:1.0
```
- `-d` → roda em segundo plano, liberando o terminal
- `-p 8000:8000` → liga a porta 8000 da sua máquina à porta 8000 do container
- `--name churn` → dá um nome ao container (senão o Docker sorteia um)

Abra no navegador: **http://localhost:8000/docs**

**O caminho até a página.** Quando você abre `localhost:8000` no navegador, o pedido sai da sua máquina, entra no container pela porta ligada com o `-p 8000:8000`, chega no `uvicorn` (o servidor que o `CMD` do Dockerfile colocou no ar) e é respondido pelo `app.py`, usando o modelo que foi treinado no build. Tudo que responde está **dentro do container**.

**O que é essa página.** É a documentação da API, gerada automaticamente pelo FastAPI (o formato se chama Swagger). Ela serve para ver e testar a API pelo navegador, sem escrever código. Nela aparecem:
- **No topo:** o nome da API, `Churn API`, e a versão, `1.0`.
- **Duas rotas**, que são os "endereços" que a API atende:
  - `GET /health` → **GET** é pedir uma informação. Esta rota responde se a API está funcionando.
  - `POST /predict` → **POST** é enviar dados. Esta rota recebe um cliente e devolve a previsão.
- **No fim, Schemas:** o formato dos dados que a API aceita. O `Cliente` tem 4 campos.

**Testar o `/health`:**
1. Clique em `GET /health` para abrir.
2. Clique em **Try it out** e depois em **Execute**.
3. Em **Server response**: o **Code** `200` quer dizer "deu certo", e o **Response body** é a resposta:
   ```json
   {"status": "ok", "versao_api": "1.0", "scikit_learn": "1.6.1"}
   ```
   O `scikit_learn: 1.6.1` é a versão instalada **dentro do container**, a que o `requirements.txt` pediu. É o gerenciamento de pacotes aparecendo na prática.

**Testar o `/predict`:**
1. Clique em `POST /predict`, depois em **Try it out**.
2. No **Request body** aparece um exemplo de cliente em JSON. Apague e cole um dos clientes abaixo.
3. Clique em **Execute** e veja o **Response body**.

Os 4 campos do cliente:

| Campo | O que é |
|---|---|
| `tenure` | há quantos meses é cliente |
| `MonthlyCharges` | valor da fatura mensal |
| `Contract` | tipo de contrato: `Month-to-month` (mensal), `One year` ou `Two year` |
| `InternetService` | tipo de internet: `DSL`, `Fiber optic` (fibra) ou `No` |

A resposta tem 2 campos: `probabilidade_churn`, a chance de o cliente cancelar (de 0 a 1), e `vai_cancelar`, que é `true` quando essa chance é de 0,5 ou mais.

Clientes para testar:

| Cliente | JSON | Resultado |
|---|---|---|
| Novo, plano mensal, fibra | `{"tenure": 2, "MonthlyCharges": 85.5, "Contract": "Month-to-month", "InternetService": "Fiber optic"}` | 0,698: deve cancelar |
| 5 anos de casa, contrato de 2 anos | `{"tenure": 60, "MonthlyCharges": 40, "Contract": "Two year", "InternetService": "DSL"}` | 0,018: deve ficar |

#### B5. Olhar por dentro do container

👀 **No Desktop:** aba **Containers** → clicar em `churn`.

**O topo da tela:**
- `churn` → o nome que demos com `--name`. Ao lado, o ID do container e a imagem de onde ele veio: `churn-api:1.0`.
- `8000:8000` → a porta ligada com o `-p`. Clicar nela abre a API no navegador.
- **STATUS: Running** → o container está rodando. Os botões ao lado param, iniciam, reiniciam e apagam o container.

**As abas:**

| Aba | O que mostra |
|---|---|
| **Logs** | O que a API imprime. Cada chamada feita no `/docs` aparece aqui, com o código `200` |
| **Inspect** | A configuração do container (portas, comando, variáveis) |
| **Exec** | Um terminal **dentro** do container |
| **Files** | As pastas e os arquivos **dentro** do container |
| **Stats** | Uso de memória e CPU |

**Na aba Files**, aparece o Linux inteiro que está dentro do container: pastas como `bin`, `etc`, `usr`. Dois lugares interessam:

1. **`/app`**, a pasta do `WORKDIR`, no começo da lista. Dentro dela estão os arquivos que o `COPY` trouxe do projeto (`app.py`, `treinar.py`, `requirements.txt`, `data/`) e a pasta `model/`, com o `modelo.joblib` treinado no build.
2. **Onde os pacotes moram:** abrir `usr` → `local` → `lib` → `python3.12` → `site-packages`. Cada pasta ali é um pacote instalado pelo `pip install`: `pandas`, `sklearn`, `fastapi`, `numpy`, `scipy`... Pedimos 5 no `requirements.txt`, mas aparecem bem mais: cada pacote traz os pacotes de que ele depende.
   - Dentro de `lib` aparecem só alguns arquivos `libpython...` e as pastas `pkgconfig` e `python3.12`. É preciso abrir a `python3.12`.
   - A `python3.12` tem centenas de arquivos: é a biblioteca padrão do Python, que já vem na imagem base. Estão em ordem alfabética, e a `site-packages` fica **perto do fim** da lista: é preciso rolar bastante.
   - Caminho mais rápido: na aba **Exec**, rodar `ls /usr/local/lib/python3.12/site-packages`.

**Na aba Exec**, o mesmo pelo terminal:
```bash
ls
ls model
whoami
```
O primeiro lista os arquivos de `/app`; o segundo mostra o `modelo.joblib`; o terceiro responde `appuser`, o usuário do `USER` (voltamos a isso na Parte C).

---

### Parte C: boas práticas, a imagem boa x a imagem insegura

> **Objetivo da parte:** comparar a nossa receita com uma receita insegura, que também funciona, e ver na prática por que ela não deveria ir para produção: tamanho, usuário root, segredo dentro da imagem, cache e vulnerabilidades.

A imagem funciona e a API responde. Mas funcionar não basta. Agora vamos construir uma segunda imagem do mesmo projeto, com uma receita que muita gente escreve no começo. Ela também funciona. A pergunta é: o que ela tem de errado?

#### C1. Um segredo na pasta do projeto
**O que estamos fazendo:** criando um arquivo `.env` com uma senha de teste, como os projetos reais costumam ter.

**Por quê.** Em projetos de verdade, é comum ter na pasta um arquivo `.env` com senhas e chaves: acesso ao banco de dados, a um storage na nuvem, a uma API paga. Esse arquivo **não vai para o GitHub** (o `.gitignore` do projeto já cuida disso), mas fica na pasta, na máquina de quem desenvolve. Vamos criar um, com um valor de mentira, para ver o que cada receita faz com ele.

```bash
echo "API_KEY=segredo-de-teste-123" > .env
```
> Windows (PowerShell): `Set-Content .env "API_KEY=segredo-de-teste-123"`

#### C2. A receita insegura
**O que estamos fazendo:** lendo o `Dockerfile.inseguro` e construindo a imagem dele.

Abrir o `Dockerfile.inseguro` no editor:
```dockerfile
FROM python:3.12
WORKDIR /app
COPY . .
RUN pip install fastapi uvicorn pandas scikit-learn joblib
RUN python treinar.py
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```
Parece mais simples que o nosso, e funciona. Comparando linha a linha com o `Dockerfile` da B2:

| Na receita insegura | Na nossa receita | O que vamos ver |
|---|---|---|
| `FROM python:3.12` (completa) | `FROM python:3.12-slim` | C3: tamanho |
| Nenhum `USER` | `USER appuser` | C4: quem roda o container |
| `COPY . .` (a pasta inteira) | um `COPY` para cada arquivo necessário | C5: o que entra na imagem |
| `COPY . .` **antes** do `pip install` | código copiado por último | C6: cache |
| `pip install` sem versões | `requirements.txt` com versões fixas (`==`) | cada build pode trazer versões diferentes |

Construir:
```bash
docker build -f Dockerfile.inseguro -t churn-api:inseguro .
```
- `-f Dockerfile.inseguro` → usa este arquivo como receita, em vez do `Dockerfile` padrão
- `-t churn-api:inseguro` → mesmo nome, outra tag

**Resultado:** na primeira vez, leva alguns minutos, porque o Docker baixa a imagem base `python:3.12` completa, que é grande. O build termina sem erro: a imagem insegura **funciona**. O problema não aparece no build.

#### C3. Tamanho
**O que estamos fazendo:** comparando o tamanho das duas imagens.
```bash
docker images churn-api
```
**Resultado:** `1.0`: **733 MB** · `inseguro`: **2,31 GB**. Três vezes maior.

**Por quê.** A `python:3.12` completa traz compiladores, bibliotecas de desenvolvimento e ferramentas que a API nunca usa. A `slim` traz só o necessário para rodar Python.

**Por que isso importa:** cada vez que a imagem vai para um servidor, ela é baixada inteira. Imagem maior = deploy mais lento, mais custo de armazenamento e **mais pacotes do sistema que podem ter falhas de segurança** (vamos contar na C7).

👀 **No Desktop:** aba **Images**, as duas lado a lado. Clicar em `churn-api:1.0`: a lista de camadas mostra cada linha do Dockerfile com seu tamanho. A mais pesada, depois da base, é a do `pip install`.

#### C4. Quem roda o container
**O que estamos fazendo:** perguntando para cada imagem com qual usuário ela roda.
```bash
docker run --rm churn-api:1.0 whoami
docker run --rm churn-api:inseguro whoami
```
- `whoami` → um comando do Linux que responde "quem sou eu"

**Resultado:** `1.0` → `appuser` · `inseguro` → `root`.

**Por que isso importa.** `root` é o administrador do Linux: pode tudo. Se alguém explorar uma falha da API, ganha esse poder dentro do container, e fica mais perto de alcançar a máquina onde ele roda. Na nossa receita, as linhas `RUN useradd --create-home appuser` e `USER appuser` (B2) fazem a API rodar com um usuário comum, que não pode mexer no sistema.

#### C5. O que foi junto para dentro da imagem
**O que estamos fazendo:** listando os arquivos que cada receita colocou em `/app`.
```bash
docker run --rm churn-api:1.0 ls -a
docker run --rm churn-api:inseguro ls -a
```
- `ls -a` → lista os arquivos da pasta, inclusive os ocultos (os que começam com `.`)

**Resultado:**
- `1.0`: `app.py`, `data`, `model`, `requirements.txt`, `treinar.py`. Só o que a API precisa.
- `inseguro`: tudo isso **e mais** `.env`, `.gitignore`, `.dockerignore`, `README.md`.

O `.env` está lá. Vamos ler:
```bash
docker run --rm churn-api:inseguro cat .env
```
**Resultado:** `API_KEY=segredo-de-teste-123`

**Por que isso importa.** A senha agora faz parte da imagem. Qualquer pessoa que baixar essa imagem de um registry consegue ler, do mesmo jeito que acabamos de fazer. E apagar o arquivo numa linha seguinte do Dockerfile não resolve: ele continua guardado na camada do `COPY . .`.

**Como a nossa receita evita isso:** cada `COPY` lista exatamente o que entra. O `.env` nunca é copiado. A segunda proteção é o `.dockerignore`: em projetos reais, coloque o `.env` nele também. Aqui deixamos de fora de propósito, só para esta demonstração.


#### C6. Mudar o código: cache
**O que estamos fazendo:** mudando **só o código** e reconstruindo as duas imagens, para ver o efeito da ordem das instruções.

**O que mudamos.** Uma única linha do `app.py`, a linha 10:
```python
VERSAO_API = "1.0"     # antes
VERSAO_API = "1.1"     # depois
```
O `VERSAO_API` é o número de versão que a própria API informa: aparece no topo da página `/docs` e na resposta do `/health`. Não mexemos em pacotes, nos dados nem no modelo. **Só no código**, que é o que mais muda no dia a dia.

**1. Mudar e salvar.** No `app.py`, linha 10, trocar `"1.0"` por `"1.1"` e **salvar o arquivo**. Conferir:
```bash
grep VERSAO_API app.py        # tem que mostrar "1.1" (no Windows: Select-String VERSAO_API app.py)
```

**2. Construir as duas de novo.**
```bash
docker build -t churn-api:1.1 .
docker build -f Dockerfile.inseguro -t churn-api:inseguro .
```

**Resultado:**

| Imagem | Tempo | O que foi refeito |
|---|---|---|
| `1.1` (nossa) | **menos de 1 s** | só o `[9/9] COPY app.py`; todo o resto `CACHED` |
| `inseguro` | **cerca de 20 s** | o `COPY . .` e **tudo depois dele**: reinstalou todos os pacotes e treinou de novo |

**Por quê.** A cada build, o Docker confere as instruções de cima para baixo. Na primeira que mudou, ele refaz aquela camada e todas as que vêm depois. Na nossa receita, o `COPY app.py` é a **última** camada, então só ela é refeita. Na insegura, o `COPY . .` vem **antes** do `pip install`: qualquer mudança em qualquer arquivo da pasta reinstala todos os pacotes. Hoje são 20 s; num projeto maior, são minutos a cada mudança de uma linha.

> O `COPY app.py` também veio `CACHED`? O Docker não viu mudança no `app.py`: confira se o arquivo foi salvo, com o `grep` acima.

**3. Conferir que o código novo está no ar.** O container `churn` ainda roda a imagem `1.0`. Trocamos pelo novo:
```bash
docker rm -f churn
docker run -d -p 8000:8000 --name churn churn-api:1.1
```
- `docker rm -f churn` → apaga o container antigo (o `-f` força, mesmo com ele rodando)
- `docker run ...` → sobe um container novo, agora da `churn-api:1.1`

No navegador, recarregar o `/docs`: o topo mostra a versão `1.1`, e o `/health` responde `"versao_api": "1.1"`.


#### C7. Vulnerabilidades, Docker Scout
**O que estamos fazendo:** contando as falhas de segurança conhecidas (CVEs) nos pacotes de cada imagem.

👀 **No Desktop:** aba **Images** → clicar na imagem → seção de **vulnerabilidades** (Docker Scout). Ela lista os pacotes com falhas conhecidas, do sistema (Debian) e do Python, separados por gravidade. Pelo terminal, o mesmo resumo:
```bash
docker scout quickview churn-api:1.0
docker scout quickview churn-api:inseguro
```

**Resultado (medido em 08/12/2026):**

| Imagem | Alta | Média | Baixa |
|---|---|---|---|
| `1.0` | 6 | 10 | 40 |
| `inseguro` | 12 | 66 | 239 |

**Por quê.** Quase tudo vem da imagem base: a completa tem muito mais pacotes do sistema, e cada pacote a mais é uma chance a mais de falha. A `slim` não zera as vulnerabilidades, mas reduz muito.

> Os números mudam com o tempo: novas falhas são descobertas e novas versões das imagens base são publicadas. Pode pedir login no Docker Hub (a conta é gratuita).

#### Resumo da Parte C

| Boa prática | Na nossa receita |
|---|---|
| Imagem base enxuta, com versão fixa | `FROM python:3.12-slim` |
| Não rodar como root | `RUN useradd` + `USER appuser` |
| Copiar só o necessário | um `COPY` por arquivo, e `.dockerignore` |
| Ordem: do que muda menos para o que muda mais | código por último |
| Versões fixas | `requirements.txt` com `==` |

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
docker rmi churn-api:1.0 churn-api:1.1 churn-api:inseguro python:3.12
docker system df
rm .env
```
O `docker system df` mostra quanto espaço o Docker ainda ocupa. No Windows (PowerShell), o último comando é `Remove-Item .env`.

---

**Dataset:** [Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) (amostra pública da IBM), cópia local para o build não depender de download.
