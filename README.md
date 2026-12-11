# Aula 05 - Aplicação web com Docker Compose

**Aluna:** Ana Carolina da Costa Nogueira
**Disciplina/Professor:** Aula 05 - Docker Compose - Prof. Jairo Melo

Aplicação de cadastro de produtos com três containers: frontend (HTML/JavaScript servido pelo Nginx), backend (Python/Flask) e banco de dados (PostgreSQL 16).

## Endereço de acesso

- Página: http://localhost:8081
- API (JSON): http://localhost:8081/api/produtos

A porta publicada do frontend foi alterada de `8080:80` para `8081:80` no `compose.yaml`, e o ambiente foi reexecutado com `docker compose up -d`.

## Estrutura

~~~text
aula05/
├── compose.yaml
├── README.md
├── frontend/   (index.html, app.js, nginx.conf, Dockerfile)
├── backend/    (app.py, requirements.txt, Dockerfile)
├── db/         (init.sql)
└── prints/     (capturas de tela)
~~~

## Comandos utilizados

Verificação do ambiente:

~~~bash
docker --version
docker compose version
~~~

Validar e iniciar:

~~~bash
docker compose config
docker compose up --build -d
docker compose ps
~~~

Testar a página e a API:

~~~bash
curl -s http://localhost:8081/api/produtos
# navegador: http://localhost:8081
~~~

Conferir diretamente no banco:

~~~bash
docker compose exec db psql -U aluno -d aula05 -c "SELECT id, nome, preco FROM produtos ORDER BY id;"
~~~

Comprovar a persistência (sem usar `-v`):

~~~bash
docker compose down
docker compose up -d
docker compose exec db psql -U aluno -d aula05 -c "SELECT id, nome, preco FROM produtos ORDER BY id;"
~~~

Logs dos serviços:

~~~bash
docker compose logs --tail=50 backend
docker compose logs --tail=50 db
docker compose logs --tail=50 frontend
~~~

Encerrar preservando os dados:

~~~bash
docker compose down
~~~

## Observação sobre a construção da imagem

Durante o primeiro `docker compose up --build`, o `pip install` do backend falhou por falta de resolução de DNS dentro do container de build. O problema foi resolvido configurando o DNS do Docker em `/etc/docker/daemon.json` (servidores 8.8.8.8 e 1.1.1.1) e reiniciando o serviço do Docker.

## Por que DB_HOST é `db`?

O Docker Compose cria automaticamente uma rede interna padrão para o projeto e conecta todos os serviços a ela. Nessa rede existe um DNS interno que resolve o **nome de cada serviço** para o IP do respectivo container. Como o serviço do banco se chama `db` no `compose.yaml`, o backend usa `DB_HOST=db` para encontrá-lo na porta 5432. Usar `localhost` não funcionaria, pois dentro do container do backend `localhost` é o próprio backend, e não o banco. Os IPs dos containers podem mudar a cada recriação, mas o nome do serviço permanece estável.

## Como a requisição do navegador chega à API

1. O navegador acessa `http://localhost:8081`. A porta 8081 do computador está publicada (`ports: "8081:80"`) para a porta 80 do container do frontend.
2. O Nginx entrega `index.html` e `app.js` ao navegador.
3. O JavaScript chama `fetch("/api/produtos")` com endereço relativo, ou seja, para a mesma origem da página (por isso não é necessário configurar CORS).
4. O Nginx recebe a requisição em `/api/`, e a regra `location /api/ { proxy_pass http://backend:5000; }` a encaminha ao serviço `backend` na porta 5000, mantendo o caminho `/api/produtos`.
5. O Flask (Python) trata a rota: no `GET` consulta os produtos e no `POST` valida os dados e executa o `INSERT`, conectando-se ao PostgreSQL em `db:5432`.
6. O PostgreSQL grava ou lê os dados, o Flask devolve a resposta em JSON, o Nginx a repassa ao navegador e o JavaScript atualiza a lista na página.

Somente a porta do frontend é publicada no computador; backend e banco ficam acessíveis apenas dentro da rede do Compose.

## Persistência

Os dados do PostgreSQL ficam no volume nomeado `dados_postgres`, montado em `/var/lib/postgresql/data`. Ao executar `docker compose down`, os containers são removidos, mas o volume permanece. Ao subir novamente com `docker compose up -d`, os produtos cadastrados continuam existindo. O script `init.sql` só é executado quando o diretório de dados está vazio (primeira inicialização).

## Adaptações realizadas

- Título da página personalizado com o nome da aluna.
- Três novos produtos cadastrados além dos dois iniciais (Caderno e Caneta): Mouse, Teclado e Monitor.
- Porta do frontend alterada para 8081.
- `compose.yaml` comentado com a finalidade de `build`, `ports`, `environment`, `volumes`, `depends_on` e `healthcheck`.

## Evidências (pasta `prints/`)

1. `01-docker-compose-ps.png` - serviços em execução, `db` healthy
2. `02-pagina-8081.png` - página personalizada com a lista de produtos
3. `03-api-json.png` - JSON em `/api/produtos`
4. `04-consulta-sql.png` - consulta SQL no PostgreSQL
5. `05-down-e-up.png` - `docker compose down` e `up -d`
6. `06-persistencia-pagina.png` - página com os dados após recriar os containers
7. `07-persistencia-sql.png` - consulta SQL após recriar os containers
8. `08-logs-backend.png`, `08-logs-db.png` e `08-logs-frontend.png` - logs dos três serviços
