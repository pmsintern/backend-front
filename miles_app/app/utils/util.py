import polars as pl
import pandas as pd
import sys, io
from typing import List, Tuple

from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.db.session import engine


def insert_into_db(df: pd.DataFrame, table_name: str, engine= engine) -> None:
    try:
        df.to_sql(table_name, engine, if_exists= 'append', index=False)
        print("DataFrame saved to SQL.")
    except Exception as e:
        exception_template = f'''Traceback {type(e).__name__}: {e}, File {__file__}, Error on line {sys.exc_info()[-1].tb_lineno}\n'''
        print(exception_template)


# Function to create a CSV file in memory from a Polars DataFrame
def create_csv(df: pl.DataFrame, filename: str) -> Tuple[str | io.BytesIO]:
    # Create an in-memory buffer to store the CSV data
    buffer = io.BytesIO()
    # Write the CSV to the buffer using Polars' to_csv method
    df.write_csv(buffer)
    buffer.seek(0)
    return (filename, buffer)

# Function to create an Excel file in memory from a Polars DataFrame
def create_excel(df: pl.DataFrame, filename: str) -> Tuple[str | io.BytesIO]:
    # Convert Polars DataFrame to Pandas DataFrame
    df_pandas = df.to_pandas()
    
    # Create an in-memory buffer to store the Excel data
    buffer = io.BytesIO()
    # Write to Excel using Pandas' ExcelWriter with openpyxl engine
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df_pandas.to_excel(writer, index=False, sheet_name="Sheet1")
    
    # Seek to the beginning of the buffer to ensure it is read from the start
    buffer.seek(0)
    return (filename, buffer)


def check_mandatory_col(df: pl.DataFrame, mandatory_columns: List | Tuple):
    missing_columns = tuple((col for col in mandatory_columns if col not in df.columns))

    return missing_columns
    

def check_null_in_mandat_col(df: pl.DataFrame, mandatory_columns: List | Tuple):
    null_columns = [
        col for col in mandatory_columns if df.select(pl.col(col).is_null().any()).to_numpy()[0][0]
    ]

    return null_columns