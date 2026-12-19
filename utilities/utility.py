import os
from dotenv import load_dotenv

load_dotenv()

debug = "\033[36m"
reset = "\033[0m"

def log(text):
    if(os.getenv("DEBUG").lower() == "true"):
        print(f"   {debug}{text}{reset}")