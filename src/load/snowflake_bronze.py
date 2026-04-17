import snowflake.connector
import logging
import os
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


def get_snowflake_connection():
    return snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_BRONZE_SCHEMA"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE")
    )


def load_to_snowflake(page=1, ds=None):
    if ds is None:
        ds = datetime.now(timezone.utc)

    stage_path = (
        f"@crypto_analytics.bronze.crypto_market_stage/"
        f"year={ds.strftime('%Y')}/"
        f"month={ds.strftime('%m')}/"
        f"day={ds.strftime('%d')}/"
        f"page={page}/"
    )

    sql = f"""
        COPY INTO crypto_analytics.bronze.market_data_raw (raw, page)
        FROM (
            SELECT $1, {page}
            FROM {stage_path}
        )
        FILE_FORMAT = (TYPE = 'JSON')
        ON_ERROR = 'SKIP_FILE';
    """

    conn = None
    cursor = None
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        result = cursor.fetchone()
        logger.info(
            "Snowflake COPY INTO completed for page=%d ds=%s | result: %s",
            page, ds.isoformat(), result
        )
    except snowflake.connector.errors.ProgrammingError as e:
        logger.error("Snowflake query failed for page=%d: %s",
                     page, e, exc_info=True)
        raise RuntimeError(f"Snowflake load failed: {e}") from e
    except snowflake.connector.errors.OperationalError as e:
        logger.error("Snowflake connection error: %s", e, exc_info=True)
        raise RuntimeError(f"Snowflake connection failed: {e}") from e
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


load_to_snowflake(page=2)
