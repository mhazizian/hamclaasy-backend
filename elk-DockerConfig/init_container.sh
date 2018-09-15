#!/usr/bin/env bash

docker build -t modified_elk .

# run container with local access and external Volume for Persisting log data:
docker run -d -p 127.0.0.1:5601:5601 -p 127.0.0.1:9200:9200 -p 127.0.0.1:5044:5044 \
    -v elk-data:/var/lib/elasticsearch \
    --name elk modified_elk
