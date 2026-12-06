"""Published copies hide the agent's name and street (possibly a real person's mailing address)."""
import re
def redact(t):
    t = t.replace('WILLIAM SIMMONS', '███████ ███████')
    t = re.sub(r'\b2924 UNIONVILLE ROAD\b', '#### ██████████ ROAD', t)
    return t
if __name__ == '__main__':
    import os
    H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    for a, b in [('private/plaintext_intended_full.txt', 'results/plaintext_intended.txt'),
                 ('private/plaintext_literal_full.txt', 'results/plaintext_literal.txt')]:
        s = open(os.path.join(H, a)).read(); r = redact(s)
        assert len(r) == len(s) and r != s
        open(os.path.join(H, b), 'w').write(r)
    print('ok')
