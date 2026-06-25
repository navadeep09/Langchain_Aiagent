from utils import _get_connect_client, _get_instance_id
from typing import Optional, Dict, Any

def get_amazon_connect_hours_of_operation(hoursOfOperationName: str, instanceAlias: Optional[str] = None) -> Dict[str, Any]:
    """
    Fetch an Amazon Connect hours of operation by its exact name.

    Args:
        hoursOfOperationName: The exact name of the hours of operation to retrieve.
        instanceAlias: Optional alias of the Amazon Connect instance.
                       If not provided, will use CONNECT_INSTANCE_ID or CONNECT_INSTANCE_ALIAS env vars.

    Returns:
        A dictionary containing hours of operation details:
        - hoursOfOperationId: The identifier of the hours of operation
        - name: The name of the hours of operation
        - description: The description of the hours of operation
        - timeZone: The time zone of the hours of operation
        - config: The configuration details (daily/weekly schedule)
        - hoursOfOperationArn: The Amazon Resource Name (ARN) of the hours of operation
        If the hours of operation is not found, returns an error dict with key 'error'.
    """
    try:
        client = _get_connect_client()
        instance_id = _get_instance_id(client, instanceAlias)

        # List hours of operations (paginated)
        paginator = client.get_paginator('list_hours_of_operations')
        hours_of_operation_summary = None
        for page in paginator.paginate(InstanceId=instance_id):
            for summary in page.get('HoursOfOperationSummaryList', []):
                if summary.get('Name') == hoursOfOperationName:
                    hours_of_operation_summary = summary
                    break
            if hours_of_operation_summary:
                break

        if not hours_of_operation_summary:
            return {
                "error": f"Hours of operation '{hoursOfOperationName}' not found in instance {instance_id}"
            }

        # Describe the hours of operation to get full details
        hours_of_operation_details = client.describe_hours_of_operation(
            InstanceId=instance_id,
            HoursOfOperationId=hours_of_operation_summary['Id']
        )
        hours_of_operation = hours_of_operation_details['HoursOfOperation']

        return {
            "hoursOfOperationId": hours_of_operation['Id'],
            "name": hours_of_operation['Name'],
            "description": hours_of_operation.get('Description', ""),
            "timeZone": hours_of_operation['TimeZone'],
            "config": hours_of_operation['Config'],
            "hoursOfOperationArn": hours_of_operation['HoursOfOperationArn']
        }

    except Exception as e:
        return {"error": str(e)}