from fastapi import FastAPI
from Core.exception_handlers import register_exception_handlers
from Core.middleware import register_middlewares
from Worker.Controller import router

app = FastAPI()
register_middlewares(app)
register_exception_handlers(app)
app.include_router(router)


@app.get("/health", tags=["Health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}