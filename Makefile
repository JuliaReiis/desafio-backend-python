.PHONY: help build up down logs clean test test-auth test-search install-auth install-search

help:
	@echo "Comandos disponíveis:"
	@echo "  make build          - Build das imagens Docker"
	@echo "  make up             - Iniciar todos os serviços"
	@echo "  make down           - Parar todos os serviços"
	@echo "  make logs           - Ver logs dos serviços"
	@echo "  make clean          - Limpar containers e volumes"
	@echo "  make test           - Executar todos os testes"
	@echo "  make test-auth      - Executar testes do serviço Auth"
	@echo "  make test-search    - Executar testes do serviço Search"
	@echo "  make install-auth   - Instalar dependências do Auth"
	@echo "  make install-search - Instalar dependências do Search"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Serviços iniciados!"
	@echo "Auth Service: http://localhost:8000/docs"
	@echo "Search Service: http://localhost:8001/docs"

down:
	docker-compose down

logs:
	docker-compose logs -f

clean:
	docker-compose down -v
	docker system prune -f

test:
	@echo "Executando testes do Serviço Auth..."
	cd service-auth && pytest -v
	@echo "Executando testes do Serviço Search..."
	cd service-search && pytest -v

test-auth:
	cd service-auth && pytest -v --cov=app

test-search:
	cd service-search && pytest -v --cov=app

install-auth:
	cd service-auth && pip install -r requirements.txt

install-search:
	cd service-search && pip install -r requirements.txt

restart:
	docker-compose restart

status:
	docker-compose ps

