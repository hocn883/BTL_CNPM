from datetime import datetime, timedelta
def lamtron(hours):
    now = datetime.now()

    minute = now.minute

    if minute == 0:
        rounded = now.replace(minute=0, second=0, microsecond=0)
    elif minute <= 30:
        rounded = now.replace(minute=30, second=0, microsecond=0)
    else:
        rounded = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    hour = rounded.strftime("%H:%M")
    return hour

