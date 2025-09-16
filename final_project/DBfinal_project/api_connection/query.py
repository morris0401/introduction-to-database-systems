import json
import os
import psycopg2
from google.cloud import storage

def upload_to_gcs(json_data, bucket_name, object_name):
    client = storage.Client()

    bucket = client.bucket(bucket_name)

    json_bytes = json_data.encode('utf-8')

    blob = bucket.blob(object_name)

    blob.upload_from_string(json_bytes, content_type='application/json')

    gcs_url = f'https://storage.googleapis.com/{bucket_name}/{object_name}'

    return {
        "statusCode": 200,
        "body": json.dumps({"gcs_url": gcs_url})
    }

def lambda_handler(event, context):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "magnetic-planet-410419-b0b1cad3111e.json"

    connection = psycopg2.connect(
        host='project-database.chn9q5jlovah.us-east-1.rds.amazonaws.com',
        database='project',
        user='postgres',
        password='goproject'
    )
    
    cursor = connection.cursor()

    query = event['queryStringParameters']['requests']

    cursor.execute(query)
    results = cursor.fetchall()
    print(results)

    cursor.close()
    connection.close()

    json_data = json.dumps(results)

    bucket_name = 'nycu_bucket'
    object_name = 'query.json'

    return upload_to_gcs(json_data, bucket_name, object_name)
