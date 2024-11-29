import sys
import json
import time
import subprocess
import os
import traceback
import logger_config
import random
from appium import webdriver
from appium.webdriver.common.touch_action import TouchAction
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from appium.webdriver.common.mobileby import MobileBy
from selenium.common.exceptions import TimeoutException , WebDriverException
from selenium.webdriver.common.by import By


def adb_tap(deviceUdid, x, y):
    subprocess.run(["adb", "-s", deviceUdid, "shell", "input", "tap", str(x), str(y)])

def is_text_present_contains(text, driver):
    xpath = f'//android.widget.TextView[contains(@class, "android.widget.TextView") and contains(@text, "{text}")]'
    elements = driver.find_elements(MobileBy.XPATH, xpath)
    return len(elements) > 0

def take_screenshot(task_id,driver,logger ):
    screenshots_dir = "screenshots/upload"
    if not os.path.exists(screenshots_dir):
        os.makedirs(screenshots_dir)
    filename = f"{task_id}.png"
    filepath = os.path.join(screenshots_dir, filename)
    driver.save_screenshot(filepath)
    logger.warning("Taking Screenshoot...")
    return filepath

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

def timeout_response(device_info, task_id, message="Time Out"):
    return {
        "status": "error",
        "device_id": device_info.get("id"),
        "device_name": device_info.get("name"),
        "task_id": task_id,
        "task_type": "upload_mobile",
        "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "message": message,
    }


def adjust_volume(volume, device_udid, logger):
    if volume <= 0:
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(50), str(1992)]) 
        logger.info("Successfully Selected Volume 0")
    elif volume <= 5:
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(66), str(1992)])
        logger.info("Successfully Selected Volume 5")
    elif volume <= 10:
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(83), str(1992)])
        logger.info("Successfully Selected Volume 10")
    elif volume <= 25:
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(132), str(1992)])
        logger.info("Successfully Selected Volume 25")
    elif volume <= 50:
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(292), str(1992)]) 
        logger.info("Successfully Selected Volume 50")
    elif volume <= 75:
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(417), str(1992)])
        logger.info("Successfully Selected Volume 75")
    else:
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(544), str(1992)])  # Set Volume to 100%
        time.sleep(3)
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(52), str(1715)])  # Set Original Sound to 0%
        logger.info("Successfully Clicked Volume 100%, and Reduced Original Video Volume to 0%")


