FROM alpine AS compressed
RUN apk add --no-cache python3
COPY systems /systems
COPY tools/system_features.py tools/system_names.py /tools/
RUN python3 /tools/system_features.py /systems > /systems/features.json
RUN python3 /tools/system_names.py /systems > /systems/system-names.json
RUN find /systems -type f \( -name '*.json' -o -name '*.frules' -o -name '*.md' -o -name '*.css' -o -name '*.svg' \) -size +1k -exec gzip -k -9 {} +

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=compressed /systems /usr/share/nginx/html/systems
