from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from datetime import datetime, timedelta
import pandas as pd
import os
import matplotlib.pyplot as plt

# --- Task 1: Clean Data ---
def clean_data():
    file_path = '/opt/airflow/include/weather.csv'
    output_path = '/opt/airflow/include/cleaned_weather.csv'

    if not os.path.exists(file_path):
        print('CSV not found!')
        return

    df = pd.read_csv(file_path)
    cleaned_df = df.dropna()

    cleaned_df.to_csv(output_path, index=False)
    print(f'Cleaned data saved. Original rows: {len(df)}, After cleaning: {len(cleaned_df)}')

# --- Task 2: Summary for Multiple Metrics ---
def stat_summary():
    input_path = '/opt/airflow/include/cleaned_weather.csv'
    output_path = '/opt/airflow/include/updated_weather.csv'

    if not os.path.exists(input_path):
        print('Cleaned CSV not found')
        return

    df = pd.read_csv(input_path)
    numeric_cols = [col for col in df.columns if col != 'date']

    if not numeric_cols:
        print("No numeric columns to summarize.")
        return

    summary = []
    for col in numeric_cols:
        col_summary = {
            'Metric': col,
            'Total rows': len(df),
            'Mean': round(df[col].mean(), 2),
            'Median': round(df[col].median(), 2),
            'Variance': round(df[col].var(), 2),
            'Min': round(df[col].min(), 2),
            'Max': round(df[col].max(), 2)
        }
        summary.append(col_summary)

    pd.DataFrame(summary).to_csv(output_path, index=False)
    return summary

# --- Task 3: Consume XCom ---
def consume_summary(ti):
    summary_data = ti.xcom_pull(task_ids='generate_summary')
    print("Summary pulled from XCom:")
    for metric in summary_data:
        print(metric)

# --- Task 4: Generate Charts ---
def generate_charts():
    input_path = '/opt/airflow/include/cleaned_weather.csv'
    charts_dir = '/opt/airflow/include/charts'

    if not os.path.exists(input_path):
        print("Cleaned CSV not found, skipping chart generation.")
        return

    os.makedirs(charts_dir, exist_ok=True)

    df = pd.read_csv(input_path)
    df['date'] = pd.to_datetime(df['date'])
    numeric_cols = [col for col in df.columns if col != 'date']

    for col in numeric_cols:
        plt.figure(figsize=(8, 4))
        plt.plot(df['date'], df[col], marker='o', linestyle='-', markersize=3)
        plt.title(f"{col.capitalize()} Over Time")
        plt.xlabel("Date")
        plt.ylabel(col.capitalize())
        plt.grid(True)
        plt.tight_layout()

        chart_path = os.path.join(charts_dir, f"{col}_trend.png")
        plt.savefig(chart_path)
        plt.close()

        print(f"Chart saved: {chart_path}")

# --- Default args ---
default_args = {
    'owner': 'airflow',
    'retries': 2,
    'retry_delay': timedelta(minutes=2),
}

# --- DAG ---
with DAG(
    dag_id='weather_pipeline_dag',
    description='Clean, summarize, and visualize weather data (multi-metric)',
    schedule='@daily',
    start_date=datetime(2024, 1, 1),
    catchup=False,
    default_args=default_args,
    tags=['csv', 'pandas', 'etl', 'weather', 'charts']
) as dag:

    clean_task = PythonOperator(
        task_id='clean_weather_data',
        python_callable=clean_data
    )

    summary_task = PythonOperator(
        task_id='generate_summary',
        python_callable=stat_summary
    )

    consume_task = PythonOperator(
        task_id='consume_summary',
        python_callable=consume_summary
    )

    chart_task = PythonOperator(
        task_id='generate_charts',
        python_callable=generate_charts
    )

    clean_task >> summary_task >> consume_task >> chart_task
