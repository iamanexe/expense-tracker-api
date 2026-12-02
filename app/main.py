from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import analytics, auth, budgets, categories, transactions
from app.core.config import settings

app = FastAPI(title="Expense Tracker API", version="1.0.0",
              description="Personal finance API for expenses, income, budgets, and analytics.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
                   allow_methods=["GET", "POST", "PUT", "DELETE"], allow_headers=["Authorization", "Content-Type"])
api = "/api/v1"
app.include_router(auth.router, prefix=api)
app.include_router(categories.router, prefix=api)
app.include_router(transactions.router, prefix=api)
app.include_router(budgets.router, prefix=api)
app.include_router(analytics.router, prefix=api)


@app.exception_handler(SQLAlchemyError)
async def database_error_handler(request: Request, exc: SQLAlchemyError):
    return JSONResponse(status_code=500, content={"detail": "A database error occurred"})


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}

