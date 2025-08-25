import datetime

def date_to_str(dt=None):
    if not dt:
        dt = datetime.datetime.now()
    return dt.strftime("%d%m%Y%H%M")

def today_str():
    return datetime.date.today().strftime("%d%m%Y")

def log_event(msg, log_file="logs/app.log"):
    with open(log_file, "a") as f:
        f.write(f"{datetime.datetime.now()} | {msg}\n")