"""
Poll Databricks for failed job runs.
"""

from datetime import datetime, timedelta
from typing import List, Dict
import requests
import structlog

logger = structlog.get_logger(__name__)


class DatabricksPoller:
    """Polls Databricks Jobs API for failed runs."""
    
    def __init__(self, workspace_url: str, token: str):
        self.workspace_url = workspace_url.rstrip('/')
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        logger.info("Databricks poller initialized", workspace=workspace_url)
    
    def get_recent_failures(self, lookback_minutes: int = 5) -> List[Dict]:
        """Get job runs that failed in the last N minutes."""
        logger.info("Polling Databricks for failures", lookback_minutes=lookback_minutes)
        
        # Calculate time window (Databricks uses milliseconds)
        end_ms = int(datetime.utcnow().timestamp() * 1000)
        start_ms = int((datetime.utcnow() - timedelta(minutes=lookback_minutes)).timestamp() * 1000)
        
        try:
            response = requests.get(
                f"{self.workspace_url}/api/2.1/jobs/runs/list",
                headers=self.headers,
                params={
                    "start_time_from": start_ms,
                    "start_time_to": end_ms,
                    "limit": 100
                },
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            # Filter for failed runs
            runs = data.get("runs", [])
            failed_runs = [
                run for run in runs
                if run.get("state", {}).get("result_state") == "FAILED"
            ]
            
            events = [self._convert_to_event(run) for run in failed_runs]
            
            logger.info("Databricks polling complete", failures_found=len(events))
            return events
            
        except Exception as e:
            logger.error("Failed to query Databricks", error=str(e))
            return []
    
    def _convert_to_event(self, run: Dict) -> Dict:
        """Convert Databricks job run to standardized event format."""
        job_id = run.get("job_id", "unknown")
        job_name = f"job_{job_id}"
        start_time = datetime.fromtimestamp(run.get("start_time", 0) / 1000.0)
        
        return {
            "event_id": f"evt_{start_time.strftime('%Y%m%d_%H%M%S')}",
            "event_type": "databricks_job_failure",
            "timestamp": start_time.isoformat() + "Z",
            "resource_id": f"databricks-job:{job_name}",
            "resource_name": job_name,
            "resource_type": "databricks_job",
            "status": "Failed",
            "error_log": run.get("state", {}).get("state_message", "Unknown error"),
            "run_id": str(run.get("run_id")),
            "metadata": {
                "job_id": job_id,
                "notebook_path": run.get("task", {}).get("notebook_task", {}).get("notebook_path")
            }
        }