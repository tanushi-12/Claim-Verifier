import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

MODEL = "openai/gpt-oss-120b"
FALLBACK_MODEL = "openai/gpt-oss-20b"
CHEAP_MODEL = "openai/gpt-oss-20b"
USE_CHEAP_FOR_AUX = True

REASONING_EFFORT_MAIN = "medium"       # "low" | "medium" | "high" for gpt-oss; None = model default
REASONING_EFFORT_AUX = "low"           # planner / sufficiency check: speed matters more

LLM_TIMEOUT_S = 30
LLM_MAX_RETRIES = 2
SEARCH_TIMEOUT_S = 20
SEARCH_ATTEMPTS = 3

DB_PATH = "cache.db"
CACHE_TTL_DAYS = 7

MAX_INPUT_CHARS = 6000
MAX_CLAIMS = 8
MAX_EVIDENCE = 5
CONFIDENCE_THRESHOLD = 0.6

USE_TRUSTED_DOMAINS = True
TRUSTED_DOMAINS = [
    "wikipedia.org", "britannica.com", "reuters.com", "bbc.com",
    "apnews.com", "who.int", "nasa.gov", "nih.gov", "cdc.gov",
    "nationalgeographic.com", "nature.com",
]
MIN_TRUSTED_RESULTS = 2

USE_AGENTS = True
USE_PLANNER = True
USE_RESEARCHER_LOOP = True
USE_CRITIC = True
CRITIC_REVIEW_ALL = True               # False = only review "supported" or low-confidence verdicts
MAX_RESEARCH_ROUNDS = 2
CRITIC_MAX_CONFIDENCE = 0.85