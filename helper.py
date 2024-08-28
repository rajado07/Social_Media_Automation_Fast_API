import requests
import logging
import json

# Set up logging
logger = logging.getLogger(__name__)

def check_task_status(model_name, task_id):
    try:
        # Ganti URL ini dengan endpoint API Anda, menggunakan model_name secara dinamis
        api_url = f"http://192.165.10.107:8088/helper/check-task-status/{model_name}/{task_id}"
        response = requests.get(api_url)

        if response.status_code == 200:
            status_data = response.json()
            return status_data.get('status')
        else:
            logger.error(f"Failed to get task status. HTTP Status Code: {response.status_code}")
            return None
    except Exception as e:
        logger.error(f"An error occurred while checking task status: {str(e)}")
        return None