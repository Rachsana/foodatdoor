import mysql.connector
from mysql.connector import Error
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',  # Change this
    'database': 'food_delivery'
}


def get_db_connection():
    """
    Establishes and returns a database connection.
    
    Returns:
        connection: MySQL connection object or None if connection fails
    """
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            logger.info("Successfully connected to the database")
            return connection
    except Error as e:
        logger.error(f"Error connecting to database: {e}")
        return None


def execute_query(query, params=None, fetch=False):
    """
    Executes a SQL query with optional parameters.
    
    Args:
        query (str): SQL query to execute
        params (tuple): Parameters for the query
        fetch (bool): Whether to fetch results
        
    Returns:
        list/dict: Query results if fetch=True, else None
    """
    connection = get_db_connection()
    if not connection:
        return None
    
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch:
            result = cursor.fetchall()
            return result
        else:
            connection.commit()
            return {"affected_rows": cursor.rowcount}
            
    except Error as e:
        logger.error(f"Error executing query: {e}")
        connection.rollback()
        return None
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def insert_order(order_data):
    """
    Inserts a new order into the orders table.
    
    Args:
        order_data (dict): Dictionary containing order details
        
    Returns:
        int: Order ID if successful, None otherwise
    """
    query = """
        INSERT INTO orders (user_name, total_price, status, order_date)
        VALUES (%s, %s, %s, NOW())
    """
    params = (
        order_data.get('user_name'),
        order_data.get('total_price'),
        order_data.get('status', 'pending')
    )
    
    connection = get_db_connection()
    if not connection:
        return None
    
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        connection.commit()
        order_id = cursor.lastrowid
        logger.info(f"Order inserted successfully with ID: {order_id}")
        return order_id
    except Error as e:
        logger.error(f"Error inserting order: {e}")
        connection.rollback()
        return None
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def insert_order_items(order_id, items):
    """
    Inserts multiple order items for a given order.
    
    Args:
        order_id (int): Order ID
        items (list): List of dictionaries containing item details
        
    Returns:
        bool: True if successful, False otherwise
    """
    query = """
        INSERT INTO order_items (order_id, food_item, quantity, price)
        VALUES (%s, %s, %s, %s)
    """
    
    connection = get_db_connection()
    if not connection:
        return False
    
    cursor = None
    try:
        cursor = connection.cursor()
        for item in items:
            params = (
                order_id,
                item.get('food_item'),
                item.get('quantity'),
                item.get('price')
            )
            cursor.execute(query, params)
        
        connection.commit()
        logger.info(f"Inserted {len(items)} items for order {order_id}")
        return True
    except Error as e:
        logger.error(f"Error inserting order items: {e}")
        connection.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def get_order_status(order_id):
    """
    Retrieves the status of an order.
    
    Args:
        order_id (int): Order ID
        
    Returns:
        str: Order status or None if not found
    """
    query = "SELECT status FROM orders WHERE order_id = %s"
    result = execute_query(query, (order_id,), fetch=True)
    
    if result and len(result) > 0:
        return result[0]['status']
    return None


def get_order_details(order_id):
    """
    Retrieves complete order details including items.
    
    Args:
        order_id (int): Order ID
        
    Returns:
        dict: Order details with items
    """
    order_query = """
        SELECT order_id, user_name, total_price, status, order_date
        FROM orders WHERE order_id = %s
    """
    items_query = """
        SELECT food_item, quantity, price
        FROM order_items WHERE order_id = %s
    """
    
    order = execute_query(order_query, (order_id,), fetch=True)
    items = execute_query(items_query, (order_id,), fetch=True)
    
    if order and len(order) > 0:
        order_details = order[0]
        order_details['items'] = items if items else []
        return order_details
    return None


def get_menu_items():
    """
    Retrieves all available menu items.
    
    Returns:
        list: List of menu items
    """
    query = "SELECT item_name, price, category FROM menu_items WHERE available = 1"
    return execute_query(query, fetch=True)


def get_item_price(item_name):
    """
    Gets the price of a specific menu item.
    
    Args:
        item_name (str): Name of the food item
        
    Returns:
        float: Price of the item or None if not found
    """
    query = "SELECT price FROM menu_items WHERE item_name = %s AND available = 1"
    result = execute_query(query, (item_name,), fetch=True)
    
    if result and len(result) > 0:
        return float(result[0]['price'])
    return None


def update_order_status(order_id, status):
    """
    Updates the status of an order.
    
    Args:
        order_id (int): Order ID
        status (str): New status
        
    Returns:
        bool: True if successful, False otherwise
    """
    query = "UPDATE orders SET status = %s WHERE order_id = %s"
    result = execute_query(query, (status, order_id))
    
    return result is not None and result.get('affected_rows', 0) > 0