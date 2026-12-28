import random
pt="CONGRATULATIONSYOUHAVECRACKEDTHECODESENDMEAPRIVATEMESSAGEWITHTHEWORDBELOWTOCLAIMYOURTREATNOW"[:92]
def columnar(p,key):
    w=len(key);order=sorted(range(w),key=lambda i:key[i])
    return ''.join(p[i::w] for i in order)
random.seed(3)
key=random.sample(range(8),8)
print(columnar(pt,key))
