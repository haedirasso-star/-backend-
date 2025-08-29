from dotenv import load_dotenv
import os

# تحميل ملف .env
load_dotenv()

# جلب القيم
db_user = os.getenv("DB_USER")
db_pass = os.getenv("DB_PASS")
db_host = os.getenv("DB_HOST")
db_name = os.getenv("DB_NAME")
database_url = os.getenv("DATABASE_URL")

print("✅ DB_USER:", db_user)
print("✅ DB_PASS:", db_pass)
print("✅ DB_HOST:", db_host)
print("✅ DB_NAME:", db_name)
print("✅ DATABASE_URL:", database_url)
