# main.py
import time
import traceback
from imgmodels import run_imgmodels
from brooklynmgmt import run_brooklynmgmt
from chadwick import run_chadwick

def main():
    while True:
        try:
            print("Starting imgmodels scraping...")
            run_imgmodels()
            print("Imgmodels scraping completed. Waiting 60 seconds before next...")
            time.sleep(60)

            print("Starting brooklynmgmt scraping...")
            run_brooklynmgmt()
            print("Brooklynmgmt scraping completed.")
            time.sleep(60)
            print("Starting chadwick scraping...")
            run_chadwick()
            print("chadwick scraping completed. Waiting 60 seconds before next...")
            time.sleep(60)


            print("All scraping completed. Waiting 24 hours before next cycle.")
            time.sleep(86400)

        except Exception as e:
            print(f"Unexpected error in main loop: {e}")
            print(traceback.format_exc())
            print("Restarting in 5 minutes...")
            time.sleep(300)

if __name__ == "__main__":
    main()
