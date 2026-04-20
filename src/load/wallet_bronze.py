import snowflake.connector
import logging
from datetime import datetime, timezone
from storage.snowflake_client import get_snowflake_connection

logger = logging.getLogger(__name__)


def load_wallet_data(ds=None):
    if ds is None:
        ds = datetime.now(timezone.utc)

    stage_path = (
        f"@crypto_analytics.bronze.crypto_wallet_stage/"
        f"year={ds.strftime('%Y')}/"
        f"month={ds.strftime('%m')}/"
        f"day={ds.strftime('%d')}/"
    )

    sql = f"""
        COPY INTO crypto_analytics.bronze.wallet_data_raw (raw)
        FROM (
            SELECT $1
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
            "Snowflake COPY INTO completed for ds=%s | result: %s",
            ds.isoformat(), result
        )
    except snowflake.connector.errors.ProgrammingError as e:
        raise RuntimeError(f"Snowflake load failed: {e}") from e

    except snowflake.connector.errors.OperationalError as e:
        raise RuntimeError(f"Snowflake connection failed: {e}") from e
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


load_wallet_data()
