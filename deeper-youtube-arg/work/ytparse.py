import re,json,sys
def initial(path):
    h=open(path,encoding='utf-8').read()
    m=re.search(r'var ytInitialData = (\{.*?\});</script>',h)
    return json.loads(m.group(1)) if m else None
def player(path):
    h=open(path,encoding='utf-8').read()
    m=re.search(r'var ytInitialPlayerResponse = (\{.*?\});(?:var|</script>)',h)
    return json.loads(m.group(1)) if m else None
def walk(o,key,out):
    if isinstance(o,dict):
        for k,v in o.items():
            if k==key: out.append(v)
            walk(v,key,out)
    elif isinstance(o,list):
        for v in o: walk(v,key,out)
    return out
