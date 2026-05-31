"""Inicializacion condicional del tracer de Datadog APM.

Solo se activa cuando la variable de entorno DD_API_KEY esta definida.
Si no esta, el SDK queda apagado y el servicio funciona igual que antes.
Importar este modulo ANTES de instanciar FastAPI en app.py.
"""

import os
from loguru import logger


def init_datadog_tracer() -> None:
    # Opt-in: solo arranca si hay API key configurada
    if not os.getenv("DD_API_KEY"):
        logger.info("Datadog APM disabled (DD_API_KEY not set)")
        return

    # Importacion diferida para que el modulo cargue aun sin el paquete instalado
    from ddtrace import config, patch_all

    config.service = os.getenv("DD_SERVICE", "service-catalog")
    config.env = os.getenv("DD_ENV", "production")
    config.version = os.getenv("DD_VERSION", "1.0.0")

    # Instrumenta automaticamente FastAPI, requests, psycopg2, etc.
    patch_all()

    logger.info(
        "Datadog APM enabled (service={}, env={}, version={})".format(
            config.service, config.env, config.version
        )
    )


init_datadog_tracer()
