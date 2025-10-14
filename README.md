# Backend Python - Microsserviços de Auth e Busca de Jurisprudência

Sistema com dois serviços independentes: autenticação de usuários com JWT e busca de jurisprudências com queries booleanas.

## Como Rodar

**Pré-requisitos:** Docker e Docker Compose instalados

```bash
# Clone o repositório
git clone <url-do-repositorio>
cd teste-python

# Suba os serviços
docker compose up -d

# Aguarde para tudo inicializar
```

Pronto! Os serviços estarão disponíveis em:
- **Auth API:** http://localhost:8000/docs
- **Search API:** http://localhost:8001/docs

O dataset com 15 jurisprudências já está incluído no repositório em `service-search/data/jurisprudencia.json`.

## Estrutura

```
service-auth/       # Serviço de autenticação (porta 8000)
├── app/
│   ├── api/           # Endpoints REST
│   ├── core/          # Configurações e segurança (JWT, bcrypt)
│   ├── domain/        # Entidades e interfaces
│   ├── infrastructure # PostgreSQL + SQLAlchemy
│   ├── schemas/       # Validação Pydantic
│   └── services/      # Lógica de negócio
└── tests/

service-search/     # Serviço de busca (porta 8001)
├── app/
│   ├── api/           # Endpoints REST
│   ├── core/          # Configurações e validação JWT
│   ├── domain/        # Entidades, value objects, interfaces
│   ├── infrastructure # Search engine in-memory
│   ├── schemas/       # Validação Pydantic
│   └── services/      # Lógica de busca
├── data/
│   └── jurisprudencia.json  # Dataset (15 documentos)
└── tests/
```

Usei Clean Architecture em ambos para separar lógica de negócio (domain) de implementação (infrastructure). Facilita trocar tecnologias depois se necessário.

## Arquitetura

**Dois serviços independentes:**
- **Auth** gerencia usuários e JWT (PostgreSQL)
- **Search** valida JWT e busca documentos (in-memory)

**Comunicação:** HTTP REST

Escolhi HTTP ao invés de gRPC porque:
- Mais simples de implementar e debugar
- Swagger automático
- Suficiente para o volume esperado
- gRPC seria overkill pra esse escopo

Os serviços compartilham a mesma `JWT_SECRET_KEY` para validação de tokens. O Search valida localmente sem precisar chamar o Auth (stateless, escala melhor).

## Tech Stack

- **FastAPI** - Performance + Swagger automático
- **PostgreSQL** - Banco do Auth (ACID transactions)
- **SQLAlchemy** - ORM
- **JWT (HS256)** - Autenticação stateless
- **Bcrypt** - Hash de senhas
- **Docker** - Containerização

## Testando

### 1. Registrar e fazer login

```bash
# Registrar usuário comum
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "João Silva",
    "email": "joao@teste.com",
    "password": "senha123",
    "role": "user"
  }'

# Login (pegar token)
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "joao@teste.com",
    "password": "senha123"
  }'

# Resposta:
# {"access_token": "eyJ...", "token_type": "bearer"}
```

Copie o `access_token` e use nas próximas requisições.

### 2. Buscar jurisprudência

```bash
TOKEN="seu_token_aqui"

# Busca simples
curl -X POST http://localhost:8001/api/v1/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "contrato"}'

# Operador AND (interseção)
curl -X POST http://localhost:8001/api/v1/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "contrato AND responsabilidade"}'

# Operador OR (união)
curl -X POST http://localhost:8001/api/v1/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "trabalho OR emprego"}'

# Operador NOT (exclusão)
curl -X POST http://localhost:8001/api/v1/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "recurso NOT criminal"}'
```

### 3. Stats (admin apenas)

