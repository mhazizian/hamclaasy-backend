#!/usr/bin/env bash

docker build -t modifiedELK .
docker run -d -p 127.0.0.1:5601:5601 -p 127.0.0.1:9200:9200 -p 127.0.0.1:5044:5044 --name elk modifiedELK
