from utils import _get_connect_client, _get_instance_id
from typing import Optional, Dict, Any, List

def get_amazon_connect_realtime_metrics(
    instanceAlias: Optional[str] = None,
    filters: Optional[Dict[str, Any]] = None,
    groupings: Optional[List[str]] = None,
    metrics: Optional[List[Dict[str, Any]]] = None,
    channel: str = "VOICE"
) -> Dict[str, Any]:
    """
    Fetch real-time metrics from Amazon Connect.

    Args:
        instanceAlias: Optional alias of the Amazon Connect instance.
                       If not provided, will use CONNECT_INSTANCE_ID or CONNECT_INSTANCE_ALIAS env vars.
        filters: Optional filters to apply (e.g., {'Queues': ['queue-id-1', 'queue-id-2']})
        groupings: Optional grouping of metrics (e.g., ['QUEUE', 'AGENT_GROUP'])
        metrics: Optional list of metrics to retrieve. Each metric is a dict with:
                - Name: The metric name (e.g., 'AGENTS_ONLINE', 'CONTACTS_IN_QUEUE')
                - Unit: The unit (e.g., 'COUNT', 'SECONDS')
                - Statistics: The statistics to return (e.g., ['SUM', 'MAX', 'AVG'])
        channel: The channel to filter metrics for (default: 'VOICE').
                Valid values: 'VOICE', 'CHAT', 'TASK'

    Returns:
        A dictionary containing the real-time metrics data:
        - MetricResults: A list of metric results
        - DataTimestamp: The timestamp of the data
        - ApproximateCount: Approximate number of records returned
        If an error occurs, returns an error dict with key 'error'.

    Note: If filters, groupings, or metrics are not provided, sensible defaults will be used
    to return a broad set of queue-level metrics.
    """
    try:
        client = _get_connect_client()
        instance_id = _get_instance_id(client, instanceAlias)

        # Set default filters if none provided (get all queues)
        if filters is None:
            # Get all queue IDs to filter by
            paginator = client.get_paginator('list_queues')
            queue_ids = []
            for page in paginator.paginate(InstanceId=instance_id, QueueTypes=['STANDARD']):
                for queue in page.get('QueueSummaryList', []):
                    queue_ids.append(queue['Id'])
            filters = {'Queues': queue_ids} if queue_ids else {}

        # Set default groupings if none provided
        if groupings is None:
            groupings = ['QUEUE']

        # Set default metrics if none provided (common real-time metrics)
        if metrics is None:
            metrics = [
                {
                    'Name': 'AGENTS_ONLINE',
                    'Unit': 'COUNT',
                    'Statistics': ['SUM']
                },
                {
                    'Name': 'CONTACTS_IN_QUEUE',
                    'Unit': 'COUNT',
                    'Statistics': ['SUM']
                },
                {
                    'Name': 'CONTACTS_SOLVED',
                    'Unit': 'COUNT',
                    'Statistics': ['SUM']
                },
                {
                    'Name': 'OLDEST_CONTACT_AGE',
                    'Unit': 'SECONDS',
                    'Statistics': ['MAX']
                },
                {
                    'Name': 'SERVICE_LEVEL',
                    'Unit': 'PERCENT',
                    'Statistics': ['AVG']
                }
            ]

        # Get current metric data
        response = client.get_current_metric_data(
            InstanceId=instance_id,
            Filters=filters,
            Groupings=groupings,
            Metrics=metrics,
            Channel=channel
        )

        return {
            "MetricResults": response.get('MetricResults', []),
            "DataTimestamp": response.get('DataTimestamp'),
            "ApproximateCount": response.get('ApproximateCount')
        }

    except Exception as e:
        return {"error": str(e)}