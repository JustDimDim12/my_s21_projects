#!/bin/bash
set -euo pipefail

ARTIFACT_CAT="src/SimpleBashUtils_Code/cat/s21_cat"
ARTIFACT_GREP="src/SimpleBashUtils_Code/grep/s21_grep"
SERVER_IP="192.168.56.20"
REMOTE_USER="justdimdim"

echo "=== Начинаем деплой на сервер $SERVER_IP ==="

echo "1. Копирование файлов..."
scp -O -o StrictHostKeyChecking=no "$ARTIFACT_CAT" "${REMOTE_USER}@${SERVER_IP}:/tmp/"
scp -O -o StrictHostKeyChecking=no "$ARTIFACT_GREP" "${REMOTE_USER}@${SERVER_IP}:/tmp/"

echo "2. Перемещение в /usr/local/bin..."
ssh -o StrictHostKeyChecking=no "${REMOTE_USER}@${SERVER_IP}" << 'EOF'
    sudo -n mv /tmp/s21_cat /usr/local/bin/ || { echo "Ошибка прав"; exit 1; }
    sudo -n mv /tmp/s21_grep /usr/local/bin/ || exit 1
    sudo -n chmod +x /usr/local/bin/s21_cat /usr/local/bin/s21_grep || exit 1
    ls -l /usr/local/bin/s21_cat /usr/local/bin/s21_grep
EOF

echo "=== ✅ Деплой успешно завершен! ==="