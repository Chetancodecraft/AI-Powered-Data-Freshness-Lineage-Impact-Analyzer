"""
Azure Function entry point for impact analyzer.
"""

import azure.functions as func
import logging
import os
import sys

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.orchestrator import Orchestrator

app = func.FunctionApp()


@app.timer_trigger(schedule="0 */5 * * * *", arg_name="timer", run_on_startup=False)
def impact_analyzer_timer(timer: func.TimerRequest) -> None:
    """
    Timer-triggered function (runs every 5 minutes).
    
    Args:
        timer: Timer context
    """
    logging.info("Impact analyzer triggered by timer")
    
    # Initialize orchestrator
    config = {
        "azure_subscription_id": os.getenv("AZURE_SUBSCRIPTION_ID"),
        "adf_resource_group": os.getenv("ADF_RESOURCE_GROUP"),
        "adf_factory_name": os.getenv("ADF_FACTORY_NAME"),
        "databricks_workspace_url": os.getenv("DATABRICKS_WORKSPACE_URL"),
        "databricks_token": os.getenv("DATABRICKS_TOKEN"),
        "lineage_config_path": "config/lineage.yaml",
        "sla_config_path": "config/sla_config.yaml",
        "rca_prompts_path": "config/rca_prompts.yaml",
        "teams_webhook_url": os.getenv("TEAMS_WEBHOOK_URL"),
        "storage_account_name": os.getenv("STORAGE_ACCOUNT_NAME"),
        "storage_container_name": os.getenv("STORAGE_CONTAINER_NAME")
    }
    
    orchestrator = Orchestrator(config)
    
    # Poll and analyze
    orchestrator.poll_and_analyze(lookback_minutes=5)
    
    logging.info("Impact analyzer completed successfully")


@app.route(route="analyze", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def impact_analyzer_http(req: func.HttpRequest) -> func.HttpResponse:
    """
    HTTP-triggered function for manual analysis.
    
    Args:
        req: HTTP request with failure event JSON
        
    Returns:
        HTTP response with impact report
    """
    logging.info("Impact analyzer triggered by HTTP request")
    
    try:
        # Parse event from request body
        event = req.get_json()
        
        # Initialize orchestrator
        config = {
            "azure_subscription_id": os.getenv("AZURE_SUBSCRIPTION_ID"),
            "adf_resource_group": os.getenv("ADF_RESOURCE_GROUP"),
            "adf_factory_name": os.getenv("ADF_FACTORY_NAME"),
            "databricks_workspace_url": os.getenv("DATABRICKS_WORKSPACE_URL"),
            "databricks_token": os.getenv("DATABRICKS_TOKEN"),
            "lineage_config_path": "config/lineage.yaml",
            "sla_config_path": "config/sla_config.yaml",
            "rca_prompts_path": "config/rca_prompts.yaml",
            "teams_webhook_url": os.getenv("TEAMS_WEBHOOK_URL"),
            "storage_account_name": os.getenv("STORAGE_ACCOUNT_NAME"),
            "storage_container_name": os.getenv("STORAGE_CONTAINER_NAME")
        }
        
        orchestrator = Orchestrator(config)
        
        # Run analysis
        impact_report = orchestrator.run_impact_analysis(event)
        
        return func.HttpResponse(
            body=impact_report,
            mimetype="application/json",
            status_code=200
        )
        
    except Exception as e:
        logging.error(f"Error processing request: {str(e)}")
        return func.HttpResponse(
            body=f"Error: {str(e)}",
            status_code=500
        )