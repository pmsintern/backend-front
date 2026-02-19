from Cryptodome.Cipher import AES
from Cryptodome.Random import get_random_bytes
from base64 import urlsafe_b64decode,urlsafe_b64encode
import requests, sys, re
from typing import Union, List

from app.core.config import settings

GCM_IV_LENGTH = 12
GCM_TAG_LENGTH_BYTES = 16
GIVEN_KEY = "QOahfcdo98NLjYJuhP4-VKigx51NkUETsKlIu9uXZFY"


queryString = """method=SendMessage&send_to=919XXXXXXXXX&msg=
This%20is%20a%20test%20message&msg_type=TEXT&auth_scheme=plain&password=password&v=1.1
&format=text"""


def decode_b64_key(str_key):
    #utility method that checks for padding before decoding the key
    byte_key = bytes(str_key,'utf-8')
    missing_padding = 4-len(byte_key)% 4 
    if missing_padding:
        byte_key += b'=' * missing_padding 
    return urlsafe_b64decode(byte_key)


def encrypt(str_text):
    #initialization vector/nonce
    nonce = get_random_bytes(GCM_IV_LENGTH)
    #decoding base64 key to byte array
    decodedKey = decode_b64_key(GIVEN_KEY)#urlsafe_b64decode(GIVEN_KEY)

    #converting original text to byte array
    bytes_text = bytes(str_text,'utf-8')
    #Initializing Cipher AES/GCM/NoPadding
    cipher = AES.new(decodedKey,AES.MODE_GCM,nonce=nonce,mac_len=GCM_TAG_LENGTH_BYTES)
    #carrying out encryption
    ciphertext, tag = cipher.encrypt_and_digest(bytes_text)
    finalbytesbuffer =b"".join([nonce,ciphertext, tag])

    #converting bytearray to url safe base64 format
    return(urlsafe_b64encode(finalbytesbuffer).decode('utf-8'))
# print(encrypt(queryString))


def send_whatapp_msg(
    send_to: str, template_body: str,
    content: List[Union[str, int, float]],
    template_header: str = 'Deven Choksey | Research',
    template_footer: str = 'Deven Choksey',
):
    try:
        gupshup_api = settings.GUPSHUP_API
        msg_string = settings.GUPSHUP_MSG_QUERY_STR
        opt_in_query = settings.GUPSHUP_OPT_IN_QUERY_STR
        for idx, ele in enumerate(content):
            template_body = template_body.replace(f'content_{idx+1}', str(ele)) 
        print(template_body)
        opt_in_url = gupshup_api + opt_in_query.replace('passwd', settings.GUPSHUP_PASSWORD).replace('mobile', send_to)
        opt_in_response = requests.get(opt_in_url)
        print(opt_in_response)
        msg_url = gupshup_api + msg_string.replace('passwd', settings.GUPSHUP_PASSWORD).replace('mobile', send_to)\
            .replace('msg_body', template_body).replace('msg_header', template_header).replace('msg_footer', template_footer)
        
        response = requests.post(msg_url)
    except Exception as e:
        response = f'''Traceback {type(e).__name__}: {e}, File {__file__}, Error on line {sys.exc_info()[-1].tb_lineno}\n'''
        print(response)
    finally:
        print(response.json)
        return response
    