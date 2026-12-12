import certifi; certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import asyncio, json, edge_tts
TEXT = ("Yo! Kollectozam here. Meet KZVLT, Drop 01! "
 "Every pack is a two card oripa. One EX or RR, plus one guaranteed hit card. "
 "Sekali rip, confirm hit! "
 "It's easy. Pay by bank transfer, and your pack unlocks straight away. "
 "Rip! Swipe your digital pack open. "
 "Claim! Take home both real cards. "
 "Packs are limited, so grab yours now at kzvlt dot com!")
async def main():
    c = edge_tts.Communicate(TEXT, "en-US-AndrewMultilingualNeural", rate="+6%", pitch="+12Hz", boundary="WordBoundary")
    words=[]
    with open("vo.mp3","wb") as f:
        async for ch in c.stream():
            if ch["type"]=="audio": f.write(ch["data"])
            elif ch["type"]=="WordBoundary":
                words.append({"text":ch["text"],"start":ch["offset"]/1e7,"end":(ch["offset"]+ch["duration"])/1e7})
    json.dump(words,open("words.json","w"),indent=0)
    print(len(words), words[-1])
asyncio.run(main())
