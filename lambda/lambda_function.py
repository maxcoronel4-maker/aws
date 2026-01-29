import json
import boto3
import base64
import mysql.connector
import os

# Initialize S3 client
s3 = boto3.client('s3')
BUCKET_NAME = 'your-bucket-name'

# RDS Configuration
DB_CONFIG = {
    'host': 'your-rds-endpoint',  # Replace with your RDS Endpoint Name
    'user': 'admin',
    'password': 'your-password',  # Replace with your master password
    'database': 'logs'
}


def log_activity(action, details):
    """Log activity without username - this is a technical demo"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        query = """
            INSERT INTO activity_logs (action, details)
            VALUES (%s, %s)
        """
        cursor.execute(query, (action, details))
        conn.commit()
    except Exception as e:
        print(f"Logging error: {str(e)}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def lambda_handler(event, context):
    try:
        # Get filename from path or query parameters
        if 'pathParameters' in event and event['pathParameters']:
            filename = event['pathParameters']['filename']
        elif 'queryStringParameters' in event and event['queryStringParameters']:
            filename = event['queryStringParameters']['filename']
        else:
            filename = event.get('filename')

        if not filename:
            raise ValueError("Filename is required")

        # Get object from S3
        response = s3.get_object(Bucket=BUCKET_NAME, Key=filename)

        # Read file content and encode in base64
        file_content = response['Body'].read()
        base64_content = base64.b64encode(file_content).decode('utf-8')

        # Log the download
        log_activity(
            action="FILE_DOWNLOAD",
            details=f"File downloaded: {filename}"
        )

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'filename': filename,
                'contentType': response['ContentType'],
                'content': base64_content  # NOT 'body'
            })
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': str(e)
            })
        }
