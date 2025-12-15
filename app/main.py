from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from jose.exceptions import JWTError
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from sqlalchemy import text
from datetime import datetime
from app.config.settings import settings
from app.routes import api_router
from app.core.exceptions import AppException
from app.core.error_handlers import (
    app_exception_handler,
    validation_exception_handler,
    sqlalchemy_exception_handler,
    jwt_exception_handler,
    general_exception_handler
)
# Configura logging
from app.core.logging_config import logger
from app.database.connection import SessionLocal, Base, engine
from app.models.orm import Usuario, Rotina, PasswordResetToken

# Configura logging na inicialização
logger.info("Aplicação iniciada", extra={"environment": settings.environment})

# Cria tabelas automaticamente na inicialização (apenas se não existirem)
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Tabelas do banco de dados verificadas/criadas")
except Exception as e:
    logger.warning(f"Não foi possível criar tabelas automaticamente: {e}")

# Configuração de Rate Limiting
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API para gerenciamento de rotinas pessoais",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Aplica rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# Configuração CORS - usa a propriedade que converte string para lista
cors_origins = settings.cors_origins_list
if settings.environment == "production" and "*" in cors_origins:
    logger.warning("CORS permite todas as origens em produção! Configure CORS_ORIGINS no .env")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registra handlers de erro globais
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
app.add_exception_handler(JWTError, jwt_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Inclui as rotas da API com versionamento
app.include_router(api_router, prefix="/api/v1")
# Mantém compatibilidade com rotas antigas (sem versão)
app.include_router(api_router, prefix="/api")


@app.get("/")
def root():
    """Endpoint raiz da API"""
    return {
        "status": "API rodando",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
def health_check():
    """Endpoint de health check avançado"""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.app_version,
        "environment": settings.environment
    }
    
    # Verifica conexão com banco de dados
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        health_status["database"] = "ok"
    except Exception as e:
        health_status["database"] = "error"
        health_status["database_error"] = str(e)
        health_status["status"] = "degraded"
    
    # Status final
    if health_status["database"] != "ok":
        health_status["status"] = "unhealthy"
    
    return health_status
