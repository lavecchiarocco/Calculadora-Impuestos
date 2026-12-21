import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers import tipo_cambio

client = TestClient(app)

DOLARES = [
    {"casa": "blue", "nombre": "Blue", "venta": 1700, "fechaActualizacion": "2026-01-02"},
    {"casa": "oficial", "nombre": "Oficial", "venta": 1500, "fechaActualizacion": "2026-01-02"},
]


@pytest.fixture
def simular_dolarapi(monkeypatch, tmp_path):
    """Reemplaza internet por una respuesta fija y usa un caché descartable."""
    cache = tmp_path / "cache.json"
    monkeypatch.setattr(tipo_cambio, "CACHE_FILE", cache)
    cliente_real = httpx.AsyncClient

    def configurar(respuesta: httpx.Response):
        transporte = httpx.MockTransport(lambda _: respuesta)
        monkeypatch.setattr(
            tipo_cambio.httpx,
            "AsyncClient",
            lambda **kwargs: cliente_real(transport=transporte, **kwargs),
        )
        return cache

    return configurar


def test_health():
    respuesta = client.get("/health")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok"}


def test_se_puede_leer_la_config():
    respuesta = client.get("/api/config")

    assert respuesta.status_code == 200
    assert respuesta.json()["aliquotas"]["iva"]["valor_aplicado"] == 0.21


def test_no_se_puede_modificar_la_config():
    """La configuración es de solo lectura: nadie puede cambiar alícuotas por la API."""
    respuesta = client.put("/api/config", json={})

    assert respuesta.status_code == 405


def test_calcular_devuelve_los_tres_regimenes():
    respuesta = client.post(
        "/api/calcular",
        json={"precio_producto_usd": 1000, "costo_envio_usd": 200, "tipo_cambio_ars_usd": 1000},
    )

    assert respuesta.status_code == 200
    ids = {r["regimen_id"] for r in respuesta.json()["regímenes"]}
    assert ids == {"pequenos_envios", "courier_comercial", "regimen_general"}


def test_calcular_rechaza_un_precio_negativo():
    respuesta = client.post(
        "/api/calcular",
        json={"precio_producto_usd": -1, "costo_envio_usd": 200, "tipo_cambio_ars_usd": 1000},
    )

    assert respuesta.status_code == 422


def test_buscar_ncm_ignora_mayusculas():
    respuesta = client.get("/api/ncm", params={"q": "JUGUETES"})

    assert [n["ncm"] for n in respuesta.json()] == ["9503.00.00"]


def test_tipo_cambio_usa_el_oficial_y_despues_el_cache(simular_dolarapi):
    simular_dolarapi(httpx.Response(200, json=DOLARES))

    primera = client.get("/api/tipo-cambio").json()
    segunda = client.get("/api/tipo-cambio").json()

    assert (primera["valor"], primera["desde_cache"]) == (1500, False)
    assert (segunda["valor"], segunda["desde_cache"]) == (1500, True)


def test_tipo_cambio_usa_el_cache_vencido_si_dolarapi_falla(simular_dolarapi):
    cache = simular_dolarapi(httpx.Response(500))
    cache.write_text(json.dumps({"valor": 1400, "fecha": "2025-01-01", "guardado_en": 0}))

    respuesta = client.get("/api/tipo-cambio")

    assert respuesta.status_code == 200
    assert respuesta.json()["valor"] == 1400


def test_tipo_cambio_avisa_si_dolarapi_falla_y_no_hay_cache(simular_dolarapi):
    simular_dolarapi(httpx.Response(500))

    assert client.get("/api/tipo-cambio").status_code == 503
