#!/bin/bash

preflight(){
  source .aws/creds
}

docker_login(){
  docker login -u AWS -p "$PASSWORD" "$DOCKER_REGISTRY"
}

docker_build(){
    preflight
    docker_login
    docker build -t "$DOCKER_REGISTRY/$REPOSITORY_NAME:$TAG" ./src/telemetry-stack/services/py-telemetry
    docker push "$DOCKER_REGISTRY/$REPOSITORY_NAME:$TAG"
}

