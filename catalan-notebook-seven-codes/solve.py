#!/usr/bin/env python3
"""Verifier for the solved lines of u/nixrero's seven-code page (r/codes l7rewf).

Line 1: Catalan written backwards.
Line 2: Caesar shift +1 (Catalan).
Line 7: progressive Caesar in English: the n-th letter (spaces and the
        writer's scribbled-out letters skipped) is shifted forward by n.
        The writer slipped in a few places; the table shows where.

Run:  python3 solve.py
"""
import json

A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def caesar(s, k):
    return "".join(A[(A.index(c) + k) % 26] if c in A else c for c in s)


def progressive(s, start=1, step=1, decrypt=False):
    out, n = [], 0
    for c in s:
        if c in A:
            k = start + step * n
            out.append(A[(A.index(c) + (-k if decrypt else k)) % 26])
            n += 1
        else:
            out.append(c)
    return "".join(out)


def main():
    t = json.load(open("transcription.json", encoding="utf-8"))
    sec = {s["id"]: s for s in t["sections"]}

    # Line 1
    l1 = sec[1]["transcription"]
    words = l1.replace(",", " ,").replace(".", " .").split()
    rev = " ".join(w[::-1] for w in words).replace(" ,", ",").replace(" .", ".")
    print("Line 1 :", l1)
    print("   ->   ", rev)
    print("   Catalan: 'Naturalment, ara escriure diferents codis.' = 'Naturally, now I'll write different codes.'")
    # each word is reversed in place, word order kept (ARA reads the same both ways)

    # Line 2
    l2 = sec[2]["transcription"]
    print("\nLine 2 :", l2, "->", caesar(l2, -1), " Catalan 'Com estas?' = 'How are you?'")

    # Line 7
    ct = sec[7]["transcription"].replace(" / ", " ").replace("#", "")
    pt = "IF YOU DECODE THIS MESSAGE YOU WILL GET A REWARD"
    print("\nLine 7 :", ct)
    print("   decrypted with shift n (as written):", progressive(ct, decrypt=True))
    print("   intended plaintext :", pt)
    ideal = progressive(pt)
    print("   ideal encryption   :", ideal)
    print("   on the page        :", ct)
    c2 = ct.replace(" ", "")
    p2 = pt.replace(" ", "")
    print("\n   n  plain  page  shift-used  should-be")
    slips = 0
    for i, (c, p) in enumerate(zip(c2, p2), 1):
        used = (A.index(c) - A.index(p)) % 26
        want = i % 26
        flag = "" if used == want else "   <- slip"
        slips += bool(flag)
        print(f"  {i:2d}    {p}     {c}       {used:2d}         {want:2d}{flag}")
    print(f"\n   {len(p2)} letters, {len(p2) - slips} with the right shift, {slips} slips")


if __name__ == "__main__":
    main()