def main(data):
    max_retries = 2
    try:
        input_data = json.loads(data)

        script_name = input_data["script_name"]
        task_id = input_data.get("id")

        link = input_data["link"]
        sound = input_data["sound"]
        volume = input_data["volume"]
        products = input_data["products"]
        description = input_data["description"]
        profile = input_data["profile"]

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

        for attempt in range(max_retries):
            try:
                driver = webdriver.Remote(f'http://127.0.0.1:{appium_port}/wd/hub', desired_caps)
                wait = WebDriverWait(driver, 30)

                subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "3"])  # Home
                subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.ss.android.ugc.trill"])

                # XBACKUP
                logger.info('In the process of choosing a profile')
                wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("XBackup")'))).click()
                wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Tambah Slot")'))).click()
                time.sleep(5)
                scroll_and_click_text(profile, driver)
                logger.info(f'Profile {profile} selected successfully')
                time.sleep(5)
                subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "3"])  # Home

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
                logger.info('Successfully updated the devices property')

                time.sleep(5)
                subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "3"])  # Home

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

                drive = "drive.google.com"
                dropbox = "dropbox.com"
                sharePoint = "sharepoint.com"

                if drive in link:
                    logger.info("Link type is google drive")
                    take_screenshot(task_id,driver,logger )
                    wait.until(EC.presence_of_element_located((MobileBy.XPATH, "//android.widget.Button[@content-desc='More options']"))).click()
                    wait.until(EC.element_to_be_clickable((MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().text("Download")'))).click()
                    time.sleep(3)
                    subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "3"])
                    time.sleep(2)

                    # SLIDE KE BAWAH UNTUK KE NOTIF
                    start_x = 600
                    start_y = 70
                    end_x = 600
                    end_y = 700
                    driver.swipe(start_x, start_y, end_x, end_y, duration=400)

                    search_text = "Downloaded"
                    start_time = time.time()
                    timeout = 180  # Batas waktu dalam detik (3 menit)

                    while True:
                        if is_text_present_contains(search_text, driver):
                            logger.success("Video downloaded sucessfully")
                            break
                        else:
                            elapsed_time = time.time() - start_time
                            if elapsed_time > timeout:
                                logger.error("Failed to download video, Timeout")
                                take_screenshot(task_id,driver,logger )
                                subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.google.android.apps.docs"]) 
                                driver.quit()
                                response = timeout_response(device_info, task_id, message="Failed: The video download took too long and has exceeded the time limit")
                                return response

                            logger.info("Downloading Video, Please Wait...")
                            time.sleep(3)

                elif dropbox in link:
                    logger.info("Link type is dropbox")
                    time.sleep(5)
                    try:
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Got it")').click()
                    except NoSuchElementException:
                        pass
                    take_screenshot(task_id,driver,logger )
                    wait.until(EC.element_to_be_clickable((MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().text("Export")'))).click()
                    wait.until(EC.element_to_be_clickable((MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().text("Save to device")'))).click()

                    search_text = "Downloads" # Jika Sudah di Halaman Ini, Artinya Download Nya Sudah Selesai
                    start_time = time.time()
                    timeout = 180  # Batas waktu dalam detik (3 menit)

                    while True:
                        if is_text_present_contains(search_text, driver):
                            logger.success("Video downloaded sucessfully")
                            break
                        else:
                            elapsed_time = time.time() - start_time
                            if elapsed_time > timeout:
                                logger.error("Failed to download video, Timeout")
                                subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.dropbox.android"])  # Terminate App Dropbox
                                take_screenshot(task_id,driver,logger)
                                driver.quit()
                                response = timeout_response(device_info, task_id, message="Failed: The video download took too long and has exceeded the time limit")
                                return response

                            logger.info("Downloading Video, Please Wait...")
                            time.sleep(3)

                    wait.until(EC.element_to_be_clickable((MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().text("SAVE")'))).click()
                
                elif sharePoint in link:
                    logger.info("Link type is sharepoint")
                    take_screenshot(task_id,driver,logger )
                    wait.until(EC.element_to_be_clickable((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Download")'))).click()
                    time.sleep(5)
                    TouchAction(driver).tap(None, 485, 1410, 1).perform()  # CLICK Download Share Point
                    take_screenshot(task_id,driver,logger )
                    time.sleep(5)
                    try:
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Anyone using this device can see")')
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Download")').click()
                    except NoSuchElementException:
                        pass
                    time.sleep(5)
                    try:
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Download again")').click()
                    except NoSuchElementException:
                        pass
                    # try:
                    #     driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Download")').click()
                    # except NoSuchElementException:
                    #     pass
                    time.sleep(5)

                    # SLIDE KE BAWAH UNTUK KE NOTIF
                    start_x = 600
                    start_y = 70
                    end_x = 600
                    end_y = 700
                    driver.swipe(start_x, start_y, end_x, end_y, duration=400)

                    search_text = "Download complete"
                    start_time = time.time()
                    timeout = 180  # Batas waktu dalam detik (3 menit)

                    while True:
                        if is_text_present_contains(search_text, driver):
                            logger.success("Video downloaded sucessfully")
                            subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "4"])  # Back
                            wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Switch or close tabs"]'))).click()
                            time.sleep(5)
                            wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Customize and control Google Chrome"]'))).click()
                            wait.until(EC.element_to_be_clickable((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Close all tabs")'))).click()
                            wait.until(EC.element_to_be_clickable((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.widget.Button").textContains("Close all tabs")'))).click()
                            break
                        else:
                            elapsed_time = time.time() - start_time
                            if elapsed_time > timeout:
                                logger.error("Failed to download video, Timeout")
                                take_screenshot(task_id,driver,logger)
                                driver.quit()
                                response = timeout_response(device_info, task_id, message="Failed: The video download took too long and has exceeded the time limit")
                                return response

                            logger.info("Downloading Video, Please Wait...")
                            time.sleep(3)  # Jeda 3 detik sebelum memeriksa kembali
                
                else:
                    logger.error(f"Invalid Link: {drive}, {dropbox}, or {sharePoint} not found in the link.")
                    take_screenshot(task_id,driver,logger)
                    driver.quit()
                    response = timeout_response(device_info, task_id, message=f"Failed: Invalid Link: {drive}, {dropbox}, or {sharePoint} not found in the link.")
                    return response
                
                time.sleep(10)
                subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "3"])  # Home
                subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.google.android.apps.docs"])  # Terminate App Google Drive
                subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.android.chrome"])  # Terminate App SharePoint
                # subprocess.run(["adb", "-s", deviceUdid, "shell", "am", "force-stop", "com.dropbox.android"])  # Terminate App Dropbox

                time.sleep(3)
                subprocess.run(["adb", "-s", device_udid, "shell", "pm", "clear","net.fast_notepad_notes_app.fastnotepad"])  # Membersihkan Aplikasi Notepad
                time.sleep(3)

                link_sound = [
                    'https://vt.tiktok.com/ZS2Jfu3c2/',  
                    'https://vt.tiktok.com/ZS2JfvP8d/',  
                    'https://vt.tiktok.com/ZS2JfsdnB/',  
                ]

                # Cek apakah variabel 'sound' kosong atau berisi 'nan' , jika kosong maka mengambil dari list array link_sound
                if sound is None or sound == "":
                    sound = random.choice(link_sound)
                logger.info(f"Sound used : {sound}")
                wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Fast Notepad")'))).click()
                wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/fab'))).click()
                wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).click()
                wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/editText'))).send_keys(sound)
                wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.ImageButton[@content-desc="Navigate up"]'))).click()
                wait.until(EC.element_to_be_clickable((MobileBy.ID, 'net.fast_notepad_notes_app.fastnotepad:id/text1'))).click()
                time.sleep(3)
                TouchAction(driver).tap(None, 276, 291).perform()  # CLICK LINK URL
                time.sleep(10)

                wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.widget.Button").textContains("sound")'))).click()
                time.sleep(10)
                take_screenshot(task_id,driver,logger )
                # wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Upload")')))  # Memastikan Sudah berada di Halaman Upload
                time.sleep(5)
                subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(876), str(1856)])  # Pilih Upload
                time.sleep(5)

                logger.info("Uploading Video...")

                # HANDLER EROR SAAT BUKA MENU UPLOAD
                try:
                    driver.find_element(MobileBy.XPATH, "//android.widget.TextView[@text='Introducing 10 minutes video']")
                    button = driver.find_element(MobileBy.XPATH, "//android.widget.Button[@text='OK']")
                    button.click()
                except NoSuchElementException:
                    pass

                time.sleep(5)

                subprocess.run(["adb", "-s", device_udid, "shell", "input","tap", str(170), str(550)])  # Pilih Video Paling Pertama
                logger.info("Select the First Video")
                time.sleep(5)

                # Edit Audio
                edit_volume_normal = False
                edit_volume_commercial = False
                edit_volume_commercial_sounds_dibawah = False #Menu Edit Sound Yang Tulisan Nya Beda Sendiri

                # Antisipasi Next Double 
                try:
                    driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Select")')
                    driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Next")').click()
                except NoSuchElementException:
                    pass
                    
                time.sleep(5)

                # Antisipasi Menu Sound edit_volume_commercial_sounds
                try:
                    driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sounds")')
                    edit_volume_commercial_sounds_dibawah = True
                except NoSuchElementException:
                    pass

                if volume is not None:
                    subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(326), str(207)])  # Ke Menu Sound
                    time.sleep(5)

                    # MENCOBA MENENTUKAN INI MENU NORMAL ATAU COMMERCIAL
                    try:
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Volume")') # Indikator Berada di Halaman Edit Volume Normal
                        edit_volume_normal = True
                    except NoSuchElementException:
                        edit_volume_commercial = True
                    
                    if edit_volume_commercial_sounds_dibawah:
                        edit_volume_normal = False
                        edit_volume_commercial = False
                    
                    time.sleep(5)

                    if edit_volume_normal:
                        logger.info(f"Edit Volume with Normal Menu")
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Volume")').click()
                        time.sleep(5)
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Original sound")') # Memastikan berada di Halaman Edit Volume
                        subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(542), str(1726)])  # Memastikan Original Sound Volume 100
                        time.sleep(3)

                        adjust_volume(volume, device_udid,logger)
                        
                        time.sleep(3)
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Done")').click() # Selesai Edit Volume
                        time.sleep(3)
                        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "4"])  # Back

                    if edit_volume_commercial:
                        logger.info("Edit Volume with Commercial Menu")
                        subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(78), str(143)]) # Close Commercial Sound Menu
                        time.sleep(5)
                        
                        try:
                            add_yours = wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.Button[@content-desc="Add Yours"]')))

                            # Dapatkan koordinat dari elemen tersebut
                            add_yours_location = add_yours.location
                            add_yours_size = add_yours.size

                            # Hitung koordinat tengah dari elemen
                            add_yours_center_x = int(add_yours_location['x'] + add_yours_size['width'] / 2)
                            add_yours_center_y = int(add_yours_location['y'] + add_yours_size['height'] / 2)

                            more_x = add_yours_center_x
                            more_y = add_yours_center_y + 134

                            subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(more_x), str(more_y)])
                            time.sleep(3)

                            # SWIPE UNTUK KE MENU SOUND 
                            start_x = 976
                            start_y = 1616
                            end_x = 985
                            end_y = 609
                            driver.swipe(start_x, start_y, end_x, end_y, duration=400)

                            time.sleep(3)
                            subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(990), str(1391)]) # Click Volume

                        except:
                            # Jika "Add Yours" tidak ditemukan, cari elemen dengan class android.widget.TextView dan teks "Stickers"
                            stickers = wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//android.widget.TextView[@text="Stickers"]')))

                            # Dapatkan koordinat dari elemen Stickers
                            stickers_location = stickers.location
                            stickers_size = stickers.size

                            # Hitung koordinat tengah dari elemen Stickers
                            stickers_center_x = int(stickers_location['x'] + stickers_size['width'] / 2)
                            stickers_center_y = int(stickers_location['y'] + stickers_size['height'] / 2)

                            more_x = stickers_center_x
                            more_y = stickers_center_y + 134

                            subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(more_x), str(more_y)])
                            time.sleep(3)

                            # SWIPE UNTUK KE MENU SOUND 
                            start_x = 976
                            start_y = 1616
                            end_x = 985
                            end_y = 609
                            driver.swipe(start_x, start_y, end_x, end_y, duration=400)

                            time.sleep(3)
                            subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(977), str(1790)]) # Click Volume

                        time.sleep(5)
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Original sound")') # Memastikan berada di Halaman Edit Volume
                        subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(542), str(1726)])  # Memastikan Original Sound Volume 100
                        time.sleep(3)

                        adjust_volume(volume, device_udid,logger)
                        
                        time.sleep(3)
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Done")').click() # Selesai Edit Volume

                    if edit_volume_commercial_sounds_dibawah:
                        logger.info("Edit Volume with Commercial Menu - Sound Below")
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Sounds")').click()
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Volume")').click()
                        time.sleep(5)

                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Original sound")') # Memastikan berada di Halaman Edit Volume
                        subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(542), str(1726)])  # Memastikan Original Sound Volume 100
                        time.sleep(3)

                        adjust_volume(volume, device_udid,logger)

                        time.sleep(3)
                        driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Done")').click() # Selesai Edit Volume
                        time.sleep(3)
                        subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "4"])  # Back

                time.sleep(5)
                driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Next")').click()

                time.sleep(10)

                try:
                    driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Turn on precise location")')
                    driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("allow")').click()
                except NoSuchElementException:
                    pass

                try:
                    # OK Precise Location
                    button_ok = driver.find_element(MobileBy.XPATH, '//android.widget.Button[@text="OK"]')
                    button_ok.click()
                except NoSuchElementException:
                    pass

                logger.info("Entering Description")
                edit_text = wait.until(EC.presence_of_element_located((By.CLASS_NAME, 'android.widget.EditText')))  # Click Deskripsi
                edit_text.click()

                # Masukkan Text Kedalam Deksripsi
                edit_text.send_keys(f'{description} ')
                time.sleep(5)

                # Click Tengah Layar Untuk kembali ke Menu Awal
                subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(520), str(883)])
                time.sleep(5)

                # Cek apakah produk tidak kosong dan bukan 'nan'
                if not products or products == 'nan':
                    logger.info("Product list is empty or 'nan'. Process skipped.")
                else:
                    # Pisahkan produk berdasarkan koma dan hilangkan spasi berlebih
                    daftar_produk = [p.strip() for p in products.split(',') if p.strip()]
                    
                    if not daftar_produk:
                        logger.info("Product list is empty after splitting. Process skipped.")
                    else:
                        logger.info(f"Inserting Products: {daftar_produk}")
                        for produk in daftar_produk:
                            cari_produk = f'"{produk}"'

                            # Klik tombol 'Add link'
                            try:
                                add_link = wait.until(EC.presence_of_element_located((MobileBy.XPATH, "//android.widget.Button[@content-desc='Add link']")))
                            except:
                                add_link = wait.until(EC.presence_of_element_located((MobileBy.XPATH, "//android.view.ViewGroup[@content-desc='Add link']/android.widget.TextView")))
                            add_link.click()

                            time.sleep(5)

                            # Masuk ke halaman produk dan pilih produk
                            add_product = wait.until(EC.presence_of_element_located((MobileBy.CLASS_NAME, "com.bytedance.ies.xelement.input.LynxInputView")))
                            action = TouchAction(driver)
                            action.tap(x=add_product.location['x'], y=add_product.location['y']).perform()
                            time.sleep(5)

                            # Pencarian produk dan menambahkannya
                            wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Add product links")')))
                            subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(230), str(289)])
                            time.sleep(5)
                            send_text_via_adb_shell(device_udid,cari_produk, )
                            subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "66"])
                            time.sleep(5)

                            # Klik produk teratas untuk ditambahkan
                            wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '(//com.lynx.tasm.behavior.ui.LynxFlattenUI[@content-desc="Add"])[1]'))).click()
                            time.sleep(10)

                            # Konfirmasi penambahan produk
                            subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "66"])
                            time.sleep(10)

                            # Blok try-except sesuai permintaan Anda
                            try:
                                wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//com.lynx.tasm.behavior.ui.text.FlattenUIText[@content-desc="Add"]'))).click()
                                time.sleep(5)
                            except TimeoutException:
                                # Don't Show This Again
                                subprocess.run(["adb", "-s", device_udid, "shell", "input", "tap", str(546), str(1542)])
                                try:
                                    wait.until(EC.element_to_be_clickable((MobileBy.XPATH, '//com.lynx.tasm.behavior.ui.text.FlattenUIText[@content-desc="Add"]'))).click()
                                except TimeoutException:
                                    time.sleep(5)
                                    pass

                            logger.info(f"Successfully Inserted Product: {produk}")

                time.sleep(5)

                try:
                    driver.find_element(MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("I accept the")')
                    subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(71), str(2035)])  # I accept
                except NoSuchElementException:
                    pass

                time.sleep(5)
                wait.until(EC.presence_of_element_located((MobileBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Post")')))
                subprocess.run(["adb", "-s", device_udid, "shell","input", "tap", str(802), str(2194)])  # Click Post

                # KONFIRMASI BERHASIL UPLOAD
                time.sleep(5)
                subprocess.run(["adb", "-s", device_udid, "shell","input", "keyevent", "3"])  # Home
                time.sleep(3)
                # Swipe ke bawah
                start_x = 600
                start_y = 70
                end_x = 600
                end_y = 700
                driver.swipe(start_x, start_y, end_x, end_y, duration=400)

                # Menunggu Video Upload
                search_text = "Upload complete"
                start_time = time.time()
                timeout = 150  # Batas waktu dalam detik (2 menit)

                while True:
                    if is_text_present_contains(search_text, driver):
                        logger.success("Successfully Posted Video")
                        break
                    else:
                        elapsed_time = time.time() - start_time

                        if elapsed_time > timeout:
                            logger.error("Failed to upload video, Timeout")
                            subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.ss.android.ugc.trill"])
                            take_screenshot(task_id,driver,logger)
                            driver.quit()
                            response = timeout_response(device_info, task_id, message="Failed to upload video, Timeout")
                            return response
                        
                        logger.info("Video Upload in Progress...")
                        time.sleep(3)  # Jeda 3 detik sebelum memeriksa kembali

                time.sleep(5)
                driver.quit()
                break  # Exit loop if successful

            except Exception as e:
                take_screenshot(task_id,driver,logger )
                driver.quit()
                subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "3"])  # Home
                subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.ss.android.ugc.trill"])
                subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "net.fast_notepad_notes_app.fastnotepad"])
                subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.termux"])
                subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.android.chrome"])  # Terminate App chrome

                logger.error(f"Upload Attempt {attempt + 1}  Failed !")
                if attempt == max_retries - 1:  # Last attempt
                    raise
                continue  # Retry the loop

        # Create a response dictionary
        response = {
            "status": "success",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,
            "task_type": "upload_mobile",
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": "Success",
        }

    except Exception as e:
        logger.error(f'Error: {e}')
        
        message = str(e)
        if hasattr(e, '__traceback__') and e.__traceback__:
            tb = traceback.extract_tb(e.__traceback__)
            if tb:
                error_info = tb[0]
                error_file = error_info.filename
                error_line = error_info.lineno
                message = f"Terjadi kesalahan pada file '{error_file}', baris ke-{error_line}"

        response = {
            "status": "error",
            "device_id": device_info.get("id"),
            "device_name": device_name,
            "task_id": task_id,
            "task_type": "upload_mobile",
            "processed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "message": message
        }
    finally:
        subprocess.run(["adb", "-s", device_udid, "shell", "input", "keyevent", "3"])  # Home
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.ss.android.ugc.trill"])
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "net.fast_notepad_notes_app.fastnotepad"])
        subprocess.run(["adb", "-s", device_udid, "shell", "am", "force-stop", "com.termux"])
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