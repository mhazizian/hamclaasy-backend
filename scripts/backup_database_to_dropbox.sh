#!/bin/bash

DATE=`/bin/date +%H`

time=$(date +%Y_%m_%d_%A_%H_%M_%S)
backup_file="/home/backend/Dropbox/hamclassy_database/"$time".sql"

pg_dump hamclassy > $backup_file

#openssl aes-256-cbc -a -salt -in $backup_file -out $backup_file_enc -pass pass:$DATABASE_BACKUP_ENCRIPTION_PASS
#rm -f $backup_file

# in order to decrypt:
# openssl aes-256-cbc -d -a -in secrets.txt.enc -out secrets.txt.new
