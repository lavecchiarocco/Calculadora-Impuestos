from fastapi import APIRouter
from app.config.loader import get_config, AppConfig as LoaderAppConfig
from app.schemas.config import (
    AppConfigResponse, NCMSearchResult
)
from typing import Optional

router = APIRouter(prefix="/api", tags=["configuracion"])


def convert_config(config: LoaderAppConfig) -> AppConfigResponse:
    """Convierte los modelos del loader a los modelos de respuesta API"""
    return AppConfigResponse(
        vigencia_desde=config.vigencia_desde,
        tipo_cambio=config.tipo_cambio.model_dump(),
        topes=config.topes.model_dump(),
        aliquotas={k: v.model_dump() for k, v in config.aliquotas.items()},
        regimenes=config.regimenes.model_dump(),
        ncm_ejemplos=[n.model_dump() for n in config.ncm_ejemplos],
        redondeo=config.redondeo.model_dump()
    )


@router.get(
    "/config",
    response_model=AppConfigResponse,
    summary="Obtener configuración actual",
    description="Devuelve toda la configuración vigente: alícuotas, topes, regímenes, NCM de ejemplo, divisor volumétrico, redondeo."
)
async def obtener_config() -> AppConfigResponse:
    config = get_config()
    return convert_config(config)


@router.get(
    "/ncm",
    response_model=list[NCMSearchResult],
    summary="Buscar NCM en tabla local",
    description="Busca NCM por código o descripción (parcial, insensible a mayúsculas)."
)
async def buscar_ncm(q: Optional[str] = None) -> list[NCMSearchResult]:
    config = get_config()
    resultados = config.ncm_ejemplos
    
    if q:
        q_lower = q.lower()
        resultados = [
            n for n in resultados
            if q_lower in n.ncm.lower() or q_lower in n.descripcion.lower()
        ]
    
    return [
        NCMSearchResult(
            ncm=n.ncm,
            descripcion=n.descripcion,
            derecho_importacion=n.derecho_importacion,
            iva=n.iva
        )
        for n in resultados
    ]