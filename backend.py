import os

# Enforce AWS dummy keys right at the entry point
os.environ["AWS_ACCESS_KEY_ID"] = "mock_key"
os.environ["AWS_SECRET_ACCESS_KEY"] = "mock_secret"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"

import boto3
from datetime import datetime
import random

s3_client = boto3.client('s3')
db_client = boto3.client('dynamodb')

def initialize_cloud_infrastructure():
    try:
        s3_client.create_bucket(Bucket="my-profile-pictures-bucket")
    except Exception:
        pass
        
    try:
        db_client.create_table(
            TableName='MediaLogbook',
            KeySchema=[{'AttributeName': 'ImageName', 'KeyType': 'HASH'}],
            AttributeDefinitions=[{'AttributeName': 'ImageName', 'AttributeType': 'S'}],
            BillingMode='PAY_PER_REQUEST'
        )
    except Exception:
        pass

# ATTENTION: This line MUST include user_id="Bhanu_Reddy"
def process_user_upload(file_name, file_bytes, user_id="Bhanu_Reddy", *args, **kwargs):
    # Accept flexible positional/keyword args so callers can pass user_id
    # either positionally or as a keyword without causing a TypeError.
    if 'user_id' in kwargs:
        user_id = kwargs['user_id']
    elif args:
        # If an extra positional argument was provided, treat it as user_id
        user_id = args[0]

    s3_client.put_object(Bucket="my-profile-pictures-bucket", Key=file_name, Body=file_bytes)
    
    # Check filename string tokens to evaluate dynamic simulation verdicts
    if any(word in file_name.lower() for word in ["bad", "nsfw", "violence", "adult"]):
        ai_confidence = random.uniform(88.0, 99.9)
        ai_verdict = "UNSAFE"
    elif any(word in file_name.lower() for word in ["check", "review", "suspect"]):
        ai_confidence = random.uniform(52.0, 71.5)
        ai_verdict = "UNCERTAIN"
    else:
        ai_confidence = random.uniform(92.0, 100.0)
        ai_verdict = "SAFE"
        
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    processing_latency = f"{random.randint(18, 54)}ms"
    
    if ai_verdict == "UNSAFE":
        status = "REJECTED"
        s3_client.delete_object(Bucket="my-profile-pictures-bucket", Key=file_name)
    elif ai_verdict == "UNCERTAIN":
        status = "PENDING_MANUAL_REVIEW"
    else:
        status = "APPROVED"
        
    db_client.put_item(
        TableName='MediaLogbook',
        Item={
            'ImageName': {'S': file_name},
            'Timestamp': {'S': timestamp},
            'Status': {'S': status},
            'Confidence': {'S': f"{ai_confidence:.2f}%"},
            'Latency': {'S': processing_latency},
            'UserID': {'S': user_id}
        }
    )
    return status

def update_log_status(file_name, new_status):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db_client.update_item(
        TableName='MediaLogbook',
        Key={'ImageName': {'S': file_name}},
        UpdateExpression="SET #st = :s, Timestamp = :t",
        ExpressionAttributeNames={'#st': 'Status'},
        ExpressionAttributeValues={':s': {'S': new_status}, ':t': {'S': timestamp}}
    )
    if new_status == "REJECTED":
        try:
            s3_client.delete_object(Bucket="my-profile-pictures-bucket", Key=file_name)
        except Exception:
            pass

def fetch_audit_logs():
    try:
        history = db_client.scan(TableName='MediaLogbook')
        return history.get('Items', [])
    except Exception:
        return []