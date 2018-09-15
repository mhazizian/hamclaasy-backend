FROM sebp/elk:640


# overwrite existing logstash nginx config file:
ADD 11-nginx.conf /etc/logstash/conf.d/11-nginx.conf


# install ingest-geoip and ingest-user-agent plugin on elasticearch
ENV ES_HOME /opt/elasticsearch
WORKDIR ${ES_HOME}

RUN CONF_DIR=/etc/elasticsearch gosu elasticsearch bin/elasticsearch-plugin \
 install -b ingest-geoip

RUN CONF_DIR=/etc/elasticsearch gosu elasticsearch bin/elasticsearch-plugin \
 install -b ingest-user-agent

