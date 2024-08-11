import sys
import json
import time
import subprocess
import traceback
import random
import logging
import os
import helper
from appium import webdriver
from appium.webdriver.common.touch_action import TouchAction
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.mobileby import MobileBy

# Set up logging
log_dir = os.path.join(os.getcwd(), 'log')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'engagement_view_home_tiktok.log')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', filename=log_file, filemode='a')
logger = logging.getLogger()

def main(data):
    views = 0
    try:
        # Parse the input JSON data
        input_data = json.loads(data)
        logger.info('Input data parsed')

        # Split usernames by comma and select one randomly
        usernames = input_data["usernames"].split(',')
        selected_username = random.choice(usernames).strip()
        logger.info(f'Selected username: {selected_username}')

        device_info = input_data.get("device", {})
        task_id = input_data.get("id")  # Ambil task_id dari input data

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
            "newCommandTimeout": 300
        }

        driver = webdriver.Remote(f'http://127.0.0.1:{appium_port}/wd/hub', desired_caps)
        wait = WebDriverWait(driver, 30)

        # Navigating through the app
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/fab'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).send_keys(selected_username)
        wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Navigate up"]'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/text1'))).click()
        logger.info('Navigated and clicked through the app')

        time.sleep(3)
        TouchAction(driver).tap(None, 89, 297, 1).perform()  # CLICK LINK URL
        time.sleep(10)

        # Handling popups
        try:
            wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Verify to continue")')))
            time.sleep(3)
            TouchAction(driver).tap(None, 917, 824, 1).perform()
            logger.info('Verified to continue')
        except TimeoutException:
            logger.warning('Verification step timed out')

        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("allow")').click()
            logger.info('Clicked "allow" button')
        except NoSuchElementException:
            logger.warning('No "allow" button found')

        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Follow your friends")').click()
            TouchAction(driver).tap(None, 560, 300, 1).perform()
            logger.info('Clicked "Follow your friends" button and performed tap action')
        except NoSuchElementException:
            logger.warning('No "Follow your friends" button found')

        wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.GridView/android.widget.FrameLayout[1]'))).click()
        logger.info('Clicked on the first video')
        time.sleep(10)

        num_iterations = random.choice([5, 10, 15])
        views = 0
       
        for _ in range(num_iterations):
            wait.until(EC.presence_of_element_located((MobileBy.XPATH, '//android.widget.ImageView[@content-desc="Like"]')))
            views += 1
            logger.info(f'View count increased to {views}')
            # SLIDE KE ATAS
            start_x = 400
            start_y = 1300
            end_x = 400
            end_y = 400

            driver.swipe(start_x, start_y, end_x, end_y, duration=400)
            logger.info('Swiped up')
            time.sleep(10)

            status = helper.check_task_status("EngagementView", task_id)
            if status == 4:
                logger.info('Task status is 4, breaking the loop')
                break

        for _ in range(num_iterations):
            wait.until(EC.presence_of_element_located((MobileBy.XPATH, '//android.widget.ImageView[@content-desc="Like"]')))
            views += 1
            logger.info(f'View count increased to {views}')
            # SLIDE KE BAWAH
            start_x = 400
            start_y = 400
            end_x = 400
            end_y = 1300

            driver.swipe(start_x, start_y, end_x, end_y, duration=400)
            logger.info('Swiped down')
            time.sleep(10)

            status = helper.check_task_status("EngagementView", task_id)
            if status == 4:
                logger.info('Task status is 4, breaking the loop')
                break

        driver.quit()
        logger.info('Driver quit successfully')

        # Create a response dictionary
        response = {
            "status": "success",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "engagement_view_home_tiktok", 
            "views_count": views, 
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": "Success",
        }

    except Exception as e:
        response = {
            "status": "error",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "engagement_view_home_tiktok", 
            "views_count": views, 
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": f"{str(e)}\n{traceback.format_exc()}"
        }
    finally:
        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop","com.ss.android.ugc.trill"])
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "net.fast_notepad_notes_app.fastnotepad"])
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
        error_response = {"status": "error", "message": "No input data provided"}
        print(json.dumps(error_response))
