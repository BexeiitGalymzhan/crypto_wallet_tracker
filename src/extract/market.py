import requests
import logging
from tenacity import before_sleep_log, retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from dotenv import load_dotenv
from storage.s3_client import s3_client
import os

load_dotenv()
logger = logging.getLogger(__name__)

API_URL = os.getenv("COINGECKO_API_URL")
API_KEY = os.getenv("COINGECKO_API_KEY")


class CoinGeckoTemporaryError(Exception):
    """Custom exception for temporary errors from CoinGecko API."""
    pass


@retry(retry=retry_if_exception_type(CoinGeckoTemporaryError),
       stop=stop_after_attempt(3),
       wait=wait_exponential(multiplier=1, min=2, max=10),
       before_sleep=before_sleep_log(logger, logging.WARNING))
def fetch_market_data(page=1, per_page=100, vs_currency="usd"):

    params = {
        "vs_currency": vs_currency,
        "page": page,
        "per_page": per_page,
    }

    headers = {
        "x-cg-demo-api-key": API_KEY
    }

    try:
        response = requests.get(
            API_URL, params=params, headers=headers, timeout=10)
        if response.status_code in (429, 504):
            raise CoinGeckoTemporaryError(
                f"CoinGecko API temporarily unavailable: {response.status_code}"
            )
        response.raise_for_status()

        logger.info(
            f"Successfully fetched data for page {page} with {per_page} coins per page.")
        return response.json()

    except requests.exceptions.Timeout:
        raise CoinGeckoTemporaryError(f"Request timed out on page {page}")
    except requests.exceptions.RequestException as e:
        logger.error(f"Non-retryable request error: {e}")
        raise


def extract_market_data(page=1, per_page=100, vs_currency="usd", ds=None):
    try:
        data = fetch_market_data(
            page=page, per_page=per_page, vs_currency=vs_currency)
        s3_client.upload_file(
            data, object_name="market_data", page=page, ds=ds)

        logger.info("Data extracted and saved to S3 successfully.")
    except CoinGeckoTemporaryError as e:
        raise RuntimeError(f"Failed to fetch data after retries: {e}")

    except Exception as e:
        raise RuntimeError(f"Unexpected error: {e}")


extract_market_data(page=1, per_page=100, vs_currency="usd")
