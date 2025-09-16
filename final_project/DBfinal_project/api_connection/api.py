import requests
import pandas as pd
from google.cloud import storage
import os

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "magnetic-planet-410419-b0b1cad3111e.json"

def query(q):
    api_url = 'https://lugf6b98y1.execute-api.us-east-1.amazonaws.com/dev/resource3?requests='+q
    requests.get(api_url)
    
    storage_client = storage.Client()
    bucket = storage_client.bucket('nycu_bucket')
    blob = bucket.blob('query.json')
    with blob.open("r") as f:
        json_data = f.read()
    df = pd.read_json(json_data)
    print(df)
    return df

query("SELECT GAME_ID FROM games_details")