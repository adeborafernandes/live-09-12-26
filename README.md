# Live 09/12: Gerenciamento de pacotes com Docker 🐳

Projeto do hands on da live de **09/12/2026 (19h30)**: uma API que prevê **churn** (cancelamento) de clientes de telecom, empacotada num container Docker.

O foco não é o modelo. É **como os pacotes Python entram na imagem** e por que isso decide se o seu modelo roda (ou não) na máquina de outra pessoa.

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
| `requirements.lock` | A lista completa do que foi instalado (21 pacotes), com versão exata | Parte C |
| `Dockerfile.inseguro` | Uma receita ruim, só para comparar | Parte D |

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
Copia o código da API para `/app/`.

**`USER appuser`**
Daqui para baixo, tudo roda com o usuário `appuser`, inclusive a API. Sem esta linha, o container rodaria como `root`, o administrador do Linux, que pode tudo. Ele vem depois do treino porque o treino precisa gravar o modelo em `/app`, e essa pasta pertence ao root. Rodar sem privilégios é uma das recomendações da documentação oficial do Docker (veja a D4).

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

Assim, quando mudamos só o código, o `pip install` não roda de novo. Vamos ver isso acontecer na C4.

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
2. **Onde os pacotes moram:** abrir `usr` → `local` → `lib` → `python3.12` → `site-packages`. Cada pasta ali é um pacote instalado pelo `pip install`: `pandas`, `sklearn`, `fastapi`, `numpy`, `scipy`... São os 21 da Parte C.
   - Dentro de `lib` aparecem só alguns arquivos `libpython...` e as pastas `pkgconfig` e `python3.12`. É preciso abrir a `python3.12`.
   - A `python3.12` tem centenas de arquivos: é a biblioteca padrão do Python, que já vem na imagem base. Estão em ordem alfabética, e a `site-packages` fica **perto do fim** da lista: é preciso rolar bastante.
   - Caminho mais rápido: na aba **Exec**, rodar `ls /usr/local/lib/python3.12/site-packages`.

**Na aba Exec**, o mesmo pelo terminal:
```bash
ls
ls model
whoami
```
O primeiro lista os arquivos de `/app`; o segundo mostra o `modelo.joblib`; o terceiro responde `appuser`, o usuário do `USER` (B2).

---

### Parte C: os pacotes dentro da imagem

Até aqui, a imagem funciona e a API responde. Agora vem a pergunta central da aula: **o que exatamente foi instalado dentro dessa imagem?** Na B5, a pasta `site-packages` estava cheia de pacotes. Mas o nosso pedido foi bem menor.

#### C1. Pedi 5, instalou quantos?

**1. Relembrar o pedido.** O `requirements.txt` é a lista do que **nós pedimos**:
```bash
cat requirements.txt
```
As linhas que começam com `#` são comentários. Depois delas, **5 pacotes**, cada um com versão fixa (`==`):
```
fastapi==0.115.6
uvicorn==0.34.0
pandas==2.2.3
scikit-learn==1.6.1
joblib==1.4.2
```

**2. Ver o que foi instalado.** Perguntar dentro do container:
```bash
docker exec churn pip freeze
```
- `docker exec` → roda um comando **dentro de um container que já está rodando**
- `churn` → em qual container (o nome que demos com `--name`)
- `pip freeze` → lista todos os pacotes instalados, com a versão

**Resultado:** **21 pacotes**. Pedimos 5, vieram 21.

**3. De onde vieram os outros 16.** Cada pacote que pedimos precisa de outros para funcionar, e o pip instala esses também, sem perguntar. São as **dependências transitivas**, as dependências das dependências:

| Pedimos | Ele trouxe junto |
|---|---|
| `fastapi` | `pydantic`, `starlette`, `typing-extensions` |
| ↳ `pydantic` | `annotated-types`, `pydantic-core`, `typing-inspection` |
| ↳ `starlette` | `anyio`, que trouxe o `idna` |
| `uvicorn` | `click`, `h11` |
| `pandas` | `numpy`, `python-dateutil`, `pytz`, `tzdata` |
| `scikit-learn` | `numpy`, `scipy`, `threadpoolctl` (e o `joblib`, que já tínhamos pedido) |
| `joblib` | nenhum |

> Para ver isso de qualquer pacote: `docker exec churn pip show pandas` (a linha `Requires` lista do que ele depende).

**4. Por que isso importa.** As 5 diretas estão travadas no `requirements.txt`. As 16 transitivas **não estão escritas em lugar nenhum**: o pip instalou a versão mais nova que existia no dia do build. Se construirmos a mesma imagem daqui a três meses, o `requirements.txt` vai ser o mesmo, mas essas 16 podem vir em outras versões. E uma delas já está dando sinal, como vamos ver na C2.

