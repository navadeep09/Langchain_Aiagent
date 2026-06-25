from utils import _get_connect_client, _get_instance_id
from typing import Optional, Dict, Any

def get_amazon_connect_queue(queueName: str, instanceAlias: Optional[str] = None) -> Dict[str, Any]:
    """
    Fetch an Amazon Connect queue by its exact name.

    Args:
        queueName: The exact name of the queue to retrieve.
        instanceAlias: Optional alias of the Amazon Connect instance.
                       If not provided, will use CONNECT_INSTANCE_ID or CONNECT_INSTANCE_ALIAS env vars.

    Returns:
        A dictionary containing queue details:
        - queueId: The identifier of the queue
        - name: The name of the queue
        - description: The description of the queue
        - queueArn: The Amazon Resource Name (ARN) of the queue
        - hoursOfOperationId: The hours of operation identifier
        - hoursOfOperationName: The name of the hours of operation
        - maxContacts: The maximum number of contacts that can be in the queue
        - outboundCallerIdName: The outbound caller ID name
        - outboundCallerIdNumberId: The outbound caller ID number identifier
        - outboundCallerIdNumberName: The name of the outbound caller ID number
        - status: The status of the queue (ENABLED/DISABLED)
        - tags: The tags associated with the queue
        If the queue is not found, returns an error dict with key 'error'.
    """
    try:
        client = _get_connect_client()
        instance_id = _get_instance_id(client, instanceAlias)

        # List queues (paginated)
        paginator = client.get_paginator('list_queues')
        queue_summary = None
        for page in paginator.paginate(InstanceId=instance_id, QueueTypes=['STANDARD']):
            for summary in page.get('QueueSummaryList', []):
                if summary.get('Name') == queueName:
                    queue_summary = summary
                    break
            if queue_summary:
                break

        if not queue_summary:
            return {
                "error": f"Queue '{queueName}' not found in instance {instance_id}"
            }

        # Describe the queue to get full details
        queue_details = client.describe_queue(
            InstanceId=instance_id,
            QueueId=queue_summary['Id']
        )
        queue = queue_details['Queue']

        # Get hours of operation name if set
        hours_of_operation_name = ""
        if queue.get('HoursOfOperationId'):
            try:
                hours_details = client.describe_hours_of_operation(
                    InstanceId=instance_id,
                    HoursOfOperationId=queue['HoursOfOperationId']
                )
                hours_of_operation_name = hours_details['HoursOfOperation']['Name']
            except Exception:
                # If we can't get the hours of operation details, just leave the name empty
                pass

        # Get outbound caller ID number name if set
        outbound_caller_id_number_name = ""
        if queue.get('OutboundCallerIdNumberId'):
            try:
                # Note: Connect doesn't have a direct "describe phone number" method for outbound caller ID
                # We'll leave this as the ID for now, or you could enhance this if needed
                outbound_caller_id_number_name = queue['OutboundCallerIdNumberId']  # Fallback to ID
            except Exception:
                pass

        return {
            "queueId": queue['Id'],
            "name": queue['Name'],
            "description": queue.get('Description', ""),
            "queueArn": queue['QueueArn'],
            "hoursOfOperationId": queue.get('HoursOfOperationId'),
            "hoursOfOperationName": hours_of_operation_name,
            "maxContacts": queue.get('MaxContacts'),
            "outboundCallerIdName": queue.get('OutboundCallerIdName', ""),
            "outboundCallerIdNumberId": queue.get('OutboundCallerIdNumberId'),
            "outboundCallerIdNumberName": outbound_caller_id_number_name,
            "status": queue.get('Status'),
            "tags": queue.get('Tags', {})
        }

    except Exception as e:
        return {"error": str(e)}