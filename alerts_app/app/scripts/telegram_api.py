import requests, json, sys
from app.core.config import settings
from typing import List
from fastapi import BackgroundTasks
from app import crud
from sqlalchemy.orm import Session


def send_msg(
    token: str,
    group_chat_ids: List[str],
    alert_obj: crud.base.ModelType,
    db: Session,
    query_obj,
    attempt: int = 0,
    msg_text: str = "This is a testing message! Please ignore.",
):
    if token and group_chat_ids:
        send_msg_url = settings.TELEGRAM_API.replace("-token", token) + "/sendmessage"

        headers = {
            'Content-Type': 'application/json'
        }

        msg_status = {"ok": [],"error" : []}
        try:
            for chat_id in group_chat_ids:
                payload = {
                    "chat_id": "",
                    "text": msg_text
                }
                payload.update({"chat_id": chat_id})
                payload = json.dumps(payload)
                response = requests.post(send_msg_url, headers= headers, data= payload)

                print("resp",response.text)

                if response.status_code == 200:
                    print('Success!')
                    msg_status["ok"].append(response.text)
                else:
                    print('An error has occurred.')
                    msg_status["error"].append({"chat_id": chat_id, "result": response.text})

            print(msg_status)
            if attempt == 0:
                query_obj.update(db= db, db_obj= alert_obj , obj_in={"alert_status": str(msg_status)})
            else:
                query_obj.update(db= db, db_obj= alert_obj , obj_in={"error_alert_status": str(msg_status)})
            if msg_status["error"] and attempt < 3:
                attempt += 1
                error_chat_ids = [err["chat_id"] for err in msg_status["error"]]
                send_msg(token= token, group_chat_ids= error_chat_ids, msg_text= msg_text, db= db,\
                        alert_obj= alert_obj, attempt= attempt,query_obj= query_obj)
        except Exception as e:
            exception_template = f'''Traceback {type(e).__name__}: {e}, File {__file__}, Error on line {sys.exc_info()[-1].tb_lineno}\n'''
            print(exception_template)
            msg_status["error"].append({"chat_id": chat_id, "result": exception_template})
            if attempt == 0:
                query_obj.update(db= db, db_obj= alert_obj , obj_in={"alert_status": str(msg_status)})
            else:
                query_obj.update(db= db, db_obj= alert_obj , obj_in={"error_alert_status": str(msg_status)})
    else:
        error_note = """Required argument 'token' or 'group_chat_ids' is missing! Please provide the both argument.\n\nNOTE:- 'msg_text' is the required argument but if not provided then the default message will be send by system."""
        print(error_note)




if __name__ == "__main__":
    print("Running it as a script.")
    # chat_id = ["-1001941770969",]
    # test_grp_pms_bot = send_msg(token= settings.TELEGRAM_PMS_BOT_TOKEN, group_chat_ids= chat_id)

"""Test the following bug:-
if None and true:
    print("A")
else:
    print("B")
    
Code should raise error because word "true" is not define in python.
"""