```bash
# Registrar admin
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Admin",
    "email": "admin@teste.com",
    "password": "admin123",
    "role": "admin"
  }'

# Login admin e pegar token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@teste.com", "password": "admin123"}'

ADMIN_TOKEN="token_do_admin"

# Ver estatísticas
curl -X GET http://localhost:8001/api/v1/admin/stats \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

## Busca Booleana

Implementei um parser customizado e índice invertido in-memory.

**Como funciona:**

1. **Indexação (no startup):**
```python
# Cria um "dicionário invertido"
index = {
    "contrato": {"1", "3", "7"},       # docs que contêm "contrato"
    "responsabilidade": {"1", "2"}     # docs que contêm "responsabilidade"
}
```

2. **Busca AND:**
```python
# Query: "contrato AND responsabilidade"
docs = index["contrato"] & index["responsabilidade"]
# {"1", "3", "7"} ∩ {"1", "2"} = {"1"}
```

3. **Busca OR:**
```python
# Query: "contrato OR responsabilidade"  
docs = index["contrato"] | index["responsabilidade"]
# {"1", "3", "7"} ∪ {"1", "2"} = {"1", "2", "3", "7"}
```

4. **Busca NOT:**
```python
# Query: "contrato NOT trabalho"
docs = index["contrato"] - index["trabalho"]
# {"1", "3", "7"} - {"1"} = {"3", "7"}
```

É o mesmo algoritmo que Google/Elasticsearch usam (índice invertido). A diferença é que eles têm milhões de linhas de código e features avançadas. Pra 15 documentos, minha implementação simples funciona perfeitamente.

**Limitações conhecidas:**
- Não persiste entre restarts (in-memory)
- Sem ranking por relevância

Para produção com volume alto, migraria para Elasticsearch mantendo a mesma arquitetura (só trocar a camada de infrastructure).

## Dataset

O serviço carrega `service-search/data/jurisprudencia.json` no startup.

Formato esperado:
```json
[
  {
    "id": 1,
    "tribunal": "TJSP",
    "classe": "Apelação Cível",
    "assunto": "Danos morais - acidente",
    "ementa": "ACIDENTE. DANO MORAL CONFIGURADO...",
    "relator": "Des. João Silva",
    "data_julgamento": "2023-01-25"
  }
]
```

**Campos indexados para busca:**
- `ementa` (principal)
- `assunto`
- `classe`

Os outros campos (`tribunal`, `relator`, `data`) são retornados como metadata mas não entram na busca.

## Testes

```bash
# Rodar testes
docker exec service-search pytest -v
docker exec service-auth pytest -v

# Total: 14 testes unitários
# - 3 testes de autenticação (login ok, senha errada, user não existe)
# - 6 testes do parser de queries (AND, OR, NOT, complexas)
# - 5 testes do search engine (operadores booleanos, stats)
```

## Decisões Técnicas

### Por que FastAPI?
Performance, documentação automática (Swagger), e async nativo. É o framework mais moderno do ecossistema Python.

### Por que PostgreSQL?
Dados de usuários são estruturados e precisam de ACID. Considerei SQLite mas teria problema com múltiplas instâncias (lock de escrita) e tenho menos familiaridade.

### Por que HTTP REST?
Simplicidade. gRPC seria mais performático mas adiciona complexidade (debug, documentação). Para esse volume, HTTP é suficiente.

### Por que in-memory?
O desafio permite implementação simples. Para 15 documentos, um índice invertido em memória já é rápido. Mas futuramente poderiamos implementar Elasticsearch.

### Por que Clean Architecture?
Facilita trocar implementações. Se amanhã precisar migrar pra Elasticsearch ou MongoDB, só mudo a camada de infrastructure. Domain e Services permanecem iguais.

## SOLID e Design Patterns

Apliquei os princípios SOLID:
- **SRP**: Cada classe tem uma responsabilidade (AuthService ≠ UserService)
- **OCP**: Extensível via interfaces (UserRepository permite novas implementações)
- **LSP**: Implementações são substituíveis
- **ISP**: Interfaces específicas e coesas
- **DIP**: Services dependem de interfaces, não implementações

Design Patterns usados:
- **Repository** - abstração de persistência
- **Dependency Injection** - via FastAPI
- **Strategy** - parser de queries
- **Factory** - criação de JWT
- **Singleton** - search engine global

## Segurança

- **Senhas:** bcrypt com salt automático (12 rounds)
- **JWT:** HS256 com expiração em 30min
- **RBAC:** roles `admin` e `user` com validação nos endpoints
- **Validação:** Pydantic em todos os inputs

## Melhorias Futuras

Se fosse evoluir pra produção:
- Elasticsearch/OpenSearch (escala melhor, mais features)
- Redis para cache de tokens validados
- Refresh tokens (revogação granular)
- Paginação nos resultados
- CI/CD pipeline
