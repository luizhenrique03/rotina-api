"""
Testes para rotas de autenticação
"""
import pytest
from fastapi import status


def test_registrar_usuario_sucesso(client):
    """Testa registro de usuário com sucesso"""
    response = client.post(
        "/api/auth/registro",
        json={
            "nome": "João Silva",
            "email": "joao@email.com",
            "senha": "senha123",
            "telefone": "11999999999"
        }
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["email"] == "joao@email.com"
    assert data["nome"] == "João Silva"
    assert "senha" not in data  # Senha não deve estar na resposta
    assert "senha_hash" not in data


def test_registrar_usuario_email_duplicado(client, usuario_teste):
    """Testa registro com email já existente"""
    response = client.post(
        "/api/auth/registro",
        json={
            "nome": "Outro Usuário",
            "email": "teste@email.com",  # Email já existe
            "senha": "senha123"
        }
    )
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "já cadastrado" in response.json()["detail"].lower()


def test_login_sucesso(client, usuario_teste):
    """Testa login com credenciais válidas"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "teste@email.com",
            "senha": "senha123"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_email_inexistente(client):
    """Testa login com email que não existe"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "naoexiste@email.com",
            "senha": "senha123"
        }
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "incorretos" in response.json()["detail"].lower()


def test_login_senha_incorreta(client, usuario_teste):
    """Testa login com senha incorreta"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "teste@email.com",
            "senha": "senha_errada"
        }
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "incorretos" in response.json()["detail"].lower()


def test_obter_perfil_autenticado(client, token_teste):
    """Testa obter perfil do usuário autenticado"""
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token_teste}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["email"] == "teste@email.com"
    assert "senha" not in data


def test_obter_perfil_sem_autenticacao(client):
    """Testa obter perfil sem token"""
    response = client.get("/api/auth/me")
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_obter_perfil_token_invalido(client):
    """Testa obter perfil com token inválido"""
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer token_invalido_123"}
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


