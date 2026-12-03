import re,sys,base64,gzip,json
s=open(sys.argv[1]).read()
b=max(re.findall(r'[A-Za-z0-9+/=]{200,}',s),key=len)
d=json.loads(gzip.decompress(base64.b64decode(b)))
print({k:(type(v).__name__, len(v) if hasattr(v,'__len__') else v) for k,v in d.items()})
open(sys.argv[2],'w').write(json.dumps(d))
