import discord
import os
import re
import random
import wikipedia as wiki
from keep_alive import keep_alive
import requests
from youtube_search import YoutubeSearch as yts
from replit import db
from datetime import datetime
from pygelbooru import Gelbooru
from subprocess import run
import sys
import cv2

try:
  from pyzbar import pyzbar
  zbar_imported = True
except:
  zbar_imported = False

import pyqrcode
# import pyjokes
import pytz
import json
import wolframalpha
import time

intents = discord.Intents.all()
client = discord.Client(intents=intents)
hour = 0
hello = ""
vntz = pytz.timezone("Asia/Ho_Chi_Minh")
begin_time = datetime.now()
image_types = ["png", "jpeg", "gif", "jpg"]
wolfram = wolframalpha.Client(os.environ['wolframkey'])
activity = ['with no one', 'yt-dlp', 'ffmpeg', 'myself', 'dead']

# Since wikipedia.set_lang doesn't check for languages, here is the table for reference.
wikilangtable = ['ar', 'bn', 'bg', 'bs', 'ca', 'cs', 'da', 'de', 'et', 'el', 'es', 'eo',
                 'eu', 'fa', 'fr', 'gl', 'ko', 'hr', 'id', 'it', 'he', 'ka', 'lv', 'lt',
                 'hu', 'mk', 'ms', 'nl', 'ja', 'no', 'nn', 'pl', 'pt', 'ro', 'ru', 'sk',
                 'sl', 'sr', 'sh', 'fi', 'sv', 'th', 'tr', 'uk', 'vi', 'zh', 'simple']  

def update_todos(todo_part):
    if "todos" in db.keys():
        todos = db["todos"]
        todos.append(todo_part)
        db["todos"] = todos
    else:
        db["todos"] = [todo_part]


def delete_todos(index):
    todos = db["todos"]
    if len(todos) > index:
        del todos[index]
    db["todos"] = todos


