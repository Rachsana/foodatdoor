from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging
from food_delivery.database import get_db_connection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Food Delivery Backend API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Food Delivery API is running successfully"}

@app.get("/db-test")
def db_test():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        cursor.close()
        conn.close()
        return {"tables": tables}
    except Exception as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail="Database connection failed")

@app.get("/menu")
def get_menu_items():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM menu_items;")
        items = cursor.fetchall()
        cursor.close()
        conn.close()
        return items
    except Exception as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch menu items")

@app.get("/orders")
def get_orders():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM orders;")
        orders = cursor.fetchall()
        cursor.close()
        conn.close()
        return orders
    except Exception as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch orders")

@app.get("/order-items")
def get_order_items():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM order_items;")
        items = cursor.fetchall()
        cursor.close()
        conn.close()
        return items
    except Exception as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch order items")

@app.get("/order-summary")
def get_order_summary():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM order_summary;")
        summary = cursor.fetchall()
        cursor.close()
        conn.close()
        return summary
    except Exception as e:
        logger.error(str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch order summary")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
