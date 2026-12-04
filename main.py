from fastapi import FastAPI
from Core.middleware import register_middlewares
from Worker.Controller import router

app = FastAPI()
register_middlewares(app)
app.include_router(router)