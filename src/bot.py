import logging

from aiogram import Bot, Dispatcher, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message
from decouple import config

from src.letterboxd import DoesNotExistOnLetterboxd
from src.orm import orm

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

bot = Bot(
    token=config("BOT_TOKEN"), default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher(storage=MemoryStorage())

router = Router()


@router.message(Command("start"))
@router.message(Command("help"))
async def cmd_start(message: Message):
    welcome_text = """Hello!

Commands:
- /add [username] to begin following a user
- /remove [username] to stop following a user
- /list to show the users you’re following"""
    await message.answer(welcome_text)


@router.message(Command("add"))
async def cmd_add(message: Message):
    if not message.text.removeprefix("/add"):
        await message.answer(
            "You need to provide a username or a url with this command."
        )
        return

    account_name = message.text.removeprefix("/add ").strip()
    if "letterboxd.com" in account_name:
        account_name = account_name.removeprefix(
            "https://letterboxd.com/"
        ).removesuffix("/")

    try:
        success = orm.follow(str(message.from_user.id), account_name)
    except DoesNotExistOnLetterboxd:
        await message.answer(
            f"The user with this name ({account_name}) does not exist on Letterboxd."
        )
    else:
        if success:
            await message.answer(f"You are now following {account_name}")
        else:
            await message.answer(f"You are already following {account_name}")


@router.message(Command("remove"))
async def cmd_remove(message: Message):
    if not message.text.removeprefix("/add"):
        await message.answer(
            "You need to provide a username or a url with this command."
        )
        return

    account_name = message.text.removeprefix("/remove ").strip()
    if "letterboxd.com" in account_name:
        account_name = account_name.removeprefix(
            "https://letterboxd.com/"
        ).removesuffix("/")

    try:
        success = orm.unfollow(str(message.from_user.id), account_name)
    except DoesNotExistOnLetterboxd:
        await message.answer(
            f"The user with this name ({account_name}) does not exist on Letterboxd."
        )
    else:
        if success:
            await message.answer(f"You are no longer following {account_name}")
        else:
            await message.answer(
                f"You were not following {account_name} in the first place"
            )


@router.message(Command("list"))
async def cmd_list(message: Message):
    accounts = orm.collect_accounts(str(message.from_user.id))
    if not accounts:
        await message.answer(
            "You are not following anyone. To follow somebody use:\n/add [username]"
        )
    else:
        text = "You are following:\n\n"
        text += "\n".join(
            [f"{num}. {name}" for num, name in enumerate(accounts, start=1)]
        )
        await message.answer(text, disable_web_page_preview=True)


async def run_bot():
    dp.include_router(router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)
