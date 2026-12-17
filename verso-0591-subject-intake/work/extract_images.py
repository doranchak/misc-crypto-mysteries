# extract data-URI images from a decrypted stage JSON: python3 -I extract_images.py <stage.json> <outprefix>
import json, re, base64, sys
d = json.load(open(sys.argv[1]))
for i, m in enumerate(re.finditer(r'src="data:image/(\w+);base64,([^"]+)"[^>]*alt="([^"]*)"', d['html'])):
    fn = f"{sys.argv[2]}_{i}_{m.group(3).replace(' ', '_')}.{m.group(1)}"
    open(fn, 'wb').write(base64.b64decode(m.group(2)))
    print(fn)
