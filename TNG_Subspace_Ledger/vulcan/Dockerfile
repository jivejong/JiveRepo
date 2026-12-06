FROM rust:1.100-trixie AS build
WORKDIR /src
COPY Cargo.toml Cargo.lock ./
COPY src ./src
RUN cargo build --release --locked

FROM debian:trixie-slim
# The slim image has no certificate authorities, which the HTTPS call to Gemini needs.
COPY --from=build /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=build /src/target/release/vulcan /usr/local/bin/vulcan
USER nobody
CMD ["vulcan"]
