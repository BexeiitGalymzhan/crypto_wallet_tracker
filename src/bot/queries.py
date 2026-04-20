from storage.snowflake_client import get_snowflake_connection


def get_portfolio():
    sql = """
            SELECT
                asset,
                symbol,
                name,
                amount_held,
                current_price,
                current_value_usd,
                price_change_pct_24h,
                pnl_24h_usd,
                price_as_of
            FROM crypto_analytics.gold.wallet_snapshot
            ORDER BY current_value_usd DESC
        """
    conn = None
    cursor = None
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    except Exception as e:
        raise RuntimeError(f"Failed to fetch portfolio: {e}") from e
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_top_movers():
    sql = """
            SELECT
                coin_id,
                symbol,
                name,
                price_change_pct_24h
            FROM crypto_analytics.gold.latest_prices
            WHERE price_change_pct_24h IS NOT NULL
            ORDER BY price_change_pct_24h desc
            LIMIT 5
        """
    conn = None
    cursor = None
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    except Exception as e:
        raise RuntimeError(f"Failed to fetch latest prices: {e}") from e
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_bottom_movers():
    sql = """
            SELECT
                coin_id,
                symbol,
                name,
                price_change_pct_24h
            FROM crypto_analytics.gold.latest_prices
            WHERE price_change_pct_24h IS NOT NULL
            ORDER BY price_change_pct_24h 
            LIMIT 5
        """
    conn = None
    cursor = None
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    except Exception as e:
        raise RuntimeError(f"Failed to fetch latest prices: {e}") from e
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
