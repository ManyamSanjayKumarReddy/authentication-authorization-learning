from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import TORTOISE_ORM
from app.routes import auth, users
from tortoise.contrib.fastapi import register_tortoise
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Auth Learn",
    description="Learning auth using fastapi and tortoise orm",
    version="1.0.0",
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/users", tags=["Users"])

@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "message": "API is up and running"}

register_tortoise(
    app,
    config = TORTOISE_ORM,
    generate_schemas=False,
    add_exception_handlers=True,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"]
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)