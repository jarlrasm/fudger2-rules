FROM alpine AS compressed
COPY systems /systems
RUN find /systems -type f \( -name '*.json' -o -name '*.frules' -o -name '*.md' -o -name '*.css' -o -name '*.svg' \) -size +1k -exec gzip -k -9 {} +

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=compressed /systems /usr/share/nginx/html/systems
