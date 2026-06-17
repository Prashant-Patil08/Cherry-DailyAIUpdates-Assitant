import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
RESEND_API_KEY = os.getenv("RESEND_API_KEY")

# Email
EMAIL_TO = os.getenv("EMAIL_TO")
EMAIL_FROM = os.getenv("EMAIL_FROM", "Cherry AI <onboarding@resend.dev>")

# Model
GEMINI_MODEL = "gemini-3.1-flash-lite-preview"

# Fetch Limits
MAX_NEWS_PER_FEED = 6
MAX_RSS_FEEDS = 15
MAX_REPOS = 15
MAX_MODELS = 15
MAX_PAPERS = 12
MAX_FIRECRAWL_QUERIES = 6
MAX_TAVILY_QUERIES = 4

# Paths
DB_PATH = "database/cherry.db"
REPORTS_DIR = "reports"
LOGS_DIR = "logs"