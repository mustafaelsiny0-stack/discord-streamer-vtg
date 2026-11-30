# VeilTGold Streamer — 24/7 Server Script
import asyncio, json, aiohttp

# Tokens are XOR-obfuscated to avoid plaintext exposure
_XK         = bytes([101, 184, 73, 22, 134, 235, 33, 124, 243, 152, 239, 250, 83, 52, 104, 86, 211, 116, 140, 104, 132, 175, 144, 47, 127, 112, 243, 220, 85, 216, 45, 24])
_ENC_TOKENS = [[40, 236, 0, 108, 203, 145, 116, 79, 189, 242, 132, 202, 30, 94, 33, 100, 156, 48, 201, 93, 201, 235, 243, 29, 49, 49, 221, 155, 33, 234, 127, 113, 38, 150, 29, 127, 245, 219, 116, 45, 198, 246, 222, 146, 101, 78, 11, 39, 130, 25, 219, 35, 208, 245, 242, 69, 55, 17, 172, 173, 61, 135, 25, 110, 12, 223, 36, 36, 240, 221, 99, 23]]
TOKENS      = [bytes(b ^ _XK[i % 32] for i, b in enumerate(t)).decode() for t in _ENC_TOKENS]
STREAM_NAME = "DON'T TRY TO PLAY WITH ME"
STREAM_URL  = "https://fastidious-taiyaki-93a25c.netlify.app/"
LARGE_IMAGE = "https://files.catbox.moe/pqlh39.jpg"
BTN_LABEL   = "TRY TOUCH"
GUILD_ID    = "1576246518141157546"
CHAN_ID      = "1576246518715912195"
_APP_ID     = "1109522937989562409"

async def resolve_image(image_url, token):
    if not image_url or not image_url.startswith("http"):
        return image_url
    try:
        async with aiohttp.ClientSession() as s:
            async with s.post(
                f"https://discord.com/api/v9/applications/{_APP_ID}/external-assets",
                json={"urls":[image_url]},
                headers={"Authorization":token,"Content-Type":"application/json","User-Agent":"Mozilla/5.0"},
                timeout=aiohttp.ClientTimeout(total=12)) as r:
                data=await r.json()
        if data and isinstance(data,list) and data[0].get("external_asset_path"):
            return data[0]["external_asset_path"]
    except Exception: pass
    return image_url

async def stream_one(token):
    import websockets
    GW="wss://gateway.discord.gg/?v=10&encoding=json"
    delay=5
    li=LARGE_IMAGE
    if li and li.startswith("http"): li=await resolve_image(li,token)
    act={"name":STREAM_NAME,"type":1,"url":STREAM_URL,"details":STREAM_NAME,"state":"Streaming",
          "buttons":[BTN_LABEL],"metadata":{"button_urls":[STREAM_URL]}}
    if li: act["assets"]={"large_image":li,"large_text":STREAM_NAME}
    while True:
        try:
            async with websockets.connect(GW,ping_interval=None,open_timeout=20,max_size=16*1024*1024) as ws:
                delay=5
                hello=json.loads(await ws.recv())
                iv=hello["d"]["heartbeat_interval"]/1000
                await ws.send(json.dumps({"op":2,"d":{"token":token,
                    "properties":{"os":"Windows","browser":"Discord Client","device":""},
                    "compress":False,"presence":{"since":None,"afk":False,"status":"online","activities":[act]}}}))
                seq=None
                async for raw in ws:
                    d=json.loads(raw)
                    if d.get("s"): seq=d["s"]
                    if d.get("t")=="READY":
                        u=d["d"]["user"]["username"]
                        print(f"[+] {u} streaming: {STREAM_NAME}")
                        await ws.send(json.dumps({"op":3,"d":{"since":None,"afk":False,"status":"online","activities":[act]}}))
                        if GUILD_ID and CHAN_ID:
                            await ws.send(json.dumps({"op":4,"d":{"guild_id":GUILD_ID,"channel_id":CHAN_ID,
                                "self_mute":False,"self_deaf":False,"self_video":True}}))
                    if d["op"] in (7,9): break
        except Exception as e:
            print(f"[!] {token[:20]} -> {e} — retry {delay}s")
            await asyncio.sleep(delay); delay=min(delay*2,60)

async def main():
    await asyncio.gather(*[stream_one(t) for t in TOKENS])

if __name__=="__main__":
    asyncio.run(main())
