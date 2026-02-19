from typing import Any, List
from app.models.client import ClientHoldings
from sqlalchemy.orm import Session
import requests, math, random, time


def cross_api_data(
    db: Session
) -> Any:
    cross_url = "http://192.168.50.3:8090/api/CrossWeb/Holding_Format1" # + "?BOID=1201070000148381"
    response = requests.request("GET", cross_url)
    cross_data = response.json()
    batch_no = 0
    batch_size = 1000
    current_idx = 0
    db.query(ClientHoldings).filter(ClientHoldings.active == True).update({ClientHoldings.active: False})
    db.commit()
    while batch_no < math.ceil(len(cross_data)/batch_size):
        start = batch_no * batch_size
        end = start + batch_size
        holding_objs = []
        wait_sec = random.randint(0,2)
        for data in cross_data[start:end]:
            # print(data)
            current_idx += 1
            total_qty = data['Free_Qty'] + data['Pledge_Qty'] + data['Demat_Qty'] + data['Lockin_Qty'] + data['Remat_Qty']
            total_val = total_qty * data['Closing_Price']
            holding_obj = ClientHoldings(client_id = data['ClientID'], UCC = data['Back_office_code'].strip(), isin_code = data['hld_isin_code'].strip(), \
                                         free_qty = data['Free_Qty'], pledge_qty = data['Pledge_Qty'], demat_qty = data['Demat_Qty'], \
                                         lockin_qty = data['Lockin_Qty'], remat_qty = data['Remat_Qty'], total_qty = total_qty, \
                                         closing_price = data['Closing_Price'], total_val = total_val)
            holding_objs.append(holding_obj)
        print(holding_objs)
        db.bulk_save_objects(holding_objs)
        db.commit()
        if current_idx != len(cross_data):
            print("wait...... " + str(wait_sec) + 'sec')
            time.sleep(wait_sec)
        batch_no += 1


if __name__ == "__main__":
    print("Running it as a script.")
