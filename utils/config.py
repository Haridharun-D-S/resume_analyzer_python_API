import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    app_key = os.getenv("APP_NAME")
    skills = os.getenv("REQUIRED_SKILLS")
    skills = skills.split(",")
    locations = os.getenv("AVAILABLE_LOCATIONS")
    locations = locations.split(",")
    hobbies = os.getenv("HOBBIES")
    hobbies = hobbies.split(",")