#### C2. Um sinal do problema

**Por que olhar isso.** Na C1 vimos que 16 pacotes vieram sem versão fixa. Isso parece um detalhe, até que um deles cause problema. A C2 mostra que **já está causando**, no nosso projeto, hoje.

O sinal apareceu no build da B3, no passo `[8/9] RUN python treinar.py`, mas no meio de uma saída longa, e passou despercebido. Volte na saída da B3 (role o terminal para cima) e procure, logo acima do `AUC`, a linha do `OptimizeWarning`.

> Não achou? A saída some se o terminal foi limpo. Para ver de novo: `docker build --no-cache --progress=plain -t churn-api:1.0 .` (cerca de 25 s). O `--no-cache` obriga o Docker a refazer todos os passos, inclusive o treino.

**O que aparece:**
```
.../sklearn/linear_model/_logistic.py:451: OptimizeWarning: Unknown solver options: iprint
Modelo salvo em model/modelo.joblib | AUC no teste: 0.833
```

**Como ler esse aviso:**
1. O caminho mostra que ele nasce no **scikit-learn** (`sklearn/linear_model/_logistic.py`), no código da regressão logística.
2. Para treinar, o scikit-learn chama uma função do **scipy** e passa uma opção chamada `iprint`.
3. O scipy responde que **não conhece** essa opção: `Unknown solver options`.

Por quê? O scikit-learn está na **1.6.1**, travado no `requirements.txt`. O scipy, que **nem pedimos**, veio na versão mais nova do dia do build: a **1.18.1**. Essa versão é bem mais nova do que a que o scikit-learn 1.6.1 conhecia, e não aceita mais essa opção.

> Para conferir a versão do scipy na imagem: `docker run --rm churn-api:1.0 pip show scipy`

**Por que isso importa.** Hoje é só um aviso, e a AUC continua 0,833. Mas é assim que começa o problema da abertura: nada mudou no nosso código, e mesmo assim o comportamento mudou, porque uma dependência que não controlamos mudou de versão. No próximo build, a mudança pode ser maior, e o aviso pode virar erro. A C3 resolve isso.

#### C3. A solução: o lock

Abra o `requirements.lock`: são os 21 pacotes, **todos com versão exata**. Ele foi gerado a partir da imagem que funcionou, com `pip freeze`, e as versões do `scipy` e do `numpy` foram ajustadas para a mesma época do scikit-learn 1.6.1.

No `Dockerfile`, troque `requirements.txt` por `requirements.lock` nas duas linhas:
```dockerfile
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
```
E construa a versão 1.1:
```bash
docker build -t churn-api:1.1 .
```
**O que acontece:** o `FROM`, o `WORKDIR` e o `useradd` aparecem como `CACHED` (reaproveitados). Do `pip install` para baixo, tudo é refeito, porque a camada dos pacotes mudou e as seguintes dependem dela. O `OptimizeWarning` some e a AUC continua 0,833.

> **requirements = o que pedimos · lock = o que foi instalado, com versão exata**

#### C4. Por que a ordem das camadas importa

**O que mudamos.** Uma única linha do `app.py`, a linha 10:
```python
VERSAO_API = "1.0"     # antes
VERSAO_API = "1.1"     # depois
```
O `VERSAO_API` é o número de versão que a própria API informa: aparece no topo da página `/docs`, ao lado do nome `Churn API`, e na resposta do `/health` (`"versao_api": "1.0"`). Não mexemos em pacotes, nos dados nem no modelo. **Só no código.**

**Por que essa mudança.** Mudar o código é o que mais se faz no dia a dia. Escolhemos uma mudança bem pequena e fácil de conferir, para ver o que o Docker faz quando **só o código** muda.

**Onde estamos.** Na C3, construímos a `churn-api:1.1` com o lock. Agora vamos construir de novo, com o mesmo nome `1.1`, só que com o `app.py` alterado.

**1. Mudar e salvar.** No `app.py`, linha 10, trocar `"1.0"` por `"1.1"` e **salvar o arquivo**. Conferir:
```bash
grep VERSAO_API app.py        # tem que mostrar "1.1" (no Windows: Select-String VERSAO_API app.py)
```

**2. Construir de novo.**
```bash
docker build -t churn-api:1.1 .
```

**O que acontece:** o build leva **menos de 1 segundo**:

| Passo | Resultado | Por quê |
|---|---|---|
| `[1/9]` a `[8/9]`: base, pasta, usuário, pacotes, dados, treino | `CACHED` | nada disso mudou desde a C3 |
| `[9/9] COPY app.py` | refeito | o `app.py` mudou |

**Por quê.** A cada build, o Docker confere as instruções de cima para baixo. Enquanto nada muda, ele reaproveita a camada pronta. Na primeira instrução que mudou, ele refaz aquela camada e todas as que vêm depois. Como o `COPY app.py` é a **última** linha do Dockerfile, só ela é refeita.

