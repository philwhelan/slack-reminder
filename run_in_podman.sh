#!/bin/bash

# This script builds and runs the slack_reminder container using Podman.

# Prompt for the Slack Webhook URL
read -p "Enter your Slack Webhook URL: " SLACK_WEBHOOK_URL

# Create a directory for the data volume
mkdir -p data

# Build the container image
podman build --build-arg SLACK_WEBHOOK_URL="$SLACK_WEBHOOK_URL" -t slack-reminder .

# Run the container in detached mode with a restart policy and volume mount
podman run -d --restart=always -v ./data:/app/data -e SLACK_WEBHOOK_URL="$SLACK_WEBHOOK_URL" --name slack-reminder-container slack-reminder

echo "Container 'slack-reminder-container' is running in the background."
echo "To see the logs, run: podman logs -f slack-reminder-container"
echo "To stop the container, run: podman stop slack-reminder-container"
