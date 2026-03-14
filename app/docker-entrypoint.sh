#!/bin/sh
# Railway provides $PORT dynamically at runtime.
# We substitute it into the nginx config before starting.
PORT=${PORT:-80}
sed -i "s/PORT_PLACEHOLDER/$PORT/g" /etc/nginx/conf.d/default.conf
exec nginx -g "daemon off;"
