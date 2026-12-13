from fastapi import FastAPI
from app.api.v1.auth import router as auth_router
from app.api.v1.shop import router as shop_router
from app.api.v1.product import router as product_router
from app.api.v1.inventory import router as inventory_router
from app.api.v1.sales import router as sales_router
app=FastAPI(title="Chotu API")

app.include_router(
    router=auth_router,
    prefix="/api/v1"
)
app.include_router(
    router=shop_router,
    prefix="/api/v1"
    
)
app.include_router(
    router=product_router,
    prefix="/api/v1"
)
app.include_router(
    router=inventory_router,
    prefix="/api/v1"
)

app.include_router(
    router=sales_router,
    prefix="/api/v1"
)

@app.get("/")
def home():
    return {"message":"Chotu API is running"}