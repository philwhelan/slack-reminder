# Slack Reminder App

A Python application that sends automated deployment captain reminders to Slack channels on a scheduled basis.

## Features

- **Deployment Captain Rotation**: Automatically rotates through team members for deployment captain duties
- **Scheduled Reminders**: Sends reminders every Monday at 10:00 AM
- **Persistent State**: Maintains captain rotation state between restarts
- **Slack Integration**: Uses Slack webhooks for message delivery
- **Logging**: Comprehensive logging for monitoring and debugging

## Setup

### Prerequisites

- Python 3.7+
- Slack workspace with webhook permissions
- Access to create Slack webhook URLs

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd slack_work
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure Slack webhook:
   - Create a Slack app in your workspace
   - Add incoming webhook integration
   - Copy the webhook URL
   - Update `WEBHOOK_URL` in `slack_reminder.py`

4. Update team members:
   - Modify the `TEAM_MEMBERS` list in `slack_reminder.py`
   - Use Slack user IDs in the format `<@USER_ID>`

### Usage

1.  **Create an `.env` file** in the root of the project with the following content:

    ```
    SLACK_WEBHOOK_URL=your_slack_webhook_url_here
    ```

2.  **Run the application directly:**

    ```bash
    python slack_reminder.py
    ```

The application will:
- Start the scheduler
- Send reminders every Monday at 10:00 AM
- Maintain captain rotation state in `deployment_captain_data.json`

### Configuration

#### Environment Variables

You can set the following environment variables:

- `SLACK_WEBHOOK_URL`: Slack webhook URL (overrides hardcoded value)
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `REMINDER_TIME`: Time to send reminders (default: "10:00")
- `REMINDER_DAY`: Day to send reminders (default: "monday")

#### Team Members

Update the `TEAM_MEMBERS` list in `slack_reminder.py` with your team's Slack user IDs.

## File Structure

```
slack_work/
├── slack_reminder.py          # Main application file
├── deployment_captain_data.json  # Captain rotation state (auto-generated)
├── requirements.txt           # Python dependencies
├── README.md                 # This file
├── .gitignore               # Git ignore rules
└── tests/                   # Test files
    └── test_slack_reminder.py
```

## Development

### Running Tests

```bash
python -m pytest tests/
```

### Code Style

This project follows PEP 8 style guidelines. Run linting with:

```bash
flake8 slack_reminder.py
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## Deployment with Podman

This application is designed to be run as a container using Podman.

### Building and Running the Container

A helper script `run_in_podman.sh` is provided to simplify the process.

1.  **Make the script executable:**

    ```bash
    chmod +x run_in_podman.sh
    ```

2.  **Run the script:**

    ```bash
    ./run_in_podman.sh
    ```

    The script will:
    -   Prompt for your Slack Webhook URL.
    -   Build the Podman image named `slack-reminder`.
    -   Run the container in detached mode with the name `slack-reminder-container`.
    -   Mount a local `./data` directory to `/app/data` inside the container for data persistence.
    -   Set the container to always restart, ensuring it runs continuously.

### Managing the Container

-   **View logs:**
    ```bash
    podman logs -f slack-reminder-container
    ```
-   **Stop the container:**
    ```bash
    podman stop slack-reminder-container
    ```
-   **Start the container:**
    ```bash
    podman start slack-reminder-container
    ```

### Running as a systemd Service (for Production)

For production environments, it's recommended to run the container as a `systemd` service to ensure it starts on boot and is managed by the system.

1.  **Create an `.env` file** in the project root (`/Users/philwhelan/development/slack_tools/slack-reminder/.env`) with your Slack webhook URL:
    ```
    SLACK_WEBHOOK_URL=your_slack_webhook_url_here
    ```

2.  **Link the service file** to your systemd user directory:
    ```bash
    mkdir -p ~/.config/systemd/user
    ln -s /Users/philwhelan/development/slack_tools/slack-reminder/slack-reminder.service ~/.config/systemd/user/slack-reminder.service
    ```

3.  **Reload the systemd daemon, enable, and start the service:**
    ```bash
    systemctl --user daemon-reload
    systemctl --user enable --now slack-reminder.service
    ```

4.  **Check the status of the service:**
    ```bash
    systemctl --user status slack-reminder.service
    ```

## Troubleshooting

### Common Issues

1. **Webhook URL not working**: Verify the webhook URL is correct and the Slack app has proper permissions
2. **Captain rotation not persisting**: Check file permissions for `deployment_captain_data.json`
3. **Schedule not running**: Ensure the application stays running (consider using a process manager)

### Logs

Check application logs for debugging:
```bash
tail -f slack_reminder.log
```

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions, please create an issue in the repository or contact the development team.
