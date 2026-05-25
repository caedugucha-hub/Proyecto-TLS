FROM alpine:3.19
RUN apk add --no-cache openssl
WORKDIR /certs
CMD ["openssl", "s_server", "-cert", "/certs/server.crt", "-key", "/certs/server.key", "-accept", "4433", "-www"]
