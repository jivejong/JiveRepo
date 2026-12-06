FROM golang:1.27 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY *.go ./
COPY db ./db
RUN CGO_ENABLED=0 go build -o /klingon .

FROM debian:trixie-slim
# The slim image has no certificate authorities, which the HTTPS call to Gemini needs.
COPY --from=build /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=build /klingon /usr/local/bin/klingon
USER nobody
CMD ["klingon"]
