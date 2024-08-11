import sys
import json
import time
import subprocess
import traceback
import helper
import os
from appium import webdriver
from appium.webdriver.common.touch_action import TouchAction
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.mobileby import MobileBy
import logging

# Set up logging
log_dir = os.path.join(os.getcwd(), 'log')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'live_view_shopee.log')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', filename=log_file, filemode='a')
logger = logging.getLogger()

def main(data):
    try:
        # Parse the input JSON data
        input_data = json.loads(data)
        logger.info('Input data parsed')

        raw_links = input_data["links"]
        links = raw_links.split(',')  # Memisahkan links dengan koma
        # logger.info(f'Links to process: {links}')

        device_info = input_data.get("device", {})
        task_id = input_data.get("id")  # Ambil task_id dari input data
        # logger.info(f'Device info: {device_info}, Task ID: {task_id}')

        # Extract necessary details from the device_info
        device_name = device_info.get("name")
        device_udid = device_info.get("serial_number")
        system_port = device_info.get("system_port")
        appium_port = device_info.get("server_port")

        desired_caps = {
            "platformName": "Android",
            "deviceName": device_name,
            "udid": device_udid,
            "appPackage": "net.fast_notepad_notes_app.fastnotepad",
            "appActivity": "net.fast_notepad_notes_app.fastnotepad.MainActivity",
            "systemPort": system_port,
            "newCommandTimeout": 3600
        }
        
        like = 0
        for link in links:
            logger.info(f'Starting process for link: {link}')
            driver = webdriver.Remote(f"http://localhost:{appium_port}/wd/hub", desired_caps)
            wait = WebDriverWait(driver, 30)

            subprocess.run(["adb", "-s", device_udid, "shell", "am","force-stop", "com.shopee.id"])  # Close Shopee

            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/fab'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).send_keys(link)
            logger.info('Entered link into Fast Notepad')

            wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Navigate up"]'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/text1'))).click()

            time.sleep(3)
            TouchAction(driver).tap(None, 89, 297, 1).perform()  # CLICK LINK URL
            logger.info('Clicked on the link URL')
            time.sleep(10)

            try:
                wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Live")'))).click()
                logger.info('Live element clicked')

                wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("LIVE")'))).click()
                logger.info('LIVE element found and clicked')
                live = True
            except TimeoutException:
                logger.warning('LIVE element not found')
                live = False

            if live:
                element_found = False
                for _ in range(2):  # Looping sebanyak 10 kali
                    for _ in range(100):  # Tap Like sebanyak 10 kali
                        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", "950", "2189"])  # Tap Like 
                        like += 1 
                        logger.info(f'Tap Like performed, total likes: {like}')
                        time.sleep(0.3)
                    try:
                        wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Beri Komentar")')))
                        logger.info('Element with text "Beri Komentar" found')
                        element_found = True
                    except TimeoutException:
                        logger.warning('Element with text "Beri Komentar" not found')

                if not element_found:
                    logger.info('Element with text "Beri Komentar" not found after 20 iterations, exiting.')
                    break
                
            status = helper.check_task_status("LiveView", task_id)
            if status == 4:
                logger.info('Task status is 4, breaking the loop')
                break
                
            driver.quit()
            logger.info(f'Finished processing link: {link}')

        # Create a response dictionary
        response = {
            "status": "success",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "live_view_shopee", 
            "like_count": like, 
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": "Success",
        }
        logger.info('Task completed successfully')

    except Exception as e:
        # Handle exceptions and create an error response
        response = {
            "status": "error",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "live_view_shopee", 
            "like_count": like, 
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": f"{str(e)}\n{traceback.format_exc()}"
        }
        logger.error(f'Error occurred: {response["message"]}')
    finally:
        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home
        subprocess.run(["adb", "-s", device_udid, "shell","am", "force-stop", "net.fast_notepad_notes_app.fastnotepad"])  # Close FastNotepad
        subprocess.run(["adb", "-s", device_udid, "shell", "am","force-stop", "com.shopee.id"])  # Close Shopee
        try:
            driver.quit()
        except Exception:
            pass
        print(json.dumps(response))
        logger.info('Response sent')

if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(sys.argv[1])
    else:
        response = {"status": "error", "message": "No input data provided"}
        print(json.dumps(response))
        logger.error('No input data provided')
