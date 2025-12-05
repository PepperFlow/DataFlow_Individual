
# Configuration
RG="DataFlow"
ACR="de24contain24"
STORAGE="de24hrstorage999"
SHARE="data-warehouse"
LOCATION="swedencentral"
DNS_LABEL="de24-pete-dashboard" 

# Project names
DASHBOARD_NAME="pete-dashboard"
PIPELINE_NAME="pete-pipeline"
TAG="v2"

echo "Logging in to ACR..."
az acr login --name $ACR

echo "Building and pushing Docker images..."
# Pipeline
docker build --no-cache --platform linux/amd64 -t $ACR.azurecr.io/hr-pipeline:$TAG -f Dockerfile.pipeline .
docker push $ACR.azurecr.io/hr-pipeline:$TAG

# Dashboard
docker build --no-cache --platform linux/amd64 -t $ACR.azurecr.io/dashboard:$TAG -f Dockerfile.dashboard .
docker push $ACR.azurecr.io/dashboard:$TAG

echo "Creating File Share..."
az storage share create --name $SHARE --account-name $STORAGE

echo "Uploading database..."
az storage file upload --account-name $STORAGE --share-name $SHARE --source data_warehouse/job_ads_pipeline.duckdb

echo "Fetching storage keys..."
STORAGE_KEY=$(az storage account keys list --resource-group $RG --account-name $STORAGE --query "[0].value" --output tsv)

echo "Fetching ACR credentials..."
ACR_USERNAME=$(az acr credential show --name $ACR --query "username" --output tsv)
ACR_PASSWORD=$(az acr credential show --name $ACR --query "passwords[0].value" --output tsv)

echo "Deploying Dashboard ($DASHBOARD_NAME)..."
az container create \
  --resource-group $RG \
  --name $DASHBOARD_NAME \
  --image $ACR.azurecr.io/dashboard:$TAG \
  --os-type Linux \
  --cpu 1 \
  --memory 1.5 \
  --registry-username $ACR_USERNAME \
  --registry-password $ACR_PASSWORD \
  --dns-name-label $DNS_LABEL \
  --ports 8501 \
  --azure-file-volume-account-name $STORAGE \
  --azure-file-volume-account-key $STORAGE_KEY \
  --azure-file-volume-share-name $SHARE \
  --azure-file-volume-mount-path /mnt/data \
  --environment-variables DUCKDB_PATH=/mnt/data/job_ads_pipeline.duckdb \
  --location $LOCATION

echo "Deploying Pipeline ($PIPELINE_NAME)..."
az container create \
  --resource-group $RG \
  --name $PIPELINE_NAME \
  --image $ACR.azurecr.io/hr-pipeline:$TAG \
  --os-type Linux \
  --cpu 1 \
  --memory 1.5 \
  --registry-username $ACR_USERNAME \
  --registry-password $ACR_PASSWORD \
  --dns-name-label $DNS_LABEL-pipeline \
  --ports 3000 \
  --azure-file-volume-account-name $STORAGE \
  --azure-file-volume-account-key $STORAGE_KEY \
  --azure-file-volume-share-name $SHARE \
  --azure-file-volume-mount-path /data_warehouse \
  --environment-variables DUCKDB_PATH=/data_warehouse/job_ads_pipeline.duckdb \
  --location $LOCATION

echo "--------------------------------------------------"
echo "Deployment complete!"
echo "Dashboard: http://$DNS_LABEL.$LOCATION.azurecontainer.io:8501"
echo "Pipeline:  http://$DNS_LABEL-pipeline.$LOCATION.azurecontainer.io:3000"
echo "--------------------------------------------------"