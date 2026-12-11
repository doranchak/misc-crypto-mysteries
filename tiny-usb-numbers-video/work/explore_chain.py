# Explore the decoding chain on OP's typed page-1 transcription (comment g6j7byw).
import re, base64, sys
txt = open(sys.argv[1]).read()
nums = [int(x) for x in re.findall(r'\d+', txt)]
if nums and nums[0] == 1 and 'Page 1' in txt: nums = nums[1:]   # drop "Page 1" label
print('count', len(nums), 'set', sorted(set(nums)))
A = {n: chr(64+n) for n in range(1, 27)}
s = ''.join(A[n] for n in nums)
print(s[:120])
# case fix: lowercase x, w, g (as u/indires)
s2 = s.replace('X','x').replace('W','w').replace('G','g')
pad = s2[:len(s2)//4*4]
b = base64.b64decode(pad)
print(b[:200])
t = b.decode('latin1')
c1 = ''.join(chr(int(w, 2)) for w in t.split() if set(w) <= set('01'))
print('L4 (binary->ascii):', c1[:120])
# pairs as hex
c2 = bytes.fromhex(re.sub(r'[^0-9a-fA-F]', '', c1)[:len(re.sub(r'[^0-9a-fA-F]', '', c1))//2*2]).decode('latin1')
print('L5 (hex->ascii):', c2[:150])
c3 = ''.join(chr(int(w)) for w in c2.split() if w.isdigit() and int(w) < 256)
print('L6 (decimal->ascii):', c3[:200])
