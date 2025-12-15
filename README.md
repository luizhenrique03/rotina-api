# 📋 API de Gerenciamento de Rotinas

API REST desenvolvida com FastAPI para gerenciamento de rotinas pessoais. Permite que usuários criem, gerenciem e acompanhem suas rotinas diárias com autenticação segura, estatísticas e funcionalidades avançadas.

## 🚀 Tecnologias

- **FastAPI** - Framework web moderno e rápido
- **PostgreSQL** - Banco de dados relacional
- **SQLAlchemy** - ORM para Python
- **JWT** - Autenticação baseada em tokens
- **Pydantic** - Validação de dados
- **Alembic** - Migrations de banco de dados
- **Docker** - Containerização
- **Pytest** - Testes automatizados

## 📦 Funcionalidades

### Autenticação e Usuários
- ✅ Registro de usuários
- ✅ Login com JWT
- ✅ Refresh token (7 dias de expiração)
- ✅ Atualização de perfil
- ✅ Recuperação de senha via email
- ✅ Tokens de reset seguros armazenados no banco

### Gerenciamento de Rotinas
- ✅ Criar rotinas com nome, descrição, data e horário
- ✅ Listar rotinas com paginação
- ✅ Buscar rotinas por nome/descrição
- ✅ Filtrar por data, status de conclusão e horário
- ✅ Atualizar rotinas
- ✅ Marcar rotinas como concluídas
- ✅ Soft delete (exclusão lógica)
- ✅ Restaurar rotinas deletadas
- ✅ Validação que impede criar rotinas para datas passadas

### Estatísticas e Dashboard
- ✅ Estatísticas gerais (total, concluídas, pendentes, percentual)
- ✅ Estatísticas da semana atual com detalhamento por dia
- ✅ Estatísticas do mês atual

### Segurança
- ✅ Autenticação JWT obrigatória para rotas protegidas
- ✅ Rate limiting para prevenir abuso
- ✅ CORS configurável
- ✅ Validação de dados com Pydantic
- ✅ Senhas criptografadas com bcrypt
- ✅ Tratamento global de erros

### Qualidade
- ✅ Testes automatizados com pytest
- ✅ Logging estruturado (JSON em produção)
- ✅ Health check avançado
- ✅ Versionamento de API (`/api/v1/`)
- ✅ Documentação automática (Swagger/ReDoc)

## 🏗️ Estrutura do Projeto

```
projeto-rotina-back/
├── app/
│   ├── config/          # Configurações e settings
│   ├── core/            # Exceções, segurança, logging
│   ├── database/        # Conexão e configuração do banco
│   ├── models/          # Modelos Pydantic e ORM
│   ├── routes/          # Endpoints da API
│   ├── schemas/         # Schemas de validação
│   ├── services/        # Lógica de negócio
│   └── main.py          # Aplicação FastAPI
├── tests/               # Testes automatizados
├── docker-compose.yml   # Configuração Docker
├── Dockerfile           # Imagem Docker
└── requirements.txt     # Dependências Python
```

## 🛠️ Instalação e Configuração

### Pré-requisitos

- Python 3.11+
- Docker e Docker Compose (recomendado)
- PostgreSQL (se não usar Docker)

### Configuração com Docker (Recomendado)

1. Clone o repositório:
```bash
git clone <url-do-repositorio>
cd projeto-rotina-back
```

2. Configure as variáveis de ambiente no arquivo `.env`:
```env
DATABASE_URL=postgresql://postgres:senha@db:5432/rotina
SECRET_KEY=sua-chave-secreta-super-segura-com-pelo-menos-32-caracteres
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=*
ENVIRONMENT=development
```

3. Inicie os serviços:
```bash
docker-compose up -d
```

A API estará disponível em `http://localhost:8000`

### Configuração Manual

1. Instale as dependências:
```bash
pip install -r requirements.txt
```

2. Configure o banco de dados PostgreSQL e as variáveis de ambiente no `.env`

3. Execute as migrations (se usar Alembic):
```bash
alembic upgrade head
```

4. Inicie o servidor:
```bash
uvicorn app.main:app --reload
```

## 📚 Documentação da API

Após iniciar a aplicação, acesse:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Endpoints Principais

#### Autenticação
- `POST /api/auth/register` - Registrar novo usuário
- `POST /api/auth/login` - Fazer login
- `POST /api/auth/refresh` - Renovar token
- `GET /api/auth/me` - Obter perfil do usuário
- `PUT /api/auth/me` - Atualizar perfil
- `POST /api/auth/forgot-password` - Solicitar reset de senha
- `POST /api/auth/reset-password` - Resetar senha com token

#### Rotinas
- `GET /api/rotinas` - Listar rotinas (com filtros e paginação)
- `POST /api/rotinas` - Criar nova rotina
- `GET /api/rotinas/{id}` - Obter rotina específica
- `PUT /api/rotinas/{id}` - Atualizar rotina
- `DELETE /api/rotinas/{id}` - Deletar rotina (soft delete)
- `POST /api/rotinas/{id}/restore` - Restaurar rotina deletada
- `GET /api/rotinas/hoje` - Obter rotinas do dia atual

#### Estatísticas
- `GET /api/rotinas/estatisticas/geral` - Estatísticas gerais
- `GET /api/rotinas/estatisticas/semana` - Estatísticas da semana
- `GET /api/rotinas/estatisticas/mes` - Estatísticas do mês

#### Sistema
- `GET /` - Status da API
- `GET /health` - Health check avançado

## 🧪 Testes

Execute os testes automatizados:

```bash
pytest
```

Com cobertura:
```bash
pytest --cov=app tests/
```

## 🔒 Segurança

- Todas as rotas de rotinas exigem autenticação JWT
- Senhas são criptografadas com bcrypt
- Rate limiting configurado para prevenir abuso
- CORS configurável via variáveis de ambiente
- Tokens de reset têm expiração de 1 hora
- Validação rigorosa de dados de entrada

## 📊 Banco de Dados

O projeto utiliza PostgreSQL com as seguintes tabelas principais:

- **usuarios** - Dados dos usuários
- **rotinas** - Rotinas dos usuários
- **password_reset_tokens** - Tokens de recuperação de senha

As tabelas são criadas automaticamente na inicialização ou podem ser gerenciadas via Alembic.

## 🚢 Deploy

### Variáveis de Ambiente para Produção

Certifique-se de configurar adequadamente:

- `SECRET_KEY` - Chave secreta forte (mínimo 32 caracteres)
- `DATABASE_URL` - URL de conexão com o banco
- `CORS_ORIGINS` - Lista de origens permitidas (não use `*` em produção)
- `ENVIRONMENT` - Defina como `production`
- Configurações de email (SMTP/SendGrid/AWS SES)

## 📝 Licença

Este projeto é de uso pessoal/educacional.

## 👨‍💻 Desenvolvimento

Para contribuir ou desenvolver:

1. Crie uma branch para sua feature
2. Faça suas alterações
3. Execute os testes
4. Envie um pull request

---

**Status**: ✅ Projeto completo e pronto para produção
