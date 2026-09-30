from fastapi import FastAPI
from sqlalchemy import text
from app.database import engine
app=FastAPI(
    title="Chotu",
    description="voic first shop management backend",
    version="0.1"
)
@app.get("/home")
def home():
    return{
        "message":"chotu backend is running"
    }

@app.get("/db_test")
def db_test():
    with engine.connect() as connection:
        result=connection.execute(text("SELECT 1"))
        return {
            "database":result.scalar()
        }