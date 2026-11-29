from fastapi import FastAPI
from app.api.v1.auth import router as auth_router
app=FastAPI(title="Chotu API")

app.include_router(
    router=auth_router,
    prefix="/api/v1"
)

@app.get("/")
def home():
    return {"message":"Chotu API is running"}