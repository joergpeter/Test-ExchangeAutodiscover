import os, sys, json
import logging
import argparse
import pwinput
from datetime import datetime
from lxml import etree
from pathlib import Path
from exchangelib import Credentials, Account, DELEGATE, IMPERSONATION



app_path = os.path.dirname(os.path.abspath(sys.argv[0]))
config_file_path = os.path.join(app_path, 'config.json')
file_path = Path(config_file_path)
if file_path.is_file():
    with open(config_file_path, 'r') as f:
        config = json.load(f)


def get_args():
    
    args = None

    parser = argparse.ArgumentParser(prog="Test-ExchangeAutodiscovery", description="will mimic Outlooks Autodiscovery")
    
    parser.add_argument('-e', '--email', type=str, required=True, help='enter the primary smtp address')
    parser.add_argument('-u', '--username', type=str, required=False, help='enter the username (default=email)')
    parser.add_argument('-p', '--password', type=str, required=False, help='enter the password')
    parser.add_argument('-t', '--access_type', type=str, required=False, default="delegate", help='delegate or impersonation')
    parser.add_argument('-c', '--config', type=str, required=False, help='Full Path to config.json File')
    parser.add_argument('-l', '--log_folder', type=str, required=False, help='Enter the Log Folder Path')

    args = parser.parse_args()

    return args



if __name__ == '__main__':

    args = get_args()

    if args.username == None:
        args.username = args.email
    #print(type(args))
    print(f"username: {args.username}")
    if args.password == None:
        password = pwinput.pwinput(prompt="enter your password: ")
    else:
        password = args.password

    credentials = Credentials(
        username=args.username,
        password=password
    )
    
    log_file_name = (f'Test-ExchangeAutodiscover-{str(datetime.now().strftime("%Y%m%d-%H%M%S"))}.log')
    log_file_path = os.path.join(app_path, log_file_name)
    logging.basicConfig(
        filename=log_file_path,
        format='%(asctime)s - %(levelname)s - %(message)s',
        filemode='a'
    )
    logging.getLogger('exchangelib').setLevel(logging.DEBUG)
    try:
        account = Account(
            primary_smtp_address = args.email,
            credentials=credentials,
            autodiscover=True,
            access_type=DELEGATE # or IMPERSONATION if you have the rights
        )
        print("Autodiscover successful!")
        if account.ad_response:
            xml_string = etree.tostring(account.ad_response.root, pretty_print=True, encoding='unicode')
            print("\n--- Autodiscover XML Response ---")
            print(xml_string)

    except Exception as e:
        print(f"Autodiscover failed: {e}")

