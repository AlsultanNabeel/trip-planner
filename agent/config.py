# Set these to the LLM announced by the course team (any OpenAI-compatible API).
# The key comes from the LLM_API_KEY environment variable, never from this file.
BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "openai/gpt-4o-mini"
TIMEOUT_SECONDS = 30
MAX_STEPS = 8          # one step = one model call
RAIN_LIMIT = 60        # rain_chance at or above this: no outdoor activities
