def load(path='work/messages.txt'):
    msgs=[];cur=None
    for line in open(path):
        if line.startswith('#'):
            cur={'hdr':line[2:].strip(),'g':[]};msgs.append(cur)
        elif line.strip(): cur['g']+=line.split()
    return msgs
