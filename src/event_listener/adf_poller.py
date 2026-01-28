"""
Poll Azure Data Factory for failed pipeline runs.
"""

from datetime import datetime, timedelta
from typing import List, Dict
from azure.identity import DefaultAzureCredential
from azure.mgmt.datafactory import DataFactoryManagementClient
import structlog
import os

logger = structlog.get_logger(__name__)


class ADFPoller:
    """Polls ADF for failed pipeline runs."""
    
    def __init__(
        self,
        subscription_id: str,
        resource_group: str,
        factory_name: str
    ):
        self.subscription_id = subscription_id
        self.resource_group = resource_group
        self.factory_name = factory_name
        
        # Initialize ADF client
        credential = DefaultAzureCredential()
        self.client = DataFactoryManagementClient(
            credential=credential,
            subscription_id=subscription_id
        )
        
        logger.info(
            "ADF poller initialized",
            factory=factory_name
        )
    
    def get_recent_failures(self, lookback_minutes: int = 5) -> List[Dict]:
        """Get pipeline runs that failed in the last N minutes."""
        logger.info("Polling ADF for failures", lookback_minutes=lookback_minutes)
        
        # Calculate time window
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(minutes=lookback_minutes)
        
        try:
            runs = self.client.pipeline_runs.query_by_factory(
                resource_group_name=self.resource_group,
                factory_name=self.factory_name,
                filter_parameters={
                    "lastUpdatedAfter": start_time.isoformat() + "Z",
                    "lastUpdatedBefore": end_time.isoformat() + "Z",
                    "filters": [{
                        "operand": "Status",
                        "operator": "Equals",
                        "values": ["Failed"]
                    }]
                }
            )
            
            # Convert to standardized events
            events = [self._convert_to_event(run) for run in runs.value]
            
            logger.info("ADF polling complete", failures_found=len(events))
            return events
            
        except Exception as e:
            logger.error("Failed to query ADF", error=str(e))
            return []
    
    def _convert_to_event(self, run) -> Dict:
        """Convert ADF pipeline run to standardized event format."""
        error_message = getattr(run, 'message', "Unknown error") or "Unknown error"
        
        return {
            "event_id": f"evt_{run.run_start.strftime('%Y%m%d_%H%M%S')}",
            "event_type": "adf_pipeline_failure",
            "timestamp": run.run_start.isoformat() + "Z",
            "resource_id": f"adf-pipeline:{run.pipeline_name}",
            "resource_name": run.pipeline_name,
            "resource_type": "adf_pipeline",
            "status": run.status,
            "error_log": error_message,
            "run_id": run.run_id,
            "metadata": {
                "factory": self.factory_name,
                "run_start": run.run_start.isoformat() + "Z"
            }
        }