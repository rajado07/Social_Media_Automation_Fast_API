import sys
import json
import os
import time
import logging
import subprocess
import traceback
import datetime
from appium import webdriver
from appium.webdriver.common.touch_action import TouchAction
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.mobileby import MobileBy
from selenium.common.exceptions import TimeoutException , WebDriverException

# Set up logging
log_dir = os.path.join(os.getcwd(), 'log')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'engagement_comment_instagram.log')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', filename=log_file, filemode='a')
logger = logging.getLogger()


def send_text_via_adb_shell(device_udid, text):
    subprocess.run(["adb", "-s", device_udid, "shell", "input", "text", text])


def scroll_and_click_text(target_element_text, driver):
    driver.implicitly_wait(10)
    element_found = False
    while not element_found:
        try:
            time.sleep(2)
            target_element = driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("{}")'.format(target_element_text))
            target_element.click()
            element_found = True
        except Exception:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiScrollable(new UiSelector().scrollable(true)).scrollIntoView(new UiSelector().textContains("{}"));'.format(target_element_text))

def main(data):
    try:
        # Parse the input JSON data
        input_data = json.loads(data)
        
        link = input_data["link"]
        device_info = input_data.get("device", {})
        task_id = input_data.get("id")  # Ambil task_id dari input data

        profile = input_data["profile_to_use"]
        comment_to_use = input_data.get("comment_to_use", [])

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

        max_retries = 2
        for _ in range(max_retries):
            logger.info(f"{device_name} - Memulai Comment Pada Instagram : {link}")
            driver = webdriver.Remote(f'http://127.0.0.1:{appium_port}/wd/hub', desired_caps)
            wait = WebDriverWait(driver, 30)

            subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home
            subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop","com.ss.android.ugc.trill"])

            wait.until(EC.element_to_be_clickable((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Fast Notepad")'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/fab'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).send_keys(link)
            wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Navigate up"]'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/text1'))).click()

            time.sleep(3)
            TouchAction(driver).tap(None, 89, 297, 1).perform()  # CLICK LINK URL
            time.sleep(10)

            subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(989), str(1455)])   # Like Reels

            wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Add comment")'))).click()
            wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Add a")'))).click()
            time.sleep(5)
            send_text_via_adb_shell(device_udid, comment_to_use)
            time.sleep(5)
            subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(994), str(1456)])   # Click Post Comment on Reels
            TouchAction(driver).tap(None, 1674, 2553, 1).perform()  # Click Post
            time.sleep(5)
            logger.info(f"{device_name} - Berhasil Post Komentar Instagram : {comment_to_use}")
            driver.quit()
            break

        # Create a response dictionary
        response = {
            "status": "success",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "engagement_comment_instagram", 
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": "Success",
        }

    except Exception as e:
        # Handle exceptions and create an error response
        response = {
            "status": "error",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "engagement_comment_instagram", 
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": f"{str(e)}\n{traceback.format_exc()}"
        }
    finally:
        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop","com.ss.android.ugc.trill"])
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "net.fast_notepad_notes_app.fastnotepad"])
        subprocess.run(["adb", "-s", device_udid, "shell","am", "force-stop", "com.termux"])
        try:
            driver.quit()
        except Exception:
            pass

        # Print the response as JSON
        print(json.dumps(response))

if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(sys.argv[1])
    else:
        print(json.dumps({"status": "error", "message": "No input data provided"}))
