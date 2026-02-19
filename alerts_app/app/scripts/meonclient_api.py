from typing import Any, List
from app.models.client import ClientDetail, ClientHoldings
from sqlalchemy.orm import Session, load_only
from app.api import deps
import requests, math, random, time
from datetime import datetime
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def meon_api_data(
    db: Session
) -> Any:
    meon_url = "https://ekyc.krchoksey.com/krchoksey/get_all_details/rekyc/"
    headers = {
    'Content-Type': 'application/json',
    'Authorization': 'Basic a3JjaG9rc2V5OmtyYw==',
    'Cookie': 'cross-site-cookie=bar'
    }

    ucc_list = db.query(ClientHoldings.UCC).filter(ClientHoldings.active == True).distinct(ClientHoldings.UCC).all()
    # print(ucc_list)
    batch_no = 0
    batch_size = 200
    current_idx = 0
    while batch_no < math.ceil(len(ucc_list)/batch_size):
        start = batch_no * batch_size
        end = start + batch_size
        client_objs = []
        wait_sec = random.randint(0,2)
        for ucc in ucc_list[start:end]:
            try:
                print(ucc)
                if ucc[0]:
                    current_idx += 1
                    url = meon_url + ucc[0]
                    print(url)
                    response = requests.request("GET", url, headers=headers, verify=False)
                    # print(response.json())
                    meon_data = response.json()
                    # print(meon_data)
                    client_obj = db.query(ClientDetail).filter(ClientDetail.UCC == meon_data['UCC'], ClientDetail.active == True).first()
                    # print("Exists  ",client_obj)
                    if client_obj:
                        if (client_obj.mobile != meon_data['Mobile']) or (client_obj.email != meon_data['Email']) or \
                            (client_obj.branch_name != meon_data['Branch_Name']) or (client_obj.client_status != meon_data['client_status']):
                            print("Changes detected in cleint data " + ucc[0])
                            client_obj.active = False
                            # client_obj.updated_at = datetime.now()
                            new_client_obj = ClientDetail(UCC = meon_data['UCC'], applicant_name = meon_data['First_Applicant_Name'], \
                                                    applicant_pan = meon_data['First_Applicant_PAN'], mobile = meon_data['Mobile'], \
                                                    email = meon_data['Email'], branch_name = meon_data['Branch_Name'], \
                                                    CDSL_client_id = meon_data['CDSL_ClientID'] if meon_data['CDSL_ClientID'] else None, \
                                                    NSDL_client_id = meon_data['NSDL_ClientID'] if meon_data['NSDL_ClientID'] else None, \
                                                    client_status = meon_data['client_status'] if meon_data['client_status'] else None)
                            client_objs.extend([client_obj, new_client_obj])
                        else:
                            print("No changes detected in client data " + ucc[0])
                    else:
                        client_obj = ClientDetail(UCC = meon_data['UCC'], applicant_name = meon_data['First_Applicant_Name'], \
                                                applicant_pan = meon_data['First_Applicant_PAN'], mobile = meon_data['Mobile'], \
                                                email = meon_data['Email'], branch_name = meon_data['Branch_Name'], \
                                                CDSL_client_id = meon_data['CDSL_ClientID'] if meon_data['CDSL_ClientID'] else None, \
                                                NSDL_client_id = meon_data['NSDL_ClientID'] if meon_data['NSDL_ClientID'] else None, \
                                                client_status = meon_data['client_status'] if meon_data['client_status'] else None)
                        client_objs.append(client_obj)
            except Exception as e:
                print(e)
        print(client_objs)
        if client_objs:
            print("client_objs if")
            db.bulk_save_objects(client_objs)
            db.commit()
        if current_idx != len(ucc_list):
            print("wait...... " + str(wait_sec) + 'sec')
            time.sleep(wait_sec)
        batch_no += 1


if __name__ == "__main__":
    print("Running it as a script.")
