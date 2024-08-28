from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import subprocess
import json
import logging
import asyncio
import re
import os

app = FastAPI()

# Base URL of your FastAPI server (adjust this according to your server's configuration)
base_url = "http://127.0.0.1:8000"

LOG_DIRECTORY = os.path.join(os.path.dirname(__file__), 'log')
screenshots_directory = "screenshots/upload/"

# Mount the directory for serving static files
app.mount("/static", StaticFiles(directory=screenshots_directory), name="static")

# Konfigurasi logging
logging.basicConfig(level=logging.INFO)

class ScreenshotResponse(BaseModel):
    imageUrl: str

async def run_python_script(script_name, data):
    python_script = f"{script_name}.py"
    try:
        # Jalankan program Python
        result = await asyncio.create_subprocess_exec(
            "python3", python_script, json.dumps(data),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        stdout, stderr = await result.communicate()
        output = stdout.decode().strip()
        error_output = stderr.decode().strip()

        # Gabungkan stdout dan stderr untuk memastikan semua output terperiksa
        combined_output = output + error_output

        try:
            # Gunakan regex untuk mengekstrak JSON yang valid dari output gabungan
            json_output = re.search(r'\{.*\}', combined_output)
            if json_output:
                response_data = json.loads(json_output.group())
                return response_data
            else:
                return {
                    "status": "error",
                    "message": "Invalid JSON output from script",
                    "output": combined_output
                }
        except json.JSONDecodeError:
            return {
                "status": "error",
                "message": "JSON decode error",
                "output": combined_output
            }

    except Exception as e:
        logging.exception("Exception occurred while running script")
        return {"status": "exception", "message": str(e)}

@app.post("/run-task")
async def run_script(request: Request):
    data = await request.json()
    script_name = data.get("script_name")

    # Run the task asynchronously
    result = await run_python_script(script_name, data)
    return result

@app.get("/check-port/{port}")
async def check_port(port: int):
    try:
        process = await asyncio.create_subprocess_exec(
            "lsof", "-i", f":{port}",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        stdout, _ = await process.communicate()
        output = stdout.decode().strip()
        if "node" in output:
            return {"status": "running", "message": f"Port {port} is running with node process."}
        elif output:
            return {"status": "occupied", "message": f"Port {port} is occupied by another process."}
        else:
            return {"status": "available", "message": f"Port {port} is available."}
    except Exception as e:
        logging.exception("Exception occurred while checking port")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/start-appium")
async def start_appium(request: Request):
    data = await request.json()
    port = data.get("port")
    try:
        command = f"nohup appium -p {port} > /dev/null 2>&1 &"
        subprocess.Popen(command, shell=True)
        logging.info(f"Appium server started on port {port}")
        return {"status": "success", "message": f"Appium server started on port {port}"}
    except Exception as e:
        logging.exception("Exception occurred while starting Appium server")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/stop-appium")
async def stop_appium(request: Request):
    data = await request.json()
    port = data.get("port")
    try:
        # Menggunakan lsof dan grep untuk menemukan PID dari proses yang menggunakan port tersebut
        process = subprocess.Popen(f"lsof -i :{port} | grep LISTEN | awk '{{print $2}}'", 
                                   shell=True, stdout=subprocess.PIPE)
        pid = process.stdout.read().strip().decode()
        if pid:
            # Kill proses berdasarkan PID
            subprocess.Popen(f"kill -9 {pid}", shell=True)
            logging.info(f"Appium server on port {port} stopped")
            return {"status": "success", "message": f"Appium server on port {port} stopped"}
        else:
            return {"status": "not_found", "message": f"No Appium server running on port {port}"}
    except Exception as e:
        logging.exception("Exception occurred while stopping Appium server")
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/check-usb-connections")
async def check_usb_connections():
    try:
        # Jalankan perintah adb devices untuk mendapatkan daftar perangkat yang terhubung
        process = subprocess.Popen(["adb", "devices"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()

        if stderr:
            logging.error(f"Error running adb devices: {stderr.decode().strip()}")
            raise HTTPException(status_code=500, detail=f"Error running adb devices: {stderr.decode().strip()}")

        output = stdout.decode().strip().split("\n")[1:]  # Hilangkan header
        devices_status = {}

        for line in output:
            if line.strip():
                parts = line.split()
                device_id = parts[0]
                status = "not_connected"
                if len(parts) > 1:
                    if parts[1] == "device":
                        status = "connected"
                    elif parts[1] == "unauthorized":
                        status = "unauthorized"
                    elif parts[1] == "offline":
                        status = "offline"
                devices_status[device_id] = status

        return devices_status
    except Exception as e:
        logging.exception("Exception occurred while checking USB connections")
        raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/reboot")
async def reboot_device(request: Request):
    data = await request.json()
    serial_number = data.get("serial_number")

    if not serial_number:
        raise HTTPException(status_code=400, detail="Serial number is required")

    # Command to reboot the device using adb with the provided serial number
    command = f"adb -s {serial_number} reboot"

    try:
        # Execute the reboot command
        subprocess.run(command, shell=True, check=True)
        logging.info(f"Device with serial number {serial_number} is rebooting.")
        return {"message": f"Device with serial number {serial_number} is rebooting."}
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to reboot device: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to reboot device: {e}")
    
@app.get("/logs")
async def get_log_list():
    """Return the list of log files in the log directory."""
    try:
        log_files = [f for f in os.listdir(LOG_DIRECTORY) if os.path.isfile(os.path.join(LOG_DIRECTORY, f))]
        return log_files
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/logs/{log_name}")
async def get_log_by_name(log_name: str):
    """Read the contents of a specific log file."""
    log_file_path = os.path.join(LOG_DIRECTORY, log_name)

    if not os.path.exists(log_file_path):
        raise HTTPException(status_code=404, detail="Log file not found")

    try:
        with open(log_file_path, "r") as log_file:
            # Read all lines in the log file
            log_content = log_file.readlines()
            # Return only the last 500 lines
            log_content = log_content[-500:]
        return {"log_name": log_name, "content": log_content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/screenshot/{task_id}", response_model=ScreenshotResponse)
async def get_upload_screenshot(task_id: int):
    # Construct possible file paths using the task_id
    possible_files = [
        os.path.join(screenshots_directory, f"{task_id}.jpg"),
        os.path.join(screenshots_directory, f"{task_id}.png"),
    ]
    
    # Check if any of the files exist
    for file_path in possible_files:
        if os.path.exists(file_path):
            # Get the last modified time of the file
            last_modified_time = os.path.getmtime(file_path)
            # Add a cache-busting query parameter with the last modified time
            filename = os.path.basename(file_path)
            image_url = f"{base_url}/static/{filename}?v={last_modified_time}"
            return {"imageUrl": image_url}
    
    # If no file is found, raise a 404 error
    raise HTTPException(status_code=404, detail="Screenshot not found")