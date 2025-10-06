from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from configs import *

class Scraping: 
    def __init__(self, url):
        self.url = url
        options = webdriver.ChromeOptions()
        options.add_argument('--ignore-certificate-errors')  
        options.add_argument('--allow-insecure-localhost')  
        options.add_argument('--ignore-ssl-errors=yes') 
        options.add_argument('--headless')
        options.add_argument('--start-maximized')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        self.driver = webdriver.Chrome(options=options)
        self.driver.set_page_load_timeout(60)
        self.driver.implicitly_wait(10)
        
        try:
            self.driver.get(self.url)
        except TimeoutException:
            print("Page load timeout, continuing with current content")

    def get_url(self, url):
        self.url = url
        try:
            self.driver.get(self.url)
            return True
        except Exception as e:
            print(f"Error loading URL: {e}")
            return False
    
    def type_selector(self, locator):
        locator = locator.strip()  

        if locator.startswith("/") or locator.startswith("("):
            return By.XPATH
        elif locator.startswith("#"):
            locator = locator[1:]
            return By.ID
        elif " " not in locator and "." not in locator and "#" not in locator and "[" not in locator:
            return By.CLASS_NAME
        else:
            return By.CSS_SELECTOR
    
    def insert_data(self, path, data):
        try: 
            by_type = self.type_selector(path)
            wait = WebDriverWait(self.driver, TIME_WAIT)
            input = wait.until(
                EC.presence_of_element_located((by_type, path))
            )
            input.clear()
            input.send_keys(data)
            return True
        except Exception as e:
            print(f'Error in insert_data: {e}')
            return False

    def click(self, locator, retries=3):
        for attempt in range(retries):
            try:
                by_type = self.type_selector(locator)
                wait = WebDriverWait(self.driver, TIME_WAIT)
                element = wait.until(EC.element_to_be_clickable((by_type, locator)))
                element.click()
                return True
            except StaleElementReferenceException:
                print(f"Stale element on attempt {attempt + 1}, retrying...")
                if attempt == retries - 1:
                    print(f"Failed to click after {retries} attempts: {locator}")
                    return False
                time.sleep(1)
            except Exception as e:
                print(f"Error in click: {e}")
                return False
    
    def double_click(self, path):
        try:
            wait = WebDriverWait(self.driver, TIME_WAIT)
            element = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, path))
            )
            actions = ActionChains(self.driver)
            actions.double_click(element).perform()
            return True
        except Exception as e:
            print(f'Error in double_click: {e}')
            return False
    
    def take_screenshot(self, path):
        try:
            self.driver.save_screenshot(path)
            return True
        except Exception as e:
            print(f'Error in take_screenshot: {e}')
            return False
    
    def close(self):
        try:
            self.driver.quit()
            return True
        except Exception as e:
            print(f'Error in close: {e}')
            return False
    
    def is_toast_visible(self, locator):
        try:
            by_type = self.type_selector(locator)
            toast = WebDriverWait(self.driver, TIME_WAIT).until(
                EC.visibility_of_element_located((by_type, locator))
            )
            return True, toast.text.strip()
        except:
            return False, None
        
    def is_logged_in(self):
        try: 
            WebDriverWait(self.driver, 10).until(lambda d: "/dashboard" in d.current_url)
            return "/dashboard" in self.driver.current_url
        except:
            return False
    
    def take_all_items(self, locator, retries=3):
        for attempt in range(retries):
            try:
                by_type = self.type_selector(locator)
                wait = WebDriverWait(self.driver, TIME_WAIT)
                wait.until(EC.presence_of_all_elements_located((by_type, locator)))
                items = self.driver.find_elements(by_type, locator)
                return items
            except StaleElementReferenceException:
                print(f"Stale elements on attempt {attempt + 1}, retrying...")
                if attempt == retries - 1:
                    print(f"Failed to get elements after {retries} attempts: {locator}")
                    return []
                time.sleep(1)
            except Exception as e:
                print(f"Error in take_all_items: {e}")
                return []
        return []