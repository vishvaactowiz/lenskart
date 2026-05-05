import mysql.connector
import json


# -------------------------------
# DATABASE CONFIG
# -------------------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "actowiz",
    "database": "lenskart_db"
}


# -------------------------------
# CONNECTION
# -------------------------------
def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# -------------------------------
# CREATE DATABASE
# -------------------------------
def create_database():
    conn = mysql.connector.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"]
    )

    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS lenskart_db")
    conn.close()


# -------------------------------
# CREATE TABLE
# -------------------------------
def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_id VARCHAR(255),
            name TEXT,
            modelname TEXT,
            brandname TEXT,
            prices LONGTEXT,
            specifications LONGTEXT,
            features LONGTEXT,
            images LONGTEXT,
            videos LONGTEXT,
            review LONGTEXT,
            stores LONGTEXT,
            similar_products LONGTEXT,
            delivery LONGTEXT
        )
    """)

    conn.commit()
    conn.close()


# -------------------------------
# INSERT PRODUCT
# -------------------------------
def insert_product(data):
    conn = get_connection()
    cursor = conn.cursor()

    sql = """
        INSERT INTO products (
            product_id, name, modelname, brandname,
            prices, specifications, features,
            images, videos, review,
            stores, similar_products, delivery
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        data.get("productId"),
        data.get("name"),
        data.get("modelname"),
        data.get("brandname"),

        json.dumps(data.get("prices", {}), ensure_ascii=False),
        json.dumps(data.get("specifictions", []), ensure_ascii=False),
        json.dumps(data.get("features", []), ensure_ascii=False),

        json.dumps(data.get("images", []), ensure_ascii=False),
        json.dumps(data.get("videos", []), ensure_ascii=False),
        json.dumps(data.get("review", {}), ensure_ascii=False),

        json.dumps(data.get("stores", []), ensure_ascii=False),
        json.dumps(data.get("similar_products", []), ensure_ascii=False),
        json.dumps(data.get("delivery", {}), ensure_ascii=False),
    )

    cursor.execute(sql, values)

    conn.commit()
    conn.close()