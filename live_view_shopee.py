import sys
import json
import time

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


def main(data):
    try:
        # Parse the input JSON data
        input_data = json.loads(data)
        
        raw_links = input_data["links"]
        links = raw_links.split(',')  # Memisahkan links dengan koma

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
            "newCommandTimeout": 3600
        }
        
        like = 0
        for link in links:

            driver = webdriver.Remote(f"http://localhost:{appium_port}/wd/hub", desired_caps)
            wait = WebDriverWait(driver, 30)

            subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "3"])  # Home

            # BUKA LINK GOOGLE DRIVE VIA FASTNOTEPAD
            wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Fast Notepad")'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/fab'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).send_keys(link)
            wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Navigate up"]'))).click()
            wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/text1'))).click()

            time.sleep(3)
            TouchAction(driver).tap(None, 89, 297, 1).perform()  # CLICK LINK URL
            time.sleep(10)

            wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Posting")'))) 

            live = False
            try:
                wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("LIVE")'))).click()
                live = True
            except TimeoutException:
                pass
                
            time.sleep(10)
            
            if live:
                for i in range(1):
                    try:
                        for b in range(1):
                            TouchAction(driver).tap(None, 987, 2268, 1).perform()  # Tap Like 
                            like += 1 
                            time.sleep(1.5)
                    except NoSuchElementException:
                        live = False
                        pass

            driver.quit()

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
    finally:
        # Ensure the driver is quit properly if it was created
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
