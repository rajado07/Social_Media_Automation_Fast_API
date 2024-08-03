import sys
import json
import time
import random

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



def tap_tap_likes(device_udid, like_count, start=1, x_range=(500, 700), y_range=(500, 800), delay_range=(0.1, 0.3)):
    # logger.info(f"{deviceUdid} - Melakukan Tap Tap Likes Sebanyak :{like_count}")
    for i in range(start, like_count):
        x = random.randint(*x_range)
        y = random.randint(*y_range)
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(x), str(y)])
        delay = random.uniform(*delay_range)
        time.sleep(delay)

def perform_shares(driver,device_name,wait, start=1, end=3, share_button_coords=(994, 2266), delay=2):
    # logger.info(f"{deviceName} - Melakukan Share")
    for i in range(start, end):
        TouchAction(driver).tap(None, *share_button_coords, 1).perform()
        wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Copy link")'))).click()
        time.sleep(delay)

def main(data):
    try:
        # Parse the input JSON data
        input_data = json.loads(data)
        
        links = input_data["links"]
        like_speed = input_data["like_speed"]
        like_count = input_data["like_count"]
        device_info = input_data.get("device", {})
        task_id = input_data.get("id")  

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

        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop","com.ss.android.ugc.trill"])  # Memastikan Close App Tiktok
 
        # BUKA LINK GOOGLE DRIVE VIA FASTNOTEPAD
        wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Fast Notepad")'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/fab'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).send_keys(links)
        wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Navigate up"]'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/text1'))).click()

        time.sleep(3)
        TouchAction(driver).tap(None, 89, 297,1).perform()  # CLICK LINK URL
        time.sleep(10)

        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("allow")').click()
        except NoSuchElementException:
            pass
        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Not now")').click()
        except NoSuchElementException:
            pass
        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Follow your friends")').click()
            TouchAction(driver).tap(None, 560, 300, 1).perform()
        except NoSuchElementException:
            pass

        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Verify to continue")')
            time.sleep(3)
            TouchAction(driver).tap(None, 917, 824, 1).perform()
            time.sleep(5)

            try:
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Verify to continue")')
                time.sleep(3)
                TouchAction(driver).tap(None, 917, 824, 1).perform()
            except NoSuchElementException:
                pass

        except NoSuchElementException:
            pass

        # wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Shop")'))) # MEMASTIKAN BERADA D HALAMAN LIVE

        start_like = time.time()
        target_time = start_like + (like_speed * 60)  # 30 menit * 60 detik

        while time.time() < target_time:

            try:
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Verify to continue")')
                time.sleep(3)
                TouchAction(driver).tap(None, 917, 824, 1).perform()
                time.sleep(5)

                try:
                    driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Verify to continue")')
                    time.sleep(3)
                    TouchAction(driver).tap(None, 917, 824, 1).perform()
                except NoSuchElementException:
                    pass

            except NoSuchElementException:
                pass
            
            tap_tap_likes(device_udid, like_count)
            time.sleep(5)

        subprocess.run(["adb", "-s", device_udid, "shell", "am","force-stop", "com.ss.android.ugc.trill"])
        subprocess.run(["adb", "-s", device_udid, "shell", "am","force-stop", "net.fast_notepad_notes_app.fastnotepad"])
        driver.quit()
        
        # Create a response dictionary
        response = {
            "status": "success",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "live_view_tiktok", 
            "like_count": like_count, 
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
            "task_type": "live_view_tiktok", 
            "like_count": like_count, 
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
