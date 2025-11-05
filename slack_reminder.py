import schedule
import time
import requests
import json
import os
import datetime
from pathlib import Path
import logging

# Configuration
SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL")

TEAM_MEMBERS = [
    "<@md.islam>",
    "<@shweta.arshad>",
    "<@phil.whelan>",
    "<@rishaad.quaiser>",
    "<@timur.malikin>",
    "<@lilia.dahamna>",
    "<@ebuka.beluolisa>",
    "<@mackenzie.stewart>"
]

# File to store the current captain index
DATA_FILE = Path("/app/data/deployment_captain_data.json")

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_captain_data():
    """Load the current captain index from file or initialize if not exists"""
    logger.info(f"Attempting to load captain data from {DATA_FILE}")
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                logger.info(f"Successfully loaded captain data: {data}")
                return data
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Error reading or parsing {DATA_FILE}: {e}. Re-initializing.")
            # Fall through to initialize new data
    
    logger.info("Data file not found or was corrupt. Initializing new data.")
    initial_data = {"current_index": 0, "last_updated": datetime.datetime.now().isoformat()}
    save_captain_data(initial_data)
    return initial_data

def save_captain_data(data):
    """Save the current captain index to file"""
    logger.info(f"Attempting to save captain data: {data}")
    try:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(DATA_FILE, "w") as f:
            json.dump(data, f)
        logger.info(f"Captain data saved successfully to {DATA_FILE}")
    except Exception as e:
        logger.error(f"Error saving captain data to {DATA_FILE}: {e}", exc_info=True)

def get_next_captain():
    """Get the next captain in the rotation"""
    data = load_captain_data()
    current_index = data["current_index"]
    
    # Validate and fix current_index if it's out of bounds
    if current_index >= len(TEAM_MEMBERS) or current_index < 0:
        logger.warning(f"Invalid current_index {current_index}, resetting to 0")
        current_index = 0
    
    # Get the current captain
    current_captain = TEAM_MEMBERS[current_index]
    # Update to the next captain for next time
    next_index = (current_index + 1) % len(TEAM_MEMBERS)
    data["current_index"] = next_index
    data["last_updated"] = datetime.datetime.now().isoformat()
    save_captain_data(data)
    return current_captain

def send_deployment_captain_reminder():
    """Send a reminder about the current deployment captain to Slack, including the next two captains"""
    logger.info("--- Starting send_deployment_captain_reminder ---")
    try:
        if not SLACK_WEBHOOK_URL:
            logger.error("SLACK_WEBHOOK_URL environment variable not set. Cannot send message.")
            return

        # Get current and next captain indices
        logger.info("Loading captain data for reminder...")
        data = load_captain_data()
        current_index = data.get("current_index", 0)
        
        # Validate and fix current_index if it's out of bounds
        if not isinstance(current_index, int) or current_index >= len(TEAM_MEMBERS) or current_index < 0:
            logger.warning(f"Invalid current_index '{current_index}' in data file. Resetting to 0.")
            current_index = 0
        
        current_captain = TEAM_MEMBERS[current_index]
        next_index = (current_index + 1) % len(TEAM_MEMBERS)
        next_captain = TEAM_MEMBERS[next_index]
        next_next_index = (current_index + 2) % len(TEAM_MEMBERS)
        next_next_captain = TEAM_MEMBERS[next_next_index]
        
        logger.info(f"This week's captain: {current_captain} (index: {current_index})")
        logger.info(f"Next week's captain: {next_captain} (index: {next_index})")
        logger.info(f"Following week's captain: {next_next_captain} (index: {next_next_index})")

        # Create the message payload before updating the index
        payload = {
            "text": (
                f"Reminder: {current_captain} is this week's Deployment Captain.\n\n"
                f"*Next up:*\n"
                f"- Next week: {next_captain}\n"
                f"- Following week: {next_next_captain}"
            )
        }
        logger.info(f"Sending payload to Slack: {json.dumps(payload, indent=2)}")

        # Send the message using the Webhook URL
        logger.info(f"Posting to Slack webhook URL...")
        response = requests.post(
            SLACK_WEBHOOK_URL,
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"},
            timeout=10
        )

        # Check for errors and then update the index
        if response.status_code != 200:
            logger.error(f"Error sending message to Slack. Status: {response.status_code}, Body: {response.text}")
            # Do not update the index if the message failed to send
        else:
            logger.info("Message sent successfully to Slack.")
            # Update to the next captain for the next run ONLY after a successful send
            logger.info(f"Updating captain index to {next_index} for the next run.")
            updated_data = {
                "current_index": next_index,
                "last_updated": datetime.datetime.now().isoformat()
            }
            save_captain_data(updated_data)

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error sending message to Slack: {e}", exc_info=True)
    except Exception as e:
        logger.error(f"An unexpected error occurred in send_deployment_captain_reminder: {e}", exc_info=True)
    finally:
        logger.info("--- Finished send_deployment_captain_reminder ---")

#schedule.every(1).minutes.do(send_deployment_captain_reminder)
schedule.every().monday.at("09:0:00").do(send_deployment_captain_reminder)

# Run the scheduler
if __name__ == "__main__":
    logger.info("Scheduler starting up...")
    # For testing, you can uncomment the line below to run the reminder once on startup.
    # send_deployment_captain_reminder()
    
    logger.info("Scheduler is now running in a loop.")
    while True:
        schedule.run_pending()
        logger.debug(f"Sleeping for 5 minutes. Next check at {datetime.datetime.now() + datetime.timedelta(minutes=5)}")
        time.sleep(300)
