import asyncio
import sys

from src.bot import run_bot
from src.orm import orm


def main():
    if len(sys.argv) == 1:
        print("Arguments:\nload\nrun")
    elif sys.argv[1] == "load":
        orm.create_tables()
    elif sys.argv[1] == "run":
        asyncio.run(run_bot())


if __name__ == "__main__":
    main()
