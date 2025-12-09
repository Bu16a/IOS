#!/bin/bash

source ./deploy/config.sh

echo ">>> 1. Логинимся в Docker Registry..."
yc container registry configure-docker

echo ">>> 2. Собираем Docker образ..."

TAG=$(date +%Y%m%d-%H%M)
IMAGE_URI="cr.yandex/$REGISTRY_ID/car-app:$TAG"
LATEST_URI="cr.yandex/$REGISTRY_ID/car-app:latest"

docker build -t $IMAGE_URI .
docker tag $IMAGE_URI $LATEST_URI
echo ">>> 3. Отправляем образ в облако..."
docker push $IMAGE_URI
docker push $LATEST_URI

echo ">>> 4. Обновляем Serverless Container..."
yc serverless container revision deploy \
  --container-name $CONTAINER_NAME \
  --image $IMAGE_URI \
  --cores 1 \
  --memory 512MB \
  --concurrency 1 \
  --execution-timeout 30s \
  --service-account-id $SERVICE_ACCOUNT_ID \
  --environment YDB_ENDPOINT=$YDB_ENDPOINT,YDB_DATABASE=$YDB_DATABASE \
  --folder-id $FOLDER_ID

echo ">>> Бэкенд обновлен."