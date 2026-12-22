import base64,hashlib,time,urllib.parse,json,urllib.request,sys
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
APP_ID="9e9fb94330d97833acfbc041ee1a76793f1bc691"
KEY=RSA.import_key(open("fofa_priv.pem").read())
def sign(params):
    r={}
    for o in params:
        v=params[o]
        if str(v)!="": r[o]=str(v)
    a="".join(f"{k}{r[k]}" for k in sorted(r))
    h=SHA256.new(a.encode()); return base64.b64encode(pkcs1_15.new(KEY).sign(h)).decode()
def build(q,size=100,page=1,fields="host,ip,port"):
    p={"qbase64":base64.b64encode(q.encode()).decode(),"size":str(size),"page":str(page),
       "fields":fields,"ts":str(int(time.time()*1000)),"lang":"en"}
    p["sign"]=sign(p); p["app_id"]=APP_ID
    return "https://api.fofa.info/v1/search?"+urllib.parse.urlencode(p)
QUERIES=['port="3000"','port="3001"','body="flowiseChatbotConfig"','body="/api/v1/apikey"','body="public-chatflows"']
out=open("out.jsonl","w")
for q in QUERIES:
    url=build(q)
    for attempt in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=30)
            body=r.read().decode()
            break
        except Exception as e:
            body='{"code":"EXC","message":"%s"}'%e
            time.sleep(3)
    out.write(json.dumps({"q":q,"body":body})+"\n"); out.flush()
    print(q,body[:200])
out.close()
