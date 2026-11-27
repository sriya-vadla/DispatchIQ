
from fastapi import FastAPI
from sqlalchemy import text
from apps.routes.customer import router as customer_router
from apps.database import engine
from apps.routes.product import router as product_router
from apps.routes.auth import router as auth_router
from fastapi.middleware.cors import CORSMiddleware
from apps.routes.order import router as order_router
from apps.routes.shipment import router as shipment_router
from apps.routes.courier import router as courier_router
from apps.routes.region import router as region_router

app = FastAPI(
    title="DispatchIQ API",
    description="Backend API for the DispatchIQ Dispatch Management System",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(customer_router)
app.include_router(product_router)
app.include_router(auth_router)
app.include_router(order_router)
app.include_router(shipment_router)
app.include_router(courier_router)
app.include_router(region_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to DispatchIQ API",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "Healthy",
        "service": "DispatchIQ Backend"
    }


@app.get("/health/db")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "Connected",
            "database": "PostgreSQL",
            "message": "Database connection successful"
        }

    except Exception as error:
        return {
            "status": "Error",
            "message": str(error)
        }
