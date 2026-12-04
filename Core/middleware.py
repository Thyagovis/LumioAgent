from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from Core.config import Settings, settings


def register_middlewares(app: FastAPI, app_settings: Settings = settings) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origins,
        allow_credentials=app_settings.cors_allow_credentials,
        allow_methods=app_settings.cors_allow_methods,
        allow_headers=app_settings.cors_allow_headers,
    )
