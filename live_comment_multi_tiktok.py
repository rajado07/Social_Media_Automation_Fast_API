import sys
import json
import time
import subprocess
import traceback
import logging
import os
from appium import webdriver
from appium.webdriver.common.touch_action import TouchAction
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.mobileby import MobileBy
from selenium.common.exceptions import NoSuchElementException

# Set up logging
log_dir = os.path.join(os.getcwd(), 'log')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'live_comment_multi_tiktok.log')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', filename=log_file, filemode='a')
logger = logging.getLogger()

def scroll_and_click_text(target_element_text,  driver, device_name):
    element_found = False
    while not element_found:
        try:
            time.sleep(2)
            target_element = driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("{}")'.format(target_element_text))
            target_element.click()
            element_found = True
        except Exception as e:
            print(f"{device_name} - Element not found, scrolling...")
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiScrollable(new UiSelector().scrollable(true)).scrollIntoView(new UiSelector().textContains("{}"));'.format(target_element_text))

def main(data):
    try:
        input_data = json.loads(data)
        logger.info('Input data parsed')

        link = input_data["link"]
        delay = input_data["delay"]
        profile = input_data["profile_to_use"]
        comment_to_use = input_data.get("comment_to_use", [])
    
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

        logger.info(f'Device Name :  {device_name} ,Link: {link}, Delay: {delay}, Comment To Use: {comment_to_use} , Profile : {profile}')

        driver = webdriver.Remote(f'http://127.0.0.1:{appium_port}/wd/hub', desired_caps)
        wait = WebDriverWait(driver, 30)

        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop","com.ss.android.ugc.trill"])

        # PILIH PROFILE
        wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("XBackup")'))).click()
        wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Tambah Slot")'))).click()
        time.sleep(5)
        scroll_and_click_text(profile, driver, device_name)
        time.sleep(5)

        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home

        # XONTLO
        wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("XONTLO")'))).click()
        time.sleep(5)
        try:
            driver.find_element(MobileBy.XPATH, '//android.widget.Button[@text="OK"]').click()
        except NoSuchElementException:
            pass
        time.sleep(5)
        TouchAction(driver).tap(None, 955, 1964, 1).perform()  # RANDOM XONTLO
        time.sleep(5)
        TouchAction(driver).tap(None, 955, 1777, 1).perform()  # FAST REBOOT

        time.sleep(5)
        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home

        wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Fast Notepad")'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/fab'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).send_keys(link)
        wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Navigate up"]'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/text1'))).click()
        logger.info('Navigated and clicked through the app')

        time.sleep(3)
        TouchAction(driver).tap(None, 89, 297, 1).perform()  # CLICK LINK URL
        time.sleep(10)

        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("allow")').click()
            logger.info('Clicked "allow" button')
        except NoSuchElementException:
            logger.warning('No "allow" button found')
            pass
        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Not now")').click()
            logger.info('Clicked "Not now" button')
        except NoSuchElementException:
            logger.warning('No "Not now" button found')
            pass
        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Follow your friends")').click()
            TouchAction(driver).tap(None, 560, 300, 1).perform()
            logger.info('Clicked "Follow your friends" button and performed tap action')
        except NoSuchElementException:
            logger.warning('No "Follow your friends" button found')
            pass
        
        live_status = 'online'
        text_comment_ditemukan = True
        comment_coordinates = (524, 2277)  # Default coordinates

        try:
            comment_element = driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Add")')
            logger.info('Found "Add" element')
        except NoSuchElementException:
            try:
                comment_element = driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Comment")')
                logger.info('Found "Comment" element')
            except NoSuchElementException:
                live_status = 'offline'
                text_comment_ditemukan = False
                logger.warning('No "Add" or "Comment" element found')
                comment_element = None

        if comment_element:
            comment_location = comment_element.location
            comment_size = comment_element.size
            comment_coordinates = (comment_location['x'] + comment_size['width'] // 2,
                                   comment_location['y'] + comment_size['height'] // 2)
        for comment in comment_to_use:
            if text_comment_ditemukan:
                # Tap on the location of the "Add" or "Comment" element
                subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(comment_coordinates[0]), str(comment_coordinates[1])])
                time.sleep(1)
                element = driver.find_element(MobileBy.CLASS_NAME, 'android.widget.EditText')
                element.set_text(comment.strip())  # Menghapus spasi di awal dan akhir komentar
                logger.info(f'Entered comment: {comment.strip()}')

                time.sleep(1)

                subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "66"])
                time.sleep(int(delay))

        driver.quit()
        logger.info('Stopped the app and quit the driver')

        # Create a response dictionary
        response = {
            "status": "success",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  # Tambahkan task_id ke dalam respons
            "task_type": "live_comment_multi_tiktok",  # Tambahkan task_type ke dalam respons
            "live_status" : live_status,
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": "Success",
        }
    except Exception as e:
        # Handle exceptions and create an error response
        response = {
            "status": "error",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  # Tambahkan task_id ke dalam respons
            "task_type": "live_comment_multi_tiktok",  # Tambahkan task_type ke dalam respons
            "live_status" : live_status,
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": f"{str(e)}\n{traceback.format_exc()}"
        }
        logger.error(f'Error occurred: {response["message"]}')
    finally:
        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop","com.ss.android.ugc.trill"])
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "net.fast_notepad_notes_app.fastnotepad"])
        try:
            driver.quit()
        except Exception:
            pass

        # Print the response as JSON
        print(json.dumps(response))
        logger.info('Response sent')

if __name__ == "__main__":
    if len(sys.argv) > 1:
        main(sys.argv[1])
    else:
        print(json.dumps({"status": "error", "message": "No input data provided"}))
        logger.error('No input data provided')
