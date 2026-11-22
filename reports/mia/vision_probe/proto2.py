import json, sys, httpx
from scriptengine.cli import series_paths
from scriptengine import anime_scenes as A
from scriptengine.stores.facts import FactStore
key=sys.argv[1]; system=open(sys.argv[2]).read(); names=sys.argv[3:]
p=series_paths("mia"); doc=A._documents(p,key)[0]
idx={s["sheet"]:s for s in json.load(open(A.anime_dir(p,"sheets",key,"index.json")))}
shots={s["shot"]:s for s in json.load(open(A.anime_dir(p,"shots",f"{key}.json")))["shots"]}
with FactStore(p.facts_db) as s:
    cast=A.cast_for(s,doc["page"]); syn=A.synopsis_for(s,doc["page"]); ad=A.adapted_for(s,doc["page"])
ref=A.cast_sheet(cast,A.portraits(p),A.anime_dir(p,"cast",f"{key}.jpg"))
for name in names:
    sheet=idx[name]; ss=[shots[n] for n in sheet["shots"]]
    text,li=A.prompt_for("mia",doc,ss,cast,syn,ad)
    content=[{"type":"text","text":"Reference portraits of the cast:"},{"type":"image_url","image_url":{"url":A.image_data_uri(ref)}}]+A.sheet_images(p,key,sheet)+[{"type":"text","text":text}]
    r=httpx.post("http://127.0.0.1:18080/v1/chat/completions",json={"model":"qwen3.8-27b-ninfer","temperature":0,"max_tokens":6000,"messages":[{"role":"system","content":system},{"role":"user","content":content}]},timeout=900)
    j=r.json(); ans=j["choices"][0]["message"].get("content") or ""
    st=A.settle(A.parse_answer(ans),ss,cast,li)
    print("##",name, j["usage"])
    m=__import__("re").search(r'"people"\s*:\s*(\{[^{}]*\})',ans); print("people:",m.group(1)[:600] if m else "-")
    for sh in st["shots"]: print(sh["shot"],sh["characters"],"|",sh["action"][:150])
    print("speakers",st["speakers"])
