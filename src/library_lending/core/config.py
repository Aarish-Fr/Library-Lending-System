import os
from dotenv import load_dotenv

load_dotenv()

db_url = os.getenv("DATABASE_URL")
jwt_secret_key = os.getenv("JWT_SECRET_KEY")
access_token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

if not db_url:
    raise RuntimeError("CRITICAL ERROR: DATABASE_URL environment variable is missing. Check your .env file.")

if not jwt_secret_key or len(jwt_secret_key) < 32:
    raise RuntimeError("CRITICAL ERROR: JWT_SECRET_KEY is missing or has less than 32 characters. check your .env file.")

class Settings:
    database_url                : str = db_url
    echo_sql                    : bool = os.getenv("ECHO_SQL", "False").lower() == "true"
    jwt_secret_key              : str = jwt_secret_key
    jwt_algorithm               : str = "HS256"
    access_token_expire_minutes : int = access_token_expire_minutes

settings = Settings()