"""
Configuração global para testes
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.connection import Base, get_db
from app.models.orm import Usuario, Rotina
from app.core.security import gerar_hash_senha


# Banco de dados em memória para testes
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Cria uma sessão de banco de dados para cada teste"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Cria um cliente de teste FastAPI"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def usuario_teste(db_session):
    """Cria um usuário de teste"""
    usuario = Usuario(
        nome="Usuário Teste",
        email="teste@email.com",
        senha_hash=gerar_hash_senha("senha123"),
        telefone="11999999999"
    )
    db_session.add(usuario)
    db_session.commit()
    db_session.refresh(usuario)
    return usuario


@pytest.fixture
def token_teste(client, usuario_teste):
    """Obtém token de autenticação para testes"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "teste@email.com",
            "senha": "senha123"
        }
    )
    return response.json()["access_token"]


@pytest.fixture
def rotina_teste(db_session, usuario_teste):
    """Cria uma rotina de teste"""
    from datetime import date, time
    rotina = Rotina(
        nome="Rotina Teste",
        descricao="Descrição teste",
        data=date.today(),
        horario=time(8, 0),
        usuario_id=usuario_teste.id
    )
    db_session.add(rotina)
    db_session.commit()
    db_session.refresh(rotina)
    return rotina


