#!/bin/bash

# Running before-script
unset_credentials() {
  unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SECURITY_TOKEN
}

assume_role(){
  NETWORK_TELEMETRY_ROLE_ARN="arn:aws:iam::"$ACCOUNT":role/admin_assume_role" 
  unset_credentials
  aws sts get-caller-identity
  results="$(aws sts assume-role --role-arn "$NETWORK_TELEMETRY_ROLE_ARN" --role-session-name "deployment-network telemetry" --query '[Credentials.AccessKeyId, Credentials.SecretAccessKey, Credentials.SessionToken]')"
  if [ "$results" == "" ]; then
    echo "Failed to assume role"
    exit 1
  fi
  AWS_ACCESS_KEY_ID="$(echo "${results}" | jq -r .[0])"
  AWS_SECRET_ACCESS_KEY="$(echo "${results}" | jq -r .[1])"
  AWS_SESSION_TOKEN="$(echo "${results}" | jq -r .[2])"
  export AWS_ACCESS_KEY_ID
  export AWS_SECRET_ACCESS_KEY
  export AWS_SESSION_TOKEN
  mkdir .aws
  declare -px | grep '\ AWS_' | sed -e 's/declare\ -x/export/g' > .aws/creds
}