@client.event
async def on_ready():
    await client.change_presence(activity=discord.Game(name=random.choice(activity)))
    print('We have logged in as {0.user}'.format(client))

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if "todos" in db.keys():
        todos = db["todos"]

    msg = message.content
    send = message.channel.send
    mentions = message.mentions
    count_ok = db['count_ok']

    if 'hentai' in msg.lower():
      count_ok = db['count_ok']
      count_ok = count_ok + 1
      db['count_ok'] = count_ok

      add_text = ""
        
      if count_ok % 100 == 0:
        add_text = " 🎉"
      await send(str(count_ok) + add_text)
  
    #for user in mentions:
        #if user.status == discord.Status.offline:
            #await send("The user is currently not online. Either he/she is invisible, or not *really* online at the moment.", delete_after = 2)

    if msg.startswith("!dl"): # and discord.Guild.get_member(user_id=860117334101196820).status == discord.Status.offline:
        guild = message.author.guild
        if guild.id == "687132972591480854":
          user = guild.get_member(860117334101196820)
          if user.status == discord.Status.offline:
            await send("Có vẻ như bot đã gặp lỗi cực kì hiếm gặp.\nĐiều này thường xảy ra khi bot được nâng cấp hay bảo trì, hoặc có vấn đề kết nối đến server.")
        return

    if "@everyone" in msg or "@here" in msg:
        return
    
    if client.user.mentioned_in(message):
        await send('My prefix is `$`.')

    if msg.startswith('$dm'):
        await message.author.send("Hello!")

    if msg.startswith('$help'):
        await send(
            "$help: Print this help.\n$hello: Print a hello message.\n$random [num1] [num2]: Randomize a number between num1 and num2.\n$choose [item1, item2,...]: Choose random items randomly.\n$decqr, $encqr [text]: Decodes and creates QR code from text.\n$wiki [text]: Print definitions from Wikipedia. (English preferred, but other languages are available with 'lang=??')\n$yt [text]: Search Youtube from text.\n$wolfram [question]: Using Wolfram|Alpha to calculate Maths, Science, etc.\n$weather [city]: Display weather information.\n$covid: Get all COVID-19 cases from Vietnam.\n$edmg, $iwsytj: Your meme.\n$new, $del, $list: Adds, deletes, and lists the to-do list.\n$uptime: Print bot uptime."
        )
      
    if msg.startswith('$hello'):
        hour = datetime.now().astimezone(vntz).hour
        if hour >= 0 and hour < 12:
            hello = "Hello, Good morning!"
        elif hour >= 12 and hour < 18:
            hello = "Hello, Good afternoon!"
        else:
            hello = "Hello, Good evening!"
        await send(hello)

    if msg.startswith('$random'):
        try:
            index = msg.split("$random", 1)[1]
            random_list = index.split()
            map_object = map(int, random_list)
            list_of_integers = list(map_object)

            n = random.randint(list_of_integers[0], list_of_integers[1])

            await send("It's a **" + str(n) + "**!")
        except:
            await send("Invalid argument!")

    if msg.startswith('$choose'):
        data = msg.split("$choose ", 1)[1]
        if data != None and "," in data:
          split = data.split(",")
          
          embed=discord.Embed(title="the answer", description=str(random.choice(split)), color=0x00ff91)
          
          if random.random() > 0.3:
            embed.set_footer(text="not based in any way")
          else:
            embed.set_footer(text=random.choice(list(open('lpt.txt'))))
          
          await send(embed=embed)
          # await send(str(split[random.randint(0, len(split) - 1)]))
        else:
          await send("Invalid argument.\n You should separate the items using comma `,`. For example: `$choose Linux, Windows`")

    if msg.startswith('$cmd'):
      if message.author.id == os.environ['AuthorID']:
        try:
            cmd = msg.split("$cmd ", 1)[1]

            result = run([sys.executable, "-c", cmd],
                         capture_output=True,
                         text=True,
                         timeout=5)
            await send(f"``stdout: {result.stdout} \nstderr: {result.stderr}``"
                       )
        except:
            await send("Timeout!")
      else:
        await send("To prevent abusing, this command has been disabled.")

    if msg.startswith('$wiki'):
        index = msg.split("$wiki", 1)[1]
        available = True
        need = ['']

        try:
          lang = index.split('lang=', 1)[1]
          
          if lang in wikilangtable:
            wiki.set_lang(lang)
          else:
            send("Language not in list. It should be 2 characters and is available.", delete_after = 2)
            return
            
          index = index.split('lang=', 1)[0]
        except IndexError:
            wiki.set_lang('en')

        try:
              wikitext = wiki.summary(index, sentences=2, auto_suggest=False)
        except wiki.exceptions.DisambiguationError:
              wikitext = None

        if wikitext is None:
          try:
              need = wiki.search(index, results=1)
              wikitext = wiki.summary(need, sentences=2, auto_suggest=False)
          except wiki.exceptions.DisambiguationError:
              wikitext = "I can't seem to find the phrase you asked on Wikipedia. Check spelling and try again. Or there isn't one on Wikipedia yet?"
              available = False
            
        if not (index in wikitext or available):
          wikitext = wikitext + "\nI got it wrong, maybe?"
        await send(wikitext)

    if msg.startswith('$uptime'):
        await send(datetime.now() - begin_time)

    if msg.startswith('$yt'):
        index = msg.split("$yt", 1)[1]
        results = yts(index, max_results=1).to_json()
        results_dict = json.loads(results)
        for v in results_dict['videos']:
            await send('https://youtu.be/' + v['id'])

    if msg.startswith('$wolfram'):
        try:
            index = msg.split("$wolfram", 1)[1]
            res = wolfram.query(index)
            await send(next(res.results).text)
        except:
            await send("Wolfram|Alpha might not understand your query. I only print the `Result` section.")

    if msg.startswith('$weather'):
        api_key = os.environ['weatherkey']
        weather_url = "http://api.openweathermap.org/data/2.5/weather?"
        location = msg.split("$weather", 1)[1]
        url = weather_url + "appid=" + api_key + "&q=" + location + "&units=metric"
        js = requests.get(url).json()

        if js["cod"] != "404":
            weather = js["main"]
            temp = weather["temp"]
            hum = weather["humidity"]
            desc = js["weather"][0]["description"]
            resp_string = " The temperature is " + str(
                temp) + "°C\nThe humidity is " + str(
                    hum) + "%\nThe weather description is " + str(desc)
            await send(resp_string)
        else:
            await send("City Not Found")

    if msg.startswith('$covid'):
        url = 'https://static.pipezero.com/covid/data.json'
        js = requests.get(url).json()

        elm = js['total']['internal']
        confirmed = elm["cases"]
        deaths = elm["death"]
        recovered = elm["recovered"]
        active = elm["treating"]

        embed = discord.Embed(title="COVID-19 Stats in Vietnam",
                              color=0xff0000)
        embed.add_field(name="Confirmed", value=confirmed, inline=True)
        embed.add_field(name="Deaths", value=deaths, inline=True)
        embed.add_field(name="Recovered", value=recovered, inline=True)
        embed.add_field(name="Active", value=active, inline=True)
        embed.set_footer(text="I can't do anything when the data is wrong.")
        await send(embed=embed)

    if msg.startswith('$gelbooru'):
        gelbooru = Gelbooru('anonymous', '9455')
        index = msg.split("$gelbooru ", 1)[1]
        tags = index.split(", ")
        result = await gelbooru.random_post(tags=tags) #exclude_tags=['nude']
        await send(str(result))

    if msg.startswith('$decqr'):
        if zbar_imported:
          for attachment in message.attachments:
              if any(attachment.filename.lower().endswith(image)
                     for image in image_types):
                  await attachment.save(attachment.filename)
                  image = cv2.imread(attachment.filename, cv2.IMREAD_UNCHANGED)
                  
                  if attachment.filename.endswith(".png"):
                    try:
                      trans_mask = image[:, :, 3] == 0  # get transparency if found one
                      image[trans_mask] = [255, 255, 255, 255]  # replace transparency with white
                    except:
                      pass
  
                  barcodes = pyzbar.decode(image)
                  for barcode in barcodes:
                      barcodeData = barcode.data.decode("utf-8")
                      barcodeType = barcode.type
                      await send("Found {} barcode: {}".format(
                          barcodeType, barcodeData))
  
                  os.remove(attachment.filename)
        else:
          await send("Failed to import module")

    if msg.startswith('$encqr'):
        data = msg.split("$encqr ", 1)[1]
        file_utf = 'QR_Utf.png'
        qr_utf = pyqrcode.create(data, encoding='utf-8')
        qr_utf.png(file_utf, scale=8)
        await send(file=discord.File(file_utf))
        os.remove(file_utf)

    #if msg.startswith('$joke'):
    #    await send(pyjokes.get_joke())

    if msg.startswith('$new'):
        todo_part = msg.split("$new ", 1)[1]
        update_todos(todo_part)
        await send("New to-do part added.")

    if msg.startswith('$del'):
        todos = []
        if "todos" in db.keys():
            index = int(msg.split("$del", 1)[1])
            delete_todos(index)
            todos = db["todos"]
        await send(todos)

    if msg.startswith("$list"):
        todos = []
        if "todos" in db.keys():
            todos = db["todos"]
        await send(todos)

    if msg.startswith('$mim'):
        await send(file=discord.File(
            r'/home/runner/DelightfulPristineWatchdog-1/examples/mim.mov'))

    if msg.startswith('$overused'):
        await send(file=discord.File(
            r'/home/runner/DelightfulPristineWatchdog-1/examples/overused.mp4'))
      
    if msg.startswith('$edmg'):
        file = '/home/runner/DelightfulPristineWatchdog-1/examples/StevenHe/edmg' + str(random.randint(1, 3)) + '.mp4'
        await send(file=discord.File(file))

    if msg.startswith('$iwsytj'):
        file = '/home/runner/DelightfulPristineWatchdog-1/examples/StevenHe/jesus' + str(random.randint(1, 7)) + '.mp4'
        await send(file=discord.File(file))

    # $sticker is next.
    if msg.startswith('$emoji'):
        try:
          emojiname = msg.split("$emoji ", 1)[1]
        except IndexError:
          await send("An emoji is missing.")
          return

        for i in client.guilds:
          emoji = discord.utils.get(i.emojis, name=emojiname)
          if emoji is not None:
            await send(str(emoji))

    # automatic url generation 
    if message.channel.id == 959448667465596938 and not message.embeds:
        pattern = re.compile(r'^Code\s\d+.*$', re.MULTILINE)
        match = pattern.findall(msg)
        if not match:
          return

        codes = []
        for line in match:
          code = re.search(r'\b\w{12}\b', line)
          codes.append(code.group(0))
          
        urls = ["<https://genshin.hoyoverse.com/en/gift?code=" + code + ">" for code in codes]
        final = "\n".join(urls)
        await send(final)
  
keep_alive()
try:
  client.run(os.environ['TOKEN'])
except:
  run(['kill', '1'])