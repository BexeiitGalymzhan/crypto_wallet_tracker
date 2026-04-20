from airflow.sdk import dag, task
from airflow.timetables.trigger import CronTriggerTimetable
from airflow.providers.standard.operators.trigger_dagrun import TriggerDagRunOperator
from pendulum import datetime
from datetime import timedelta
from src.extract.market import run_market_ingestion
from src.load.market_bronze import load_market_data

default_args = {
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
    "retry_exponential_backoff": True,
}


@dag(
    dag_id="market_ingestion_dag",
    start_date=datetime(2026, 4, 1, tz="Asia/Almaty"),
    schedule=CronTriggerTimetable(
        cron="0/5 * * * 1-5", timezone="Asia/Almaty"),
    catchup=False,
    is_paused_upon_creation=False,
    default_args=default_args
)
def market_ingestion_dag():

    @task.python
    def market_ingestion(**context):
        ds = context["data_interval_start"]
        run_market_ingestion(page=1, per_page=200, vs_currency="usd", ds=ds)

    @task.python
    def load_market_snowflake(**context):
        ds = context["data_interval_start"]
        load_market_data(page=1, ds=ds)

    trigger_transformation = TriggerDagRunOperator(
        task_id='trigger_transformation',
        trigger_dag_id='transformation_dag',
        wait_for_completion=True
    )

    first = market_ingestion()
    second = load_market_snowflake()

    first >> second >> trigger_transformation


market_ingestion_dag()
