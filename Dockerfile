# syntax=docker/dockerfile:1

FROM ubuntu:24.04 AS build

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl clang lld \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.sh | sh -s -- --version 0.0.22

ENV PATH="/root/.blood/bin:${PATH}"

WORKDIR /src
COPY package.blood package.lock ./
RUN blood pkg fetch
COPY src ./src
RUN blood build sherlock.main -o /out/sherlock

FROM debian:bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

COPY --from=build /out/sherlock /usr/local/bin/sherlock

ENTRYPOINT ["sherlock"]
CMD ["--help"]
