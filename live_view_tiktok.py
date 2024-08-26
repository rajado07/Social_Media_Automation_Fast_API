import sys
import json
import time
import random
import subprocess
import traceback
import helper
import logger_config
from appium import webdriver
from appium.webdriver.common.touch_action import TouchAction
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.mobileby import MobileBy
from selenium.common.exceptions import TimeoutException, WebDriverException

def tap_tap_likes(logger ,device_udid, like_count, start=1, x_range=(500, 700), y_range=(500, 800), delay_range=(0.1, 0.3)):
    logger.info(f"Starting Tap Tap Likes for {like_count} times")
    successful_likes = 0
    for i in range(start, like_count):
        try:
            x = random.randint(*x_range)
            y = random.randint(*y_range)
            subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(x), str(y)])
            delay = random.uniform(*delay_range)
            time.sleep(delay)
            successful_likes += 1
        except Exception as e:
            logger.error(f"Error tapping like at iteration {i}: {e}")
    return successful_likes

def perform_shares(driver, wait, start=1, end=3, share_button_coords=(994, 2266), delay=2):
    for i in range(start, end):
        TouchAction(driver).tap(None, *share_button_coords, 1).perform()
        wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Copy link")'))).click()
        time.sleep(delay)

def main(data):
    try:
        input_data = json.loads(data)

        script_name = input_data["script_name"]
        task_id = input_data.get("id")
        
        links = input_data["links"]
        like_speed = input_data["like_speed"]
        
        device_info = input_data.get("device", {})
        device_name = device_info.get("name")
        device_number = device_info.get("no_hp")
        device_udid = device_info.get("serial_number")
        system_port = device_info.get("system_port")
        appium_port = device_info.get("server_port")

        # Setup logger
        logger = logger_config.setup_logger(script_name, task_id, device_number)
        logger.info('Input data parsed')  # This should now log without issues


        like_count = 200
        total_like = 0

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
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop","com.ss.android.ugc.trill"])  # Close TikTok app

        # Open Google Drive link via Fast Notepad
        wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Fast Notepad")'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/fab'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).send_keys(links)
        wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Navigate up"]'))).click()
        wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/text1'))).click()
        logger.info('Navigated and clicked through the app')

        time.sleep(3)
        TouchAction(driver).tap(None, 89, 297, 1).perform()  # Click on URL link
        time.sleep(10)

        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("allow")').click()
            logger.info('Clicked "allow" button')
        except NoSuchElementException:
            logger.info('No "allow" button found')
            pass
        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Not now")').click()
            logger.info('Clicked "Not now" button')
        except NoSuchElementException:
            logger.info('No "Not now" button found')
            pass
        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Follow your friends")').click()
            TouchAction(driver).tap(None, 560, 300, 1).perform()
            logger.info('Close "Follow your friends" Pop Up')
        except NoSuchElementException:
            logger.info('No "Follow your friends" Pop Up Found')
            pass

        try:
            driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Verify to continue")')
            time.sleep(3)
            TouchAction(driver).tap(None, 917, 824, 1).perform()
            time.sleep(5)
            logger.info('Close "Verify to continue" Pop Up')
            try:
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Verify to continue")')
                time.sleep(3)
                TouchAction(driver).tap(None, 917, 824, 1).perform()
                logger.info('Close "Verify to continue" Pop Up Again !')
            except NoSuchElementException:
                logger.info('No "Verify to continue" Pop Up')
                pass
        except NoSuchElementException:
            logger.info('No "Verify to continue" Pop Up')
            pass

        start_like = time.time()
        target_time = start_like + (like_speed * 60)  # 30 minutes * 60 seconds

        while time.time() < target_time:
            try:
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Verify to continue")')
                time.sleep(3)
                TouchAction(driver).tap(None, 917, 824, 1).perform()
                time.sleep(5)
                logger.info('Close "Verify to continue" Pop Up')
                try:
                    driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Verify to continue")')
                    time.sleep(3)
                    TouchAction(driver).tap(None, 917, 824, 1).perform()
                    logger.info('Close "Verify to continue" Pop Up Again !')
                except NoSuchElementException:
                    logger.info('No "Verify to continue" Pop Up')
                    pass
            except NoSuchElementException:
                logger.info('No "Verify to continue" Pop Up')
                pass
            
            total_like += tap_tap_likes(logger,device_udid, like_count)
            time.sleep(5)

            status = helper.check_task_status("LiveView", task_id)
            if status == 4:
                logger.info('Task status is 4, breaking the loop')
                break

        driver.quit()
        logger.info(f"Task completed successfully with {total_like} likes")
        
        # Create a response dictionary
        response = {
            "status": "success",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "live_view_tiktok", 
            "like_count": total_like, 
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": "Success",
        }
        logger.info('LiveView cycle completed')

    except Exception as e:
        # Handle exceptions and create an error response
        logger.error(f"An error occurred: {e}")
        response = {
            "status": "error",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,  
            "task_type": "live_view_tiktok", 
            "like_count": total_like, 
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": f"{str(e)}\n{traceback.format_exc()}"
        }
    finally:
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "3"])  # Home
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.ss.android.ugc.trill"])
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "net.fast_notepad_notes_app.fastnotepad"])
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
