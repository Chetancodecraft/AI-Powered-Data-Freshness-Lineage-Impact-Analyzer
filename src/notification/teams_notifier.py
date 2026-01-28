"""
Send Teams notifications via webhooks.
"""

from typing import Dict, List
import requests
import structlog
import os

logger = structlog.get_logger(__name__)


class TeamsNotifier:
    """Sends formatted alerts to Microsoft Teams."""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
        logger.info("Teams notifier initialized")
    
    def send_impact_alert(self, impact_report: Dict) -> bool:
        """
        Send impact report as Teams card.
        
        Args:
            impact_report: Impact report dictionary
            
        Returns:
            True if successful, False otherwise
        """
        # Determine severity
        risk_score = impact_report.get("freshness_risk_score", 0.0)
        
        if risk_score >= 0.8:
            color = "FF0000"  # Red
            icon = "🔴"
            severity = "CRITICAL"
        elif risk_score >= 0.5:
            color = "FFA500"  # Orange
            icon = "⚠️"
            severity = "WARNING"
        else:
            color = "0078D7"  # Blue
            icon = "ℹ️"
            severity = "INFO"
        
        # Build impacted reports list
        reports = impact_report.get("impacted", {}).get("powerbi_reports", [])
        report_names = [r["name"] for r in reports[:3]]  # Max 3
        if len(reports) > 3:
            report_names.append(f"...and {len(reports) - 3} more")
        
        # Build Teams card
        card = {
            "@type": "MessageCard",
            "@context": "https://schema.org/extensions",
            "themeColor": color,
            "title": f"{icon} Data Freshness Alert: {severity}",
            "summary": f"{impact_report.get('failure_type')} in {impact_report.get('root_activity')}",
            "sections": [
                {
                    "activityTitle": "Impact Summary",
                    "activitySubtitle": impact_report.get("incident_id"),
                    "facts": [
                        {
                            "name": "Failure Type",
                            "value": impact_report.get("failure_type")
                        },
                        {
                            "name": "Risk Score",
                            "value": f"{risk_score:.2f}"
                        },
                        {
                            "name": "Failed Resource",
                            "value": impact_report.get("root_activity")
                        },
                        {
                            "name": "Impacted Reports",
                            "value": ", ".join(report_names) if report_names else "None"
                        }
                    ],
                    "text": f"**Root Cause:**\n\n{impact_report.get('rca_summary', 'Unknown')}"
                },
                {
                    "activityTitle": "📋 Suggested Actions",
                    "text": "\n".join([f"• {fix}" for fix in impact_report.get("suggested_fixes", [])])
                }
            ],
            "potentialAction": [
                {
                    "@type": "OpenUri",
                    "name": "View Pipeline Run",
                    "targets": [
                        {
                            "os": "default",
                            "uri": impact_report.get("links", {}).get("adf_run", "#")
                        }
                    ]
                },
                {
                    "@type": "OpenUri",
                    "name": "View Lineage",
                    "targets": [
                        {
                            "os": "default",
                            "uri": impact_report.get("links", {}).get("lineage_graph", "#")
                        }
                    ]
                }
            ]
        }
        
        try:
            response = requests.post(
                self.webhook_url,
                json=card,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            response.raise_for_status()
            
            logger.info(
                "Teams alert sent successfully",
                incident_id=impact_report.get("incident_id"),
                severity=severity
            )
            
            return True
            
        except Exception as e:
            logger.error(
                "Failed to send Teams alert",
                error=str(e),
                incident_id=impact_report.get("incident_id")
            )
            return False


# Example usage
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    notifier = TeamsNotifier(os.getenv("TEAMS_WEBHOOK_URL"))
    
    # Mock impact report
    mock_report = {
        "incident_id": "inc_20250128_1200",
        "root_activity": "adf-pipeline:net_sales_etl",
        "failure_type": "SchemaDrift",
        "rca_summary": "Pipeline failed due to schema drift in upstream data source.",
        "freshness_risk_score": 0.85,
        "impacted": {
            "powerbi_reports": [
                {"name": "Finance Executive Dashboard"},
                {"name": "AP Daily Close"}
            ]
        },
        "suggested_fixes": [
            "Update transform to include new column",
            "Coordinate with upstream team"
        ],
        "links": {
            "adf_run": "https://portal.azure.com/...",
            "lineage_graph": "https://portal.azure.com/..."
        }
    }
    
    success = notifier.send_impact_alert(mock_report)
    print(f"Alert sent: {success}")