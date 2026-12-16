"""Small HTTP helper shared by the tools. Owner: Nabeel."""
import os

import requests
from dotenv import load_dotenv

load_dotenv()

TIMEOUT_S = 10


def env(name: str) -> str:
    """Returns an environment variable (from .env too), or an empty string."""
    return os.getenv(name, "").strip()


def get_json(url: str, params: dict):
    """GETs a JSON API. Returns (data, None) on success or (None, short error) on failure. Never raises."""
    try:
        resp = requests.get(url, params=params, timeout=TIMEOUT_S)
    except requests.RequestException:
        return None, "the service could not be reached"
    if resp.status_code in (401, 403):
        return None, "the API key was refused"
    if resp.status_code != 200:
        return None, f"the service answered with status {resp.status_code}"
    try:
        return resp.json(), None
    except ValueError:
        return None, "the service sent an unreadable answer"