Compare com a C3: lá mudamos os **pacotes** (o lock), que ficam no passo 4. Por isso o `pip install`, o treino e tudo depois foram refeitos, e o build levou cerca de 20 segundos. É por isso que o código vem **por último** no Dockerfile. Se o `COPY` do código viesse antes do `pip install`, como no `Dockerfile.inseguro`, cada mudança de código reinstalaria todos os pacotes.

> O `COPY app.py` também veio `CACHED`? O Docker não viu mudança no `app.py`: confira se o arquivo foi salvo, com o `grep` acima.

**3. Conferir que o código novo está no ar.** O container `churn` ainda roda a imagem `1.0`. Trocamos pelo novo:
```bash
docker rm -f churn
docker run -d -p 8000:8000 --name churn churn-api:1.1
```
- `docker rm -f churn` → apaga o container antigo (o `-f` força, mesmo com ele rodando)
- `docker run ...` → sobe um container novo, agora da `churn-api:1.1`

No navegador, recarregar o `/docs`: o topo mostra a versão `1.1`. E o `/health` responde `"versao_api": "1.1"`, com o `scikit_learn` ainda na `1.6.1`: o código mudou, os pacotes não.

---

### Parte D: boas práticas, tamanho e segurança

O foco da aula foi o gerenciamento de pacotes. Para fechar, uma comparação de tamanho e a ligação do nosso `Dockerfile` com as [boas práticas oficiais do Docker](https://docs.docker.com/build/building/best-practices/).

#### D1. Tamanho

O `Dockerfile.inseguro` é uma receita que **não** deve ser usada como modelo: parte da imagem `python:3.12` completa, copia a pasta inteira antes de instalar os pacotes e não fixa nenhuma versão. Vamos só comparar o tamanho:
```bash
docker build -f Dockerfile.inseguro -t churn-api:inseguro .
docker images churn-api
```
- `-f Dockerfile.inseguro` → usa este arquivo como receita, em vez do `Dockerfile` padrão

A primeira vez demora alguns minutos, porque o Docker baixa a `python:3.12` completa. Resultado: a `1.0` fica com cerca de **730 MB** e a insegura com cerca de **2,3 GB**, três vezes maior, só pela imagem base.

**Por que importa:** imagem maior significa build e deploy mais lentos, mais espaço ocupado e mais programas do sistema que podem ter falhas de segurança.

#### D2. Camadas e vulnerabilidades

👀 **No Desktop:** aba **Images** → `churn-api:1.1`:
- **Camadas:** cada instrução do `Dockerfile` aparece com o seu tamanho. A do `pip install` é a mais pesada depois da base.
- **Vulnerabilidades (Docker Scout):** lista os pacotes com falhas de segurança conhecidas, do sistema e do Python. Pode pedir login no Docker Hub.

Pelo terminal, o mesmo resumo: `docker scout quickview churn-api:1.0` e `docker scout quickview churn-api:inseguro`. Em 08/12, a `1.0` tinha 6 falhas altas, 10 médias e 40 baixas, a `1.1` (com lock) 8, 14 e 42, e a insegura 12, 66 e 239. Os números mudam com o tempo.

#### D3. O nosso Dockerfile e as boas práticas oficiais

| Recomendação oficial | No nosso projeto |
|---|---|
| Escolher uma imagem base oficial e pequena | `FROM python:3.12-slim` |
| Fixar a versão da imagem base | `3.12-slim`, nunca `latest` |
| Aproveitar o cache de build | pacotes antes do código (C4) |
| Excluir arquivos com `.dockerignore` | `.git`, `.venv`, `model/` ficam de fora |
| Não instalar pacotes desnecessários | `--no-cache-dir` e base slim |
| Rodar sem privilégios (`USER`) | `useradd` + `USER appuser` |
| Containers efêmeros | `--rm` e `docker rm -f`: apagar e subir de novo |
| Um assunto por container | só a API aqui; um banco de dados ficaria noutro container |
| `CMD` na forma de lista, `WORKDIR` absoluto | `CMD ["uvicorn", ...]` e `WORKDIR /app` |

**Para ir além (a mesma página):** multi-stage build (um estágio treina, outro só serve o modelo), fixar a imagem base por *digest*, `docker build --pull` para pegar a base atualizada, `RUN --mount=type=bind` para o `requirements.txt` não ficar guardado na imagem, e construir e testar a imagem em CI.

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
docker rmi churn-api:1.0 churn-api:1.1 churn-api:inseguro
docker system df
```
O `docker system df` mostra quanto espaço o Docker ainda ocupa.

---

**Dataset:** [Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) (amostra pública da IBM), cópia local para o build não depender de download.
