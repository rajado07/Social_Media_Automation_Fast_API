import logging
import os

# Define the custom log level for success
SUCCESS_LEVEL_NUM = 25  # Choose a level between INFO (20) and WARNING (30)
logging.addLevelName(SUCCESS_LEVEL_NUM, "SUCCESS")

# Tambahkan metode success ke Logger
def success(self, message, *args, **kwargs):
    if self.isEnabledFor(SUCCESS_LEVEL_NUM):
        self._log(SUCCESS_LEVEL_NUM, message, args, **kwargs)

logging.Logger.success = success

# Custom Logging Filter
class ContextFilter(logging.Filter):
    def __init__(self, script_name=None, task_id=None, no_hp=None):
        super().__init__()
        self.script_name = script_name
        self.task_id = task_id
        self.no_hp = no_hp

    def filter(self, record):
        record.script_name = self.script_name
        record.task_id = self.task_id
        record.no_hp = self.no_hp
        return True

# Fungsi untuk mengatur logger
def setup_logger(script_name, task_id, no_hp):
    # Setup log directory dan file
    log_dir = os.path.join(os.getcwd(), 'log')
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, f'{script_name}.log')

    # Buat logger
    logger = logging.getLogger(script_name)  # Use a custom logger name instead of the root logger
    logger.setLevel(logging.DEBUG)  # Set the logging level

    # Create file handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)

    # Create formatter and add it to the handler
    log_format = '%(asctime)s - %(levelname)s - %(script_name)s - ID : %(task_id)s - %(no_hp)s - %(message)s'
    formatter = logging.Formatter(log_format)
    file_handler.setFormatter(formatter)

    # Add the file handler to the logger
    logger.addHandler(file_handler)

    # Tambahkan filter untuk context
    context_filter = ContextFilter(script_name=script_name, task_id=task_id, no_hp=no_hp)
    logger.addFilter(context_filter)

    return logger