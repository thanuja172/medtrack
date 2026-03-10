"""
AWS SNS & DynamoDB Setup for Healthcare Application
Creates required AWS resources
"""

import boto3
import json
import os

# AWS Configuration
AWS_REGION = 'us-east-1'
AWS_ACCESS_KEY = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')

# Initialize AWS clients
sns = boto3.client(
    'sns',
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)

dynamodb = boto3.client(
    'dynamodb',
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)

def create_sns_topics():
    """Create SNS topics for healthcare notifications"""
    print("\n" + "="*60)
    print("Creating SNS Topics...")
    print("="*60 + "\n")
    
    topics = [
        'healthcare-appointment-reminders',
        'healthcare-medical-alerts',
        'healthcare-prescription-alerts'
    ]
    
    created_topics = {}
    
    for topic_name in topics:
        try:
            response = sns.create_topic(Name=topic_name)
            topic_arn = response['TopicArn']
            created_topics[topic_name] = topic_arn
            print(f"✓ Created topic: {topic_name}")
            print(f"  ARN: {topic_arn}\n")
        except Exception as e:
            print(f"✗ Error creating topic {topic_name}: {e}\n")
    
    return created_topics

def create_dynamodb_table():
    """Create DynamoDB table for medical records"""
    print("="*60)
    print("Creating DynamoDB Table...")
    print("="*60 + "\n")
    
    table_name = 'medical_records'
    
    try:
        response = dynamodb.create_table(
            TableName=table_name,
            KeySchema=[
                {
                    'AttributeName': 'user_id',
                    'KeyType': 'HASH'  # Partition key
                },
                {
                    'AttributeName': 'record_id',
                    'KeyType': 'RANGE'  # Sort key
                }
            ],
            AttributeDefinitions=[
                {
                    'AttributeName': 'user_id',
                    'AttributeType': 'S'
                },
                {
                    'AttributeName': 'record_id',
                    'AttributeType': 'S'
                },
                {
                    'AttributeName': 'created_at',
                    'AttributeType': 'S'
                }
            ],
            GlobalSecondaryIndexes=[
                {
                    'IndexName': 'created_at-index',
                    'KeySchema': [
                        {
                            'AttributeName': 'user_id',
                            'KeyType': 'HASH'
                        },
                        {
                            'AttributeName': 'created_at',
                            'KeyType': 'RANGE'
                        }
                    ],
                    'Projection': {
                        'ProjectionType': 'ALL'
                    },
                    'ProvisionedThroughput': {
                        'ReadCapacityUnits': 5,
                        'WriteCapacityUnits': 5
                    }
                }
            ],
            BillingMode='PAY_PER_REQUEST'  # On-demand pricing
        )
        
        print(f"✓ Created DynamoDB table: {table_name}")
        print(f"  Status: {response['TableDescription']['TableStatus']}\n")
        
        return True
    except dynamodb.exceptions.ResourceInUseException:
        print(f"✓ Table {table_name} already exists\n")
        return True
    except Exception as e:
        print(f"✗ Error creating table: {e}\n")
        return False

def list_sns_topics():
    """List all SNS topics"""
    print("="*60)
    print("Existing SNS Topics...")
    print("="*60 + "\n")
    
    try:
        response = sns.list_topics()
        
        if response['Topics']:
            for topic in response['Topics']:
                print(f"  - {topic['TopicArn']}")
        else:
            print("  No topics found")
        
        print()
    except Exception as e:
        print(f"✗ Error listing topics: {e}\n")

def list_dynamodb_tables():
    """List all DynamoDB tables"""
    print("="*60)
    print("Existing DynamoDB Tables...")
    print("="*60 + "\n")
    
    try:
        response = dynamodb.list_tables()
        
        if response['TableNames']:
            for table in response['TableNames']:
                print(f"  - {table}")
        else:
            print("  No tables found")
        
        print()
    except Exception as e:
        print(f"✗ Error listing tables: {e}\n")

def setup_sns_subscription(topic_arn, protocol, endpoint):
    """Subscribe to SNS topic"""
    print(f"Subscribing {protocol} to topic...")
    
    try:
        response = sns.subscribe(
            TopicArn=topic_arn,
            Protocol=protocol,
            Endpoint=endpoint
        )
        
        print(f"✓ Subscription ARN: {response['SubscriptionArn']}\n")
        return response['SubscriptionArn']
    except Exception as e:
        print(f"✗ Error subscribing: {e}\n")
        return None

def main():
    print("\n" + "="*60)
    print("AWS Healthcare Setup Script")
    print("="*60)
    
    # Check AWS credentials
    if not AWS_ACCESS_KEY or not AWS_SECRET_KEY:
        print("\n✗ AWS credentials not found!")
        print("  Set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables")
        return
    
    print(f"\nUsing region: {AWS_REGION}")
    
    # List existing resources
    list_sns_topics()
    list_dynamodb_tables()
    
    # Create new resources
    print("="*60)
    print("Creating New Resources...")
    print("="*60 + "\n")
    
    # Create SNS topics
    topics = create_sns_topics()
    
    # Create DynamoDB table
    create_dynamodb_table()
    
    # Print configuration
    print("="*60)
    print("Configuration to Add to app.py")
    print("="*60 + "\n")
    
    if topics:
        print("SNS Topic ARNs:")
        for name, arn in topics.items():
            print(f"  {name}:")
            print(f"    {arn}\n")
    
    print("\n✓ Setup Complete!")
    print("\nNext steps:")
    print("  1. Update SNS topic ARNs in app.py")
    print("  2. Set AWS credentials as environment variables")
    print("  3. Run: python app.py")

if __name__ == "__main__":
    main()
