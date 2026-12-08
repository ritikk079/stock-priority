"""Load the raw Online Retail II rows into BigQuery for the dbt models.

Uses Application Default Credentials (gcloud auth application-default login).
Usage: python load_to_bigquery.py data/online_retail_II.xlsx PROJECT_ID [DATASET] [LOCATION]
"""
import sys
import pandas as pd
from google.cloud import bigquery

COLUMNS = {"Invoice": "invoice", "StockCode": "stock_code", "Description": "description",
           "Quantity": "quantity", "InvoiceDate": "invoice_date", "Price": "price",
           "Customer ID": "customer_id", "Country": "country"}


def main(path, project, dataset="stock_priority", location="EU"):
    raw = pd.read_excel(path, sheet_name=None, dtype={"Invoice": str, "StockCode": str})
    df = pd.concat(raw.values(), ignore_index=True).rename(columns=COLUMNS)[list(COLUMNS.values())]
    df["customer_id"] = df["customer_id"].astype("Int64")
    csv_path = "data/online_retail_ii.csv"
    df.to_csv(csv_path, index=False)

    client = bigquery.Client(project=project, location=location)
    client.create_dataset(bigquery.Dataset(f"{project}.{dataset}"), exists_ok=True)
    schema = [bigquery.SchemaField("invoice", "STRING"), bigquery.SchemaField("stock_code", "STRING"),
              bigquery.SchemaField("description", "STRING"), bigquery.SchemaField("quantity", "INT64"),
              bigquery.SchemaField("invoice_date", "TIMESTAMP"), bigquery.SchemaField("price", "FLOAT64"),
              bigquery.SchemaField("customer_id", "INT64"), bigquery.SchemaField("country", "STRING")]
    job_config = bigquery.LoadJobConfig(source_format=bigquery.SourceFormat.CSV, skip_leading_rows=1,
                                        schema=schema, write_disposition="WRITE_TRUNCATE")
    with open(csv_path, "rb") as f:
        client.load_table_from_file(f, f"{project}.{dataset}.online_retail_ii", job_config=job_config).result()
    print(client.get_table(f"{project}.{dataset}.online_retail_ii").num_rows, "rows loaded")


if __name__ == "__main__":
    main(*sys.argv[1:])
