import requests
import time
import hmac
import hashlib
import logging
from tenacity import before_sleep_log, retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from dotenv import load_dotenv
from storage.s3_client import s3_client
import os

load_dotenv()

API_KEY = os.getenv("BINANCE_API_KEY")
SECRET_KEY = os.getenv("BINANCE_SECRET")
BASE_URL = os.getenv("BINANCE_API_URL")

logger = logging.getLogger(__name__)


class BinanceTemporaryError(Exception):
    """Custom exception for temporary errors from Binance API."""
    pass


@retry(retry=retry_if_exception_type(BinanceTemporaryError),
       stop=stop_after_attempt(3),
       wait=wait_exponential(multiplier=1, min=2, max=10),
       before_sleep=before_sleep_log(logger, logging.WARNING))
def fetch_wallet_data():
    timestamp = int(time.time() * 1000)
    query_string = f"timestamp={timestamp}"
    signature = hmac.new(
        SECRET_KEY.encode(),
        query_string.encode(),
        hashlib.sha256
    ).hexdigest()

    url = f"{BASE_URL}/api/v3/account?{query_string}&signature={signature}"

    headers = {
        "X-MBX-APIKEY": API_KEY
    }

    try:
        response = requests.get(url, headers=headers)

        if response.status_code in (429, 504):
            raise BinanceTemporaryError(
                f"Binance API is temporarily unavailable: {response.status_code}"
            )
        response.raise_for_status()

        logger.info(
            f"Successfully fetched Binance Wallet.")
        return response.json()

    except requests.exceptions.Timeout:
        raise BinanceTemporaryError(f"Request timed out.")
    except requests.exceptions.RequestException as e:
        logger.error(f"Non-retryable request error: {e}")
        raise


def run_wallet_ingestion(ds=None):
    try:
        data = fetch_wallet_data()

        balance_data = [
            b for b in data["balances"]
            if float(b["free"]) > 0 or float(b["locked"]) > 0
        ]

        s3_client.upload_file(
            balance_data, object_name="wallet_data", ds=ds)

        logger.info("Data extracted and saved to S3 successfully.")
    except BinanceTemporaryError as e:
        raise RuntimeError(f"Failed to fetch data after retries: {e}")

    except Exception as e:
        raise RuntimeError(f"Unexpected error: {e}")


run_wallet_ingestion()
