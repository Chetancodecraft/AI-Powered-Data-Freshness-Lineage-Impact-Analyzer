#!/bin/bash

# Azure Function deployment script

set -e

echo "=== Deploying Data Freshness Analyzer ==="

# Variables
RESOURCE_GROUP="rg-data-platform"
FUNCTION_APP_NAME="func-data-freshness-analyzer"
STORAGE_ACCOUNT="stdatafreshness"
LOCATION="eastus"

# Create resource group
echo "Creating resource group..."
az group create --name $RESOURCE_GROUP --location $LOCATION

# Create storage account
echo "Creating storage account..."
az storage account create \
  --name $STORAGE_ACCOUNT \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION \
  --sku Standard_LRS

# Create function app
echo "Creating function app..."
az functionapp create \
  --name $FUNCTION_APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --storage-account $STORAGE_ACCOUNT \
  --consumption-plan-location $LOCATION \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4

# Set environment variables
echo "Configuring app settings..."
az functionapp config appsettings set \
  --name $FUNCTION_APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --settings \
    AZURE_SUBSCRIPTION_ID="$AZURE_SUBSCRIPTION_ID" \
    ADF_RESOURCE_GROUP="$ADF_RESOURCE_GROUP" \
    ADF_FACTORY_NAME="$ADF_FACTORY_NAME" \
    DATABRICKS_WORKSPACE_URL="$DATABRICKS_WORKSPACE_URL" \
    DATABRICKS_TOKEN="$DATABRICKS_TOKEN" \
    TEAMS_WEBHOOK_URL="$TEAMS_WEBHOOK_URL" \
    STORAGE_ACCOUNT_NAME="$STORAGE_ACCOUNT_NAME" \
    STORAGE_CONTAINER_NAME="incidents" \
    AZURE_OPENAI_ENDPOINT="$AZURE_OPENAI_ENDPOINT" \
    AZURE_OPENAI_API_KEY="$AZURE_OPENAI_API_KEY" \
    AZURE_OPENAI_DEPLOYMENT="gpt-4o-mini"

# Deploy function code
echo "Deploying function code..."
func azure functionapp publish $FUNCTION_APP_NAME

echo "=== Deployment complete ==="
echo "Function App URL: https://$FUNCTION_APP_NAME.azurewebsites.net"