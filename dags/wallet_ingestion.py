from airflow.sdk import dag, task
from airflow.timetables.trigger import CronTriggerTimetable
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from pendulum import datetime
from src.extract.wallet import run_wallet_ingestion
from src.load.wallet_bronze import load_wallet_data
from datetime import timedelta

default_args = {
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,  # waits 5, 10, 20 mins between retries
}


@dag(
    dag_id="wallet_ingestion_dag",
    start_date=datetime(2026, 4, 1, tz="Asia/Almaty"),
    schedule=CronTriggerTimetable(
        cron="0 12 * * 1-5", timezone="Asia/Almaty"),
    catchup=False,
    is_paused_upon_creation=False,
    default_args=default_args
)
def wallet_ingestion_dag():

    @task.python
    def wallet_ingestion(**context):
        ds = context["data_interval_start"]
        run_wallet_ingestion(ds=ds)

    @task.python
    def load_wallet_snowflake(**context):
        ds = context["data_interval_start"]
        load_wallet_data(ds=ds)

    first = wallet_ingestion()
    second = load_wallet_snowflake()

    first >> second


wallet_ingestion_dag()
