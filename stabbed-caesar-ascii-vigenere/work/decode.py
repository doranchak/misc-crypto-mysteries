import json, re, sys
d = json.load(open(sys.argv[1]))
st = [p for p in d['data'] if p['id']=='1yj997k'][0]['selftext']
def caesar(s, k):
    out=[]
    for ch in s:
        if 'a'<=ch<='z': out.append(chr((ord(ch)-97+k)%26+97))
        elif 'A'<=ch<='Z': out.append(chr((ord(ch)-65+k)%26+65))
        else: out.append(ch)
    return ''.join(out)
L1 = caesar(st, -23)  # undo ROT23 (= shift forward 3)
print('LAYER1 (undo Caesar 23):'); print(L1[:120])
# layer 2: char(NN)
L2 = re.sub(r'char\((\d+)\)', lambda m: chr(int(m.group(1))), L1)
L2 = L2.replace(' ',' ')
print('LAYER2:'); print(L2)
