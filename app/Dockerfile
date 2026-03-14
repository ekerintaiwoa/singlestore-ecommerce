FROM node:20-alpine AS build

WORKDIR /usr/src/app

COPY package*.json ./
RUN npm ci --silent

COPY . .
ARG VITE_API_BASE_URL
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
RUN npm run build

FROM nginx:stable-alpine
COPY --from=build /usr/src/app/dist /usr/share/nginx/html

RUN mkdir -p /etc/nginx/templates && \
    echo 'server {' > /etc/nginx/templates/default.conf.template && \
    echo '  listen $PORT;' >> /etc/nginx/templates/default.conf.template && \
    echo '  location / {' >> /etc/nginx/templates/default.conf.template && \
    echo '    root /usr/share/nginx/html;' >> /etc/nginx/templates/default.conf.template && \
    echo '    index index.html index.htm;' >> /etc/nginx/templates/default.conf.template && \
    echo '    try_files $uri $uri/ /index.html;' >> /etc/nginx/templates/default.conf.template && \
    echo '  }' >> /etc/nginx/templates/default.conf.template && \
    echo '}' >> /etc/nginx/templates/default.conf.template

CMD ["nginx", "-g", "daemon off;"]
