import discord
from ai import langchainChat
from dotenv import dotenv_values
import sys

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)
client_key = dotenv_values(".env")['DISCORD_KEY']

@client.event
async def on_ready():
    print(f'We have logged in as {client.user}')

@client.event
async def on_message(message):
    print(f'{message.author}: {message.content}')
    if message.author == client.user:
        return

    if (message.channel.name == 'bot-assistant'):
        response = await langchainChat(message.content)
        try:
            await message.channel.send(response)
        except BaseException as e:
            ex_value = sys.exc_info()
            print(f'{ex_value}')
            
    # await message.channel.send('Hello!')

def main():
    client.run(client_key)

if __name__ == '__main__':
    main()



