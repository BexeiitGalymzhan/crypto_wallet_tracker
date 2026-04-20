from airflow.sdk import dag
from pendulum import datetime
from cosmos import DbtTaskGroup, ProjectConfig, ProfileConfig, RenderConfig, ExecutionConfig
from cosmos.profiles import SnowflakeUserPasswordProfileMapping

DBT_PROJECT_PATH = "/opt/airflow/dbt"


@dag(
    dag_id="daily_transformation_dag",
    start_date=datetime(2026, 4, 1, tz="Asia/Almaty"),
    schedule="@daily",
    catchup=False,
    is_paused_upon_creation=False
)
def daily_transformation_dag():
    DbtTaskGroup(
        group_id="dbt_models",
        project_config=ProjectConfig(
            dbt_project_path=DBT_PROJECT_PATH,
        ),
        profile_config=ProfileConfig(
            profile_name="crypto_dbt",
            target_name="dev",
            profile_mapping=SnowflakeUserPasswordProfileMapping(
                conn_id="snowflake_default",
            )
        ),
        execution_config=ExecutionConfig(
            dbt_executable_path="/home/airflow/.local/bin/dbt",
        ),
        render_config=RenderConfig(
            select=["tag:daily"],

        ),
    )


daily_transformation_dag()
