import logging

logging.getLogger("httpx").setLevel(logging.DEBUG)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
LOGGER = logging.getLogger(__name__)

file_handler = logging.FileHandler("logs.log", mode="w")
LOGGER.addHandler(file_handler)

