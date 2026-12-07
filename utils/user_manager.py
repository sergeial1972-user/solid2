#imports
import argparse

import auth_handler
from auth_handler import AuthHandler
import getpass
import asyncio

parser = argparse.ArgumentParser()

parser.add_argument("-add")
parser.add_argument("-rm")
args = parser.parse_args()

async def main():
    db  = await AuthHandler.connect_db()

    if args.add:
        password = getpass.getpass("Enter password: ")
        repeat = getpass.getpass('Reenter password: ')

        if len(password) <8 or len(repeat) < 8:
            print("Password must contain at least 8 characters")
            exit()

        if password == repeat:
            print('Success')
            try:
                await db.add_user(username=args.add, password=password)
            except Exception as e:
                print(e)

        if password != repeat:
            print("Password not match")
            exit()

        exit()


    if args.rm:
        await db.remove_user(username=args.rm)

if __name__ == '__main__':
    asyncio.run(main())