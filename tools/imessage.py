import subprocess


def send_imessage(recipient: str, message: str) -> str:
    script = f'''
    tell application "Messages"
        set targetService to 1st service whose service type = iMessage
        set targetBuddy to buddy "{recipient}" of targetService
        send "{message}" to targetBuddy
    end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0:
            return f"Message sent to {recipient}."
        # Fallback: try by phone number / handle directly
        script2 = f'''
        tell application "Messages"
            send "{message}" to buddy "{recipient}" of (1st service whose service type = SMS)
        end tell
        '''
        result2 = subprocess.run(
            ["osascript", "-e", script2],
            capture_output=True, text=True, timeout=10,
        )
        if result2.returncode == 0:
            return f"Message sent to {recipient}."
        return f"Could not send message to '{recipient}'. Make sure they're in your contacts and Messages is set up."
    except subprocess.TimeoutExpired:
        return "Messages app timed out."
    except Exception as e:
        return f"Error sending message: {e}"
