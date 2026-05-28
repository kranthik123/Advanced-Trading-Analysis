#!/bin/bash
BACKUP_DIR="backups"
mkdir -p $BACKUP_DIR
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="$BACKUP_DIR/db_backup_$TIMESTAMP.sql"
echo "Backing up database to $BACKUP_FILE..."
docker exec trading_db pg_dump -U trading_user trading_db > $BACKUP_FILE
echo "Backup complete!"
