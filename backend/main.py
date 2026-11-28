import os
import time
import socket
import logging
from decimal import Decimal
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("loantrack-backend")

DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "loantrack")
DB_USER = os.getenv("DB_USER", "loantrack_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

db_pool: Optional[pool.ThreadedConnectionPool] = None


def init_db_pool_with_retry(max_retries: int = 10, base_delay: float = 2.0):
    global db_pool
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Attempting DB connection pool initialization (attempt {attempt}/{max_retries})...")
            db_pool = pool.ThreadedConnectionPool(
                minconn=1,
                maxconn=10,
                host=DB_HOST,
                port=DB_PORT,
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD,
            )
            conn = db_pool.getconn()
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
            db_pool.putconn(conn)
            logger.info("Database connection pool initialized successfully.")
            return
        except Exception as exc:
            wait_time = min(base_delay * (2 ** (attempt - 1)), 30)
            logger.warning(f"Database not ready yet ({exc}). Retrying in {wait_time:.1f}s...")
            time.sleep(wait_time)
    logger.error("Could not connect to database after maximum retries.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db_pool_with_retry()
    yield
    if db_pool:
        db_pool.closeall()
        logger.info("Database connection pool closed.")


app = FastAPI(title="LoanTrack API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class LoanCreate(BaseModel):
    borrower_name: str
    loan_amount: Decimal
    property_city: Optional[str] = None
    status: Optional[str] = "PENDING"


@app.get("/healthz")
def healthz():
    return {"status": "alive", "pod": socket.gethostname()}


@app.get("/readyz")
def readyz():
    if not db_pool:
        raise HTTPException(status_code=503, detail="Database pool not initialized")
    conn = None
    try:
        conn = db_pool.getconn()
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
        return {"status": "ready", "database": "reachable", "pod": socket.gethostname()}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Database unreachable: {exc}")
    finally:
        if conn:
            db_pool.putconn(conn)


@app.get("/loans")
def list_loans():
    if not db_pool:
        raise HTTPException(status_code=503, detail="Database unavailable")
    conn = None
    try:
        conn = db_pool.getconn()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, borrower_name, loan_amount, property_city, status, created_at FROM loans ORDER BY id DESC;")
            rows = cur.fetchall()
        return {"served_by_pod": socket.gethostname(), "loans": rows}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        if conn:
            db_pool.putconn(conn)


@app.post("/loans", status_code=201)
def create_loan(loan: LoanCreate):
    if not db_pool:
        raise HTTPException(status_code=503, detail="Database unavailable")
    conn = None
    try:
        conn = db_pool.getconn()
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO loans (borrower_name, loan_amount, property_city, status)
                VALUES (%s, %s, %s, %s)
                RETURNING id, borrower_name, loan_amount, property_city, status, created_at;
                """,
                (loan.borrower_name, loan.loan_amount, loan.property_city, loan.status or "PENDING"),
            )
            new_row = cur.fetchone()
            conn.commit()
        return {"served_by_pod": socket.gethostname(), "loan": new_row}
    except Exception as exc:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        if conn:
            db_pool.putconn(conn)
