from apscheduler.schedulers.blocking import BlockingScheduler

from agents.digest_agent import create_digest

from email_sender import send_email

scheduler = BlockingScheduler()

def daily_job():

    report = create_digest()

    send_email(report)

    print("Daily digest sent.")

scheduler.add_job(
    daily_job,
    "cron",
    hour=7,
    minute=0
)

print("Cherry running...")

scheduler.start()