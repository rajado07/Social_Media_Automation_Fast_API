import sys
import json
import time
import subprocess
import traceback
import logger_config
from appium import webdriver
from appium.webdriver.common.touch_action import TouchAction
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.mobileby import MobileBy
from selenium.common.exceptions import TimeoutException , WebDriverException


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
        input_data = json.loads(data)

        script_name = input_data["script_name"]
        task_id = input_data.get("id")

        link = input_data["link"]
        profile = input_data["profile_to_use"]
        comment_to_use = input_data.get("comment_to_use", [])

        device_info = input_data.get("device", {})
        device_name = device_info.get("name")
        device_number = device_info.get("no_hp")
        device_udid = device_info.get("serial_number")
        system_port = device_info.get("system_port")
        appium_port = device_info.get("server_port")

         # Setup logger
        logger = logger_config.setup_logger(script_name, task_id, device_number)
        logger.info('Input data parsed')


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

            driver = webdriver.Remote(f'http://127.0.0.1:{appium_port}/wd/hub', desired_caps)
            wait = WebDriverWait(driver, 30)

            subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home
            subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop","com.ss.android.ugc.trill"])

            # XBACKUP
            logger.info('In the process of choosing a profile')
            wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("XBackup")'))).click()
            wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Tambah Slot")'))).click()
            time.sleep(5)
            scroll_and_click_text(profile, driver)
            logger.info(f'Profile {profile} selected successfully')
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
            TouchAction(driver).tap(None, 955, 1964,1).perform()  # RANDOM XONTLO
            time.sleep(5)
            TouchAction(driver).tap(None, 955, 1777,1).perform()  # FAST REBOOT
            logger.info('Successfully updated the devices property')

            time.sleep(5)
            subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home

            wait.until(EC.element_to_be_clickable((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Fast Notepad")'))).click()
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
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("allow")').click()
                logger.info('Clicked "allow" button')
            except NoSuchElementException:
                logger.info('No "allow" button found')
                pass
            try:
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Memulai")').click()
                time.sleep(5)
                subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "4"])  # BACK
                logger.info('Close "Memulai" Text')
            except NoSuchElementException:
                logger.info('No "Memulai" Text Found')
                pass
            try:
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Dapatkan reward")').click()  # Pop Up Memulai
                time.sleep(5)
                subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "4"])  # BACK
                logger.info('Close "Dapatkan Reward" Text')
            except NoSuchElementException:
                logger.info('No "Dapatkan Reward" Text Found')
                pass
            try:
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Got it")').click()  # Pop Up Memulai
                logger.info('Close "Got It" Button')
            except NoSuchElementException:
                logger.info('No "Got It" button found')
                pass
            try:
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Follow your friends")').click()
                TouchAction(driver).tap(None, 560, 300, 1).perform()
                logger.info('Close "Follow your friends" Pop Up')
            except NoSuchElementException:
                logger.info('No "Follow your friends" Pop Up Found')
                pass

            wait.until(EC.presence_of_element_located((MobileBy.XPATH, '//android.widget.ImageView[@content-desc="Like"]'))).click()  # Like Video
            logger.success('Video successfully liked')
            time.sleep(5)

            TouchAction(driver).tap(None, 997, 1585,1).perform()  # Click Komentar
            wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Add comment")'))).click()  # Click Add Comment
            time.sleep(5)
            element = driver.find_element(MobileBy.CLASS_NAME, 'android.widget.EditText')
            element.set_text(comment_to_use)
            time.sleep(5)
            TouchAction(driver).tap(None, 988, 1382, 1).perform()  # Post Komentar
            time.sleep(5)
            logger.success(f"Successfully posted comment with Profile, {profile}: {comment_to_use}")
            driver.quit()
            break

        # Create a response dictionary
        response = {
            "status": "success",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "engagement_comment_tiktok", 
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
            "task_type": "engagement_comment_tiktok", 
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
