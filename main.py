from fastapi import FastAPI
from app.database import engine, Base
from app.routers import operators, sources, contacts, leads, statistics

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mini-CRM Lead Distribution",
    description="Система распределения лидов между операторами по источникам",
    version="1.0.0"
)

# Include routers
app.include_router(operators.router, prefix="/api/operators", tags=["operators"])
app.include_router(sources.router, prefix="/api/sources", tags=["sources"])
app.include_router(contacts.router, prefix="/api/contacts", tags=["contacts"])
app.include_router(leads.router, prefix="/api/leads", tags=["leads"])
app.include_router(statistics.router, prefix="/api/statistics", tags=["statistics"])


@app.get("/")
async def root():
    return {"message": "Mini-CRM Lead Distribution API"}

