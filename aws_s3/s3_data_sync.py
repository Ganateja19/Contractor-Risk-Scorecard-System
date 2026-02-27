import argparse
import logging
import os
import sys

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Configure standard logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('S3DataSync')

def get_s3_client(region_name='us-east-1'):
    """Initialize and return a boto3 S3 client."""
    try:
        s3 = boto3.client('s3', region_name=region_name)
        return s3
    except NoCredentialsError:
        logger.error("AWS credentials not found. Please run 'aws configure'.")
        sys.exit(1)

def upload_file_to_s3(file_path: str, bucket: str, object_name: str = None) -> bool:
    """
    Upload a file to an AWS S3 bucket.
    
    Args:
        file_path (str): Local path to the file to upload.
        bucket (str): The target S3 bucket name.
        object_name (str): S3 object name. If not specified then file_path is used.
    
    Returns:
        bool: True if file was uploaded, else False.
    """
    if object_name is None:
        object_name = os.path.basename(file_path)

    s3_client = get_s3_client()
    try:
        logger.info(f"Uploading {file_path} to s3://{bucket}/{object_name}")
        s3_client.upload_file(file_path, bucket, object_name)
        logger.info("Upload Successful.")
        return True
    except ClientError as e:
        logger.error(f"Failed to upload file due to S3 client error: {e}")
        return False
    except FileNotFoundError:
        logger.error(f"The file {file_path} was not found.")
        return False

def download_file_from_s3(bucket: str, object_name: str, file_path: str) -> bool:
    """
    Download a file from an S3 bucket.
    
    Args:
        bucket (str): The S3 bucket name.
        object_name (str): The S3 object name to download.
        file_path (str): The local path where the file will be saved.
        
    Returns:
        bool: True if downloaded successfully, else False.
    """
    s3_client = get_s3_client()
    try:
        logger.info(f"Downloading s3://{bucket}/{object_name} to {file_path}")
        s3_client.download_file(bucket, object_name, file_path)
        logger.info("Download Successful.")
        return True
    except ClientError as e:
        if e.response['Error']['Code'] == "404":
            logger.error(f"The object {object_name} does not exist in bucket {bucket}.")
        else:
            logger.error(f"Failed to download file due to S3 client error: {e}")
        return False

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Sync Contractor Risk Scorecard Data with AWS S3")
    parser.add_argument('action', choices=['upload', 'download'], help="Action to perform: 'upload' or 'download'")
    parser.add_argument('--bucket', required=True, help="Target S3 Bucket Name")
    parser.add_argument('--local-file', required=True, help="Path to local file")
    parser.add_argument('--s3-key', required=True, help="Path/Key string in S3")
    
    args = parser.parse_args()
    
    if args.action == 'upload':
        upload_file_to_s3(args.local_file, args.bucket, args.s3_key)
    elif args.action == 'download':
        # Ensure the target local directory exists
        os.makedirs(os.path.dirname(os.path.abspath(args.local_file)), exist_ok=True)
        download_file_from_s3(args.bucket, args.s3_key, args.local_file)
