# Crypto Analyzer

ETL pipeline for collecting, transforming and analyzing cryptocurrency market data and wallet balances with automated daily portfolio reports via Telegram.

---

## 🚀 Tech Stack

### Core Components

- **Apache Airflow** — pipeline orchestration via scheduled DAGs
- **Amazon S3** — data lake for bronze layer storage with Hive-style partitioning
- **Snowflake** — cloud data warehouse for silver and gold layers
- **dbt** — data transformation with incremental models across silver and gold layers
- **Astronomer Cosmos** — dbt integration with Airflow for model-level task visibility
- **Binance API** — wallet balance extraction
- **CoinGecko API** — real-time cryptocurrency market data
- **aiogram** — Telegram bot for daily portfolio reports
- **Docker** — containerization of all components

---

## 📁 Project Structure

```
crypto-analyzer/
├── dags/
│   ├── market_ingestion.py       # Fetch market data → S3 → Snowflake bronze
│   ├── wallet_ingestion.py       # Fetch wallet data → S3 → Snowflake bronze
│   ├── transformation.py         # dbt silver + gold models (every 5 min)
│   └── daily_transformation.py   # dbt daily models
├── src/
│   ├── extract/
│   │   ├── market.py             # CoinGecko API extraction with retry
│   │   └── wallet.py             # Binance wallet API extraction with retry
│   ├── load/
│   │   ├── market_bronze.py      # COPY INTO Snowflake bronze market table
│   │   └── wallet_bronze.py      # COPY INTO Snowflake bronze wallet table
│   ├── bot/
│   │   └── telegram.py           # aiogram Telegram notification sender
│   └── utils/                    # Shared utilities and logging
├── storage/
│   ├── s3_client.py              # S3 client with partitioned upload/download
│   └── snowflake_client.py       # Snowflake connection helper
├── crypto_dbt/
│   ├── models/
│   │   ├── silver/
│   │   │   ├── market_data.sql       # Flattened CoinGecko snapshots
│   │   │   └── wallet_data.sql       # Flattened Binance wallet balances
│   │   └── gold/
│   │       ├── latest_prices.sql     # Latest price per coin
│   │       ├── wallet_snapshot.sql   # Portfolio with USD values and PnL
│   │       └── market_ohlcv_daily.sql # Daily OHLCV aggregation per coin
│   ├── dbt_project.yml
│
├── config/
├── logs/
├── Dockerfile                    # Custom Airflow image with dbt + Cosmos
├── docker-compose.yaml
└── .env
```

---

## 🛠 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yourname/crypto-analyzer.git
cd crypto-analyzer
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
# Binance
BINANCE_API_KEY=your_binance_api_key
BINANCE_SECRET=your_binance_secret
BINANCE_API_URL=https://api.binance.com

# CoinGecko
COINGECKO_API_KEY=your_coingecko_api_key
COINGECKO_API_URL=https://api.coingecko.com

# AWS S3
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=your_region
S3_BUCKET_NAME=your_bucket_name

# Snowflake
SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=your_warehouse
SNOWFLAKE_DATABASE=crypto_analytics
SNOWFLAKE_BRONZE_SCHEMA=your_bronze_schema_name

# Telegram
TELEGRAM_BOT_TOKEN=your_bot_token

# Airflow
AIRFLOW_UID=50000
```

### 3. Build and Start Airflow

```bash
docker compose build
docker compose up -d
```

### 4. Configure Snowflake Connection in Airflow UI

Open Airflow at `http://localhost:8080` and go to **Admin → Connections → Add**:

```
Connection Id:   snowflake_default
Connection Type: Snowflake
Login:           your_username
Password:        your_password
Schema:          silver
Port:            443
Extra:           {"account": "your-account", "warehouse": "your_warehouse", "database": "your_database", "role": "your_role"}
```

### 5. Set Up Snowflake Storage Integration

## Follow the [Snowflake S3 Storage Integration guide](https://docs.snowflake.com/en/user-guide/data-load-s3-config-storage-integration).

## 🔧 Configuration

