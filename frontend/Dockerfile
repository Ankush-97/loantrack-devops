# Stage 1: Builder (files prepare karne ke liye)
FROM alpine:3.20 AS builder
WORKDIR /build
COPY index.html nginx.conf ./

# Stage 2: Final Nginx image (non-root user ke saath)
FROM nginx:1.27-alpine
COPY --from=builder /build/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /build/index.html /usr/share/nginx/html/index.html

RUN chown -R nginx:nginx /usr/share/nginx/html /var/cache/nginx /var/log/nginx /etc/nginx/conf.d && \
    touch /var/run/nginx.pid && chown nginx:nginx /var/run/nginx.pid

USER nginx
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
