from dotenv import load_dotenv
import os

load_dotenv()

DIFY_BASE_URL = os.getenv("DIFY_BASE_URL", "https://api.dify.ai/v1")
PROFILE_AGENT_KEY = os.getenv("PROFILE_AGENT_KEY", "")
RESOURCE_AGENT_KEY = os.getenv("RESOURCE_AGENT_KEY", "")
PLANNER_AGENT_KEY = os.getenv("PLANNER_AGENT_KEY", "")
RECOMMEND_AGENT_KEY = os.getenv("RECOMMEND_AGENT_KEY", "")
TUTOR_AGENT_KEY = os.getenv("TUTOR_AGENT_KEY", "")
ASSESSMENT_AGENT_KEY = os.getenv("ASSESSMENT_AGENT_KEY", "")