### Ports & Access

| Service    | URL                   | Credentials       |
| ---------- | --------------------- | ----------------- |
| Airflow UI | http://localhost:8080 | airflow / airflow |

---

## 📊 Pipeline Flow

```
market_ingestion_dag  (every 5 min, weekdays)
  ├── market_ingestion     ──► s3://bucket/market_data/year=/month=/day=/page=/HHMM.json
  └── load_market_snowflake ──► bronze.market_data_raw
              ↓ triggers
transformation_dag
  └── dbt_models (tag:silver, tag:gold, exclude tag:daily)
      ├── silver.market_data
      ├── silver.wallet_data
      ├── gold.latest_prices
      └── gold.wallet_snapshot

wallet_ingestion_dag  (12:00, weekdays)
  ├── wallet_ingestion      ──► s3://bucket/wallet_data/year=/month=/day=/HHMM.json
  └── load_wallet_snowflake ──► bronze.wallet_data_raw

daily_transformation_dag  (00:00 daily)
  └── dbt_daily_models (tag:daily)
      └── gold.market_ohlcv_daily
```

---

## 🗄 Data Layers

| Layer  | Location                            | Description                                    |
| ------ | ----------------------------------- | ---------------------------------------------- |
| Bronze | `s3://bucket/market_data/`          | Raw CoinGecko JSON responses, unmodified       |
| Bronze | `s3://bucket/wallet_data/`          | Raw Binance wallet JSON responses, unmodified  |
| Bronze | `snowflake.bronze.*_raw`            | Raw JSON loaded into Snowflake VARIANT columns |
| Silver | `snowflake.silver.market_data`      | Flattened, typed market snapshots              |
| Silver | `snowflake.silver.wallet_data`      | Flattened, deduplicated wallet balances        |
| Gold   | `snowflake.gold.latest_prices`      | Latest price per coin                          |
| Gold   | `snowflake.gold.wallet_snapshot`    | Portfolio with current USD value and 24h PnL   |
| Gold   | `snowflake.gold.market_ohlcv_daily` | Daily OHLCV aggregation per coin               |

---

## 📱 Telegram Report

The daily report is sent every weekday at midnight and includes:

```
📊 Daily Portfolio Report

🟢 BTC: 0.0523 — $3,241.50 (24h PnL: +$124.30)
🔴 ETH: 1.2300 — $2,891.20 (24h PnL: -$45.10)

💼 Total Portfolio Value: $6,132.70
```

To set up:

1. Create a bot via `@BotFather` on Telegram
2. Get your `chat_id` from `https://api.telegram.org/bot<TOKEN>/getUpdates`
3. Add `TELEGRAM_BOT_TOKEN` to `.env`

---

## ♻️ Retry Strategy

| Layer          | Tenacity Retries          | Airflow Retries | Notes                       |
| -------------- | ------------------------- | --------------- | --------------------------- |
| Market extract | 3× exponential (2–10 sec) | 2× / 5 min      | Handles 429 / 504           |
| Wallet extract | 3× exponential (2–10 sec) | 2× / 5 min      | Handles Binance rate limits |
| Snowflake load | —                         | 2× / 5 min      | Handles connection timeouts |
| Transformation | —                         | 1× / 5 min      | dbt handles model errors    |
| Daily report   | —                         | 1× / 5 min      | Handles Telegram API errors |

---

## 📝 Documentation

- [Apache Airflow Docs](https://airflow.apache.org/docs/)
- [dbt Docs](https://docs.getdbt.com/)
- [Astronomer Cosmos](https://astronomer.github.io/astronomer-cosmos/)
- [Snowflake Docs](https://docs.snowflake.com/)
- [CoinGecko API](https://www.coingecko.com/en/api/documentation)
- [Binance API](https://binance-docs.github.io/apidocs/)
- [aiogram Docs](https://docs.aiogram.dev/)

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📧 Contact

If you have questions or suggestions, open an Issue in the repository or reach me through Telegram: @bexeiit.
Feel free to change and modify for your needs :3
