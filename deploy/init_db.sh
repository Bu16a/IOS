#!/bin/bash

source ./deploy/config.sh

echo ">>> Инициализация БД..."

IMAGE_URI="cr.yandex/$REGISTRY_ID/car-app:latest"

yc serverless container revision deploy \
  --container-name "$CONTAINER_NAME-init" \
  --image "cr.yandex/$REGISTRY_ID/car-app:latest" \
  --cores 1 \
  --memory 512MB \
  --service-account-id $SERVICE_ACCOUNT_ID \
  --command "python" \
  --args "main.py init_db" \
  --environment YDB_ENDPOINT=$YDB_ENDPOINT,YDB_DATABASE=$YDB_DATABASE \
  --folder-id $FOLDER_ID 

echo ">>> Задача инициализации отправлена."