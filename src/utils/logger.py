import logging
import os
from datetime import datetime


def setup_logging():
    os.makedirs("logs", exist_ok=True)
    filename = f"logs/app_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        filename=filename,
    )
