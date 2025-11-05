#!/bin/bash

# This script builds and runs the slack_reminder container using Podman.

# Stop and remove any existing container with the same name
if podman container exists slack-reminder-container; then
    echo "Stopping and removing existing container..."
    podman stop slack-reminder-container
    podman rm slack-reminder-container
fi

# Validate that the SLACK_WEBHOOK_URL environment variable is set
if [ -z "$SLACK_WEBHOOK_URL" ]; then
    echo "Error: The SLACK_WEBHOOK_URL environment variable is not set."
    echo "Please set it before running this script:"
    echo "  export SLACK_WEBHOOK_URL=\"your_webhook_url_here\""
    exit 1
fi

# Create a directory for the data volume
mkdir -p data

# Build the container image
echo "Building container image..."
podman build --build-arg SLACK_WEBHOOK_URL="$SLACK_WEBHOOK_URL" -t slack-reminder .

# Run the container in detached mode with a restart policy and volume mount
echo "Running container..."
podman run -d --restart=always -v ./data:/app/data -e SLACK_WEBHOOK_URL="$SLACK_WEBHOOK_URL" --name slack-reminder-container slack-reminder

echo
echo "Container 'slack-reminder-container' is running in the background."
echo "To see the logs, run: podman logs -f slack-reminder-container"
echo "To stop the container, run: podman stop slack-reminder-container"
