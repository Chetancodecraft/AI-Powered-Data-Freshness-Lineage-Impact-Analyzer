"""
Write impact reports to Azure Blob Storage.
"""

from typing import Dict
from azure.storage.blob import BlobServiceClient
from azure.identity import DefaultAzureCredential
import json
import structlog
import os

logger = structlog.get_logger(__name__)


class ReportWriter:
    """Writes impact reports to blob storage."""
    
    def __init__(
        self,
        storage_account_name: str,
        container_name: str
    ):
        self.container_name = container_name
        
        # Initialize blob client
        account_url = f"https://{storage_account_name}.blob.core.windows.net"
        credential = DefaultAzureCredential()
        
        self.blob_service_client = BlobServiceClient(
            account_url=account_url,
            credential=credential
        )
        
        logger.info(
            "Report writer initialized",
            storage_account=storage_account_name,
            container=container_name
        )
    
    def write_report(self, impact_report: Dict) -> str:
        """
        Write impact report as JSON to blob storage.
        
        Args:
            impact_report: Impact report dictionary
            
        Returns:
            Blob URL
        """
        incident_id = impact_report.get("incident_id")
        blob_name = f"incidents/{incident_id}/impact_report.json"
        
        try:
            # Get blob client
            blob_client = self.blob_service_client.get_blob_client(
                container=self.container_name,
                blob=blob_name
            )
            
            # Upload JSON
            json_data = json.dumps(impact_report, indent=2)
            blob_client.upload_blob(json_data, overwrite=True)
            
            # Get blob URL
            blob_url = blob_client.url
            
            logger.info(
                "Impact report written to blob",
                incident_id=incident_id,
                blob_url=blob_url
            )
            
            return blob_url
            
        except Exception as e:
            logger.error(
                "Failed to write report",
                error=str(e),
                incident_id=incident_id
            )
            return ""


# Example usage
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    writer = ReportWriter(
        storage_account_name=os.getenv("STORAGE_ACCOUNT_NAME"),
        container_name=os.getenv("STORAGE_CONTAINER_NAME")
    )
    
    # Mock report
    mock_report = {
        "incident_id": "inc_20250128_1200",
        "failure_type": "SchemaDrift",
        "rca_summary": "Test report"
    }
    
    url = writer.write_report(mock_report)
    print(f"Report URL: {url}")