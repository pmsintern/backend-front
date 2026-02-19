import os, math, random, time
import pandas as pd
from app.core.config import BASE_DIR

from sqlalchemy.orm import Session
from app.models.derivative import SymTypeMaster


def init_db(db: Session) -> None:
    # Write database initial queries.

    print("before inserting initial data")

    ##### Create a initial symbol type #####
    batch_no = 0
    batch_size = 200
    init_symbol_exists = db.query(SymTypeMaster.id).first()
    if not init_symbol_exists:
        file_path = os.path.join(BASE_DIR, "app/init_data/symbol_type.csv")
        symbol_list = pd.read_csv(file_path)
        print("Initial symbol type doesn't exists\nCreating initial symbol type")
        while batch_no < math.ceil(len(symbol_list)/batch_size):
            start = batch_no * batch_size
            end = start + batch_size
            symbol_in = []
            wait_sec = random.randint(0,2)
            for current_idx, row in symbol_list[start:end].iterrows():
                try:
                    symbol = row['SYMBOL']
                    isin = row['ISIN']
                    symbol_in.append(SymTypeMaster(symbol_type = symbol, isin = isin))
                    print(symbol)
                except Exception as e:
                    print(e)
            print(symbol_in)
            db.bulk_save_objects(symbol_in)
            db.commit()
            if (current_idx + 1) != len(symbol_list):
                print("wait...... " + str(wait_sec) + 'sec')
                time.sleep(wait_sec)
            batch_no += 1

    print("after inserting initial data")