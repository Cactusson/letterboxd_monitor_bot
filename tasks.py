import asyncio

from celery import Celery
from celery.schedules import crontab
from celery.utils.log import get_task_logger

from src.bot import bot
from src.orm import orm

app = Celery("tasks", backend="rpc://")
logger = get_task_logger(__name__)


async def send_message(user_id, text):
    await bot.send_message(int(user_id), text)


@app.task
def update():
    logger.info("*** UPDATE START ***")

    results = orm.update()

    logger.info("*** UPDATE END ***")

    for user_id, logs in results.items():
        for account_name, title, link in logs:
            message = f"{account_name} logged {title}: {link}"
            asyncio.get_event_loop().run_until_complete(send_message(user_id, message))


app.conf.beat_schedule = {
    "update": {
        "task": "tasks.update",
        "schedule": crontab(minute="0"),
    },
}
