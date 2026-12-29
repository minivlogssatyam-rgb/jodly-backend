import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("postgresql://neondb_owner:npg_Aerf53CXhHRO@ep-flat-grass-biu33a8u-pooler.c-5.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require", "postgresql://jodly:jodly@localhost/jodly")
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-me")
JWT_ALGORITHM = "HS256"
JWT_EXPIRES_HOURS = int(os.getenv("JWT_EXPIRES_HOURS", "720"))

AI_PROVIDER_URL = os.getenv("AI_PROVIDER_URL", "https://api.openai.com/v1/chat/completions")
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "gpt-4o-mini")

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "@SatyamJi")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Satyam_panditJi97087")
