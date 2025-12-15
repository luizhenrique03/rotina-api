"""
Serviço para recuperação de senha
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime, timedelta
import secrets
from app.models.orm.usuario import Usuario
from app.models.orm.password_reset_token import PasswordResetToken
from app.core.security import gerar_hash_senha
from app.config.settings import settings
from app.services.email_service import enviar_email_reset_senha


def solicitar_reset_senha(db: Session, email: str) -> dict:
    """Solicita reset de senha e gera token"""
    usuario = db.query(Usuario).filter(Usuario.email == email).first()
    
    # Por segurança, sempre retorna sucesso mesmo se email não existir
    if not usuario:
        return {
            "message": "Se o email existir, um link de recuperação foi enviado"
        }
    
    # Gera token seguro
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=1)
    
    # Armazena token no banco de dados
    reset_token = PasswordResetToken(
        token=token,
        email=email,
        expires_at=expires_at,
        usado=False
    )
    db.add(reset_token)
    db.commit()
    
    # Envia email com token
    try:
        enviar_email_reset_senha(email, token)
    except Exception as e:
        # Log do erro mas não falha a requisição
        from app.core.logging_config import logger
        logger.error(f"Erro ao enviar email de reset: {e}")
        # Em desenvolvimento, ainda retorna token
        if settings.environment == "development":
            pass
    
    # Em desenvolvimento, retorna token no response
    response = {
        "message": "Se o email existir, um link de recuperação foi enviado"
    }
    
    if settings.environment == "development":
        response["token"] = token  # Apenas em desenvolvimento
    
    return response


def resetar_senha_com_token(db: Session, token: str, nova_senha: str) -> dict:
    """Resetar senha usando token válido"""
    # Busca token no banco de dados
    reset_token = db.query(PasswordResetToken).filter(
        PasswordResetToken.token == token
    ).first()
    
    if not reset_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido ou expirado"
        )
    
    # Verifica se token já foi usado
    if reset_token.usado:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token já foi utilizado"
        )
    
    # Verifica se token expirou
    if datetime.utcnow() > reset_token.expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token expirado"
        )
    
    # Busca usuário
    usuario = db.query(Usuario).filter(Usuario.email == reset_token.email).first()
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado"
        )
    
    # Atualiza senha
    usuario.senha_hash = gerar_hash_senha(nova_senha)
    
    # Marca token como usado
    reset_token.usado = True
    
    db.commit()
    
    return {
        "message": "Senha alterada com sucesso"
    }

