from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import requests
import base64

# click and double click - hold and move mouse - drag and drop - ctrl + ...
from time import sleep
# from dotenv import load_dotenv
import os
import traceback
import logging
import os
import time
from urllib.parse import quote


# load_dotenv()
TIME_WAIT=15

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "app.log")

logger = logging.getLogger("MyApp")
logger.setLevel(logging.DEBUG)  

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)-s | %(funcName)s:%(lineno)d | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
console_handler.setLevel(logging.INFO)  
logger.addHandler(console_handler)

file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
file_handler.setFormatter(formatter)
file_handler.setLevel(logging.DEBUG)  
logger.addHandler(file_handler)

