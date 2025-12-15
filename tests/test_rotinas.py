"""
Testes para rotas de rotinas
"""
import pytest
from fastapi import status
from datetime import date, time, timedelta


def test_criar_rotina_sucesso(client, token_teste):
    """Testa criação de rotina com sucesso"""
    response = client.post(
        "/api/rotinas",
        headers={"Authorization": f"Bearer {token_teste}"},
        json={
            "nome": "Acordar cedo",
            "descricao": "Acordar às 6h",
            "data": str(date.today() + timedelta(days=1)),
            "horario": "06:00:00"
        }
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["nome"] == "Acordar cedo"
    assert data["descricao"] == "Acordar às 6h"
    assert "id" in data
    assert "usuario_id" in data


def test_criar_rotina_sem_autenticacao(client):
    """Testa criação de rotina sem autenticação"""
    response = client.post(
        "/api/rotinas",
        json={
            "nome": "Rotina Teste",
            "data": str(date.today())
        }
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_criar_rotina_data_passada(client, token_teste):
    """Testa criação de rotina com data no passado"""
    ontem = date.today() - timedelta(days=1)
    response = client.post(
        "/api/rotinas",
        headers={"Authorization": f"Bearer {token_teste}"},
        json={
            "nome": "Rotina Passada",
            "data": str(ontem)
        }
    )
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "passado" in response.json()["detail"].lower()


def test_listar_rotinas(client, token_teste, rotina_teste):
    """Testa listagem de rotinas do usuário"""
    response = client.get(
        "/api/rotinas",
        headers={"Authorization": f"Bearer {token_teste}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["nome"] == rotina_teste.nome


def test_listar_rotinas_sem_autenticacao(client):
    """Testa listagem sem autenticação"""
    response = client.get("/api/rotinas")
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_listar_rotinas_filtro_data(client, token_teste, rotina_teste):
    """Testa listagem com filtro de data"""
    response = client.get(
        "/api/rotinas",
        headers={"Authorization": f"Bearer {token_teste}"},
        params={"data": str(date.today())}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= 1
    assert all(r["data"] == str(date.today()) for r in data)


def test_listar_rotinas_filtro_concluida(client, token_teste, rotina_teste):
    """Testa listagem com filtro de conclusão"""
    response = client.get(
        "/api/rotinas",
        headers={"Authorization": f"Bearer {token_teste}"},
        params={"concluida": "false"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert all(not r["concluida"] for r in data)


def test_obter_rotinas_do_dia(client, token_teste, rotina_teste):
    """Testa obter rotinas do dia atual"""
    response = client.get(
        "/api/rotinas/dia",
        headers={"Authorization": f"Bearer {token_teste}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)
    assert all(r["data"] == str(date.today()) for r in data)


def test_obter_rotina_por_id(client, token_teste, rotina_teste):
    """Testa obter rotina específica por ID"""
    response = client.get(
        f"/api/rotinas/{rotina_teste.id}",
        headers={"Authorization": f"Bearer {token_teste}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == rotina_teste.id
    assert data["nome"] == rotina_teste.nome


def test_obter_rotina_inexistente(client, token_teste):
    """Testa obter rotina que não existe"""
    response = client.get(
        "/api/rotinas/99999",
        headers={"Authorization": f"Bearer {token_teste}"}
    )
    
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_atualizar_rotina(client, token_teste, rotina_teste):
    """Testa atualização de rotina"""
    response = client.put(
        f"/api/rotinas/{rotina_teste.id}",
        headers={"Authorization": f"Bearer {token_teste}"},
        json={
            "nome": "Rotina Atualizada",
            "concluida": True
        }
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["nome"] == "Rotina Atualizada"
    assert data["concluida"] is True


def test_deletar_rotina(client, token_teste, rotina_teste):
    """Testa deleção de rotina"""
    response = client.delete(
        f"/api/rotinas/{rotina_teste.id}",
        headers={"Authorization": f"Bearer {token_teste}"}
    )
    
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    # Verifica que foi deletada
    response_get = client.get(
        f"/api/rotinas/{rotina_teste.id}",
        headers={"Authorization": f"Bearer {token_teste}"}
    )
    assert response_get.status_code == status.HTTP_404_NOT_FOUND


def test_rotinas_isoladas_por_usuario(client, db_session, usuario_teste):
    """Testa que usuários só veem suas próprias rotinas"""
    from app.models.orm import Usuario, Rotina
    from datetime import date, time
    
    # Cria segundo usuário
    usuario2 = Usuario(
        nome="Usuário 2",
        email="usuario2@email.com",
        senha_hash="hash123"
    )
    db_session.add(usuario2)
    db_session.commit()
    db_session.refresh(usuario2)
    
    # Cria rotina para usuário 2
    rotina_usuario2 = Rotina(
        nome="Rotina Usuário 2",
        data=date.today(),
        usuario_id=usuario2.id
    )
    db_session.add(rotina_usuario2)
    db_session.commit()
    
    # Login como usuário 1
    response_login = client.post(
        "/api/auth/login",
        json={"email": "teste@email.com", "senha": "senha123"}
    )
    token = response_login.json()["access_token"]
    
    # Lista rotinas do usuário 1
    response = client.get(
        "/api/rotinas",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    rotinas = response.json()
    # Não deve conter rotina do usuário 2
    assert all(r["usuario_id"] == usuario_teste.id for r in rotinas)


