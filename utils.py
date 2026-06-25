import boto3
import os
import sys
from typing import Optional, Dict, Any

def _get_connect_client():
    """Create and return a boto3 Connect client using default AWS credentials."""
    print("_get_connect_client called", file=sys.stderr)
    return boto3.client('connect')

def _get_instance_id(client, instance_alias: Optional[str]) -> str:
    """
    Determine the Amazon Connect instance ID from alias or environment.
    If instance_alias is provided, look it up.
    Otherwise, check environment variables.
    """
    if instance_alias:
        paginator = client.get_paginator('list_instances')
        for page in paginator.paginate():
            for instance_summary in page.get('InstanceSummaryList', []):
                if instance_summary.get('InstanceAlias') == instance_alias:
                    return instance_summary['Id']
        raise ValueError(f"No instance found with alias '{instance_alias}'")
    else:
        # Try environment variables
        instance_id = os.getenv('CONNECT_INSTANCE_ID')
        if instance_id:
            return instance_id
        instance_alias_env = os.getenv('CONNECT_INSTANCE_ALIAS')
        if instance_alias_env:
            # Look up by alias from env
            paginator = client.get_paginator('list_instances')
            for page in paginator.paginate():
                for instance_summary in page.get('InstanceSummaryList', []):
                    if instance_summary.get('InstanceAlias') == instance_alias_env:
                        return instance_summary['Id']
            raise ValueError(f"No instance found with alias from env '{instance_alias_env}'")
        raise ValueError(
            "Instance alias not provided and no CONNECT_INSTANCE_ID or CONNECT_INSTANCE_ALIAS environment variable set."
        )