#!/bin/bash


CONFIG_DIR='/etc/influxdb2/influx-config'
OUTPUT_FILE="${CONFIG_DIR}/influx-configs.json"

cat > "${OUTPUT_FILE}" <<EOF
{
    "influx_admin_token": "${DOCKER_INFLUXDB_INIT_ADMIN_TOKEN}"
}
EOF

chmod 600 "${OUTPUT_FILE}"

echo "Token written successfully!"