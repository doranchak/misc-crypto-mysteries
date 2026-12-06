/* written by work/blind_solve.js */
(typeof window !== "undefined" ? window : globalThis).ZBLIND_RESULTS = {
 "meta": {
  "keys": 30,
  "algos": [
   "DES",
   "Blowfish",
   "Blowfish-compat",
   "RC2",
   "XTEA",
   "Rijndael-128",
   "Rijndael-192",
   "Rijndael-256",
   "Serpent",
   "Twofish",
   "SAFER+",
   "LOKI97"
  ],
  "modes": [
   "CFB-8",
   "full-block CFB",
   "CBC",
   "ECB",
   "OFB-8",
   "full-block OFB"
  ],
  "window": 48,
  "pOk": 0.421875,
  "date": "2026-12-06"
 },
 "runs": {
  "tg4": {
   "ok": true,
   "damaged": false,
   "trials": 2700,
   "ms": 84,
   "path": [
    {
     "op": "Base64 → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "XXTEA, key “TheGiant”",
     "trials": 2700,
     "hits": 1,
     "modern": true
    }
   ],
   "text": "Even though I put a bullet in his brain, I believe the summoning key was successful in extracting him…I mean…me… I hope you get him Maxis."
  },
  "tg4_tracker_before_solve": {
   "ok": false,
   "damaged": false,
   "trials": 486795,
   "ms": 2385,
   "path": [],
   "text": "kCmlgFi6GUJNgkNI1Q41fbfyLoCFTCvIqkZiI0KIAXAzP1U1uy1BE4UfPBfpKmmLObjYnQNRBaPtKiVWzc5A4v0w3xle8FOhAGJZ7g4in0wndJxMOvO3dc1M82at2T6935roTqyWDgtGD/hwwRF3oHqFM5Vcw1JtINbsgWRm4o4/quEDkZ7x1B275bX3/Fo1"
  },
  "rev1": {
   "ok": true,
   "damaged": false,
   "trials": 91320,
   "ms": 427,
   "path": [
    {
     "op": "Beaufort with key “ZOMBIES” over A–Z a–z, then Base64 → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "RC2 ECB, key “Zombies”",
     "trials": 85920,
     "hits": 1,
     "modern": true
    },
    {
     "op": "reverse (the “=” padding is at the front), Base64 → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "Rijndael-256 ECB, key “Zombies”",
     "trials": 2700,
     "hits": 1,
     "modern": true
    }
   ],
   "text": "The many worlds are now one.\n"
  },
  "rev2": {
   "ok": true,
   "damaged": true,
   "trials": 2221,
   "ms": 41,
   "path": [
    {
     "op": "hex → bytes (1 stray non-hex character dropped)",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "Base64 → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "DES CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2220,
     "hits": 1,
     "modern": true
    },
    {
     "op": "Bacon (A/B groups of 5, 26-letter)",
     "trials": 0,
     "hits": 0,
     "modern": false
    }
   ],
   "text": "SAMANTHA FINALLY LEFT THE HOUSE TODAY SHE WAS THE LAST ONE I UNDERSTAND HOW HARD IT WAS FOR HER BUT SHE KNOWS THIS WORLD IS BIG AND BEAUTIFUL AND NEEDS TO BE EXPLORED I AM SURE SHE WILL SEE THE OTHERS ALONG HER TRAVELS HONESTLY I WILL MISS HER THE MOST I MUST ADMIT IT LOOKS LIKE I AM NOT NEEDED ANYMORE RETIREMENT HERE I COME IT S TIME TO PACK UP ALL THE CHALK BOXES AND MACHINES AND GO BEHIND THE S"
  },
  "rev5": {
   "ok": true,
   "damaged": false,
   "trials": 9150,
   "ms": 57,
   "path": [
    {
     "op": "Base64 → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "RC2 CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2580,
     "hits": 1,
     "modern": true
    },
    {
     "op": "reverse the hex string, hex → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "Blowfish CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2190,
     "hits": 1,
     "modern": true
    },
    {
     "op": "Base64 → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "LOKI97 CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2190,
     "hits": 1,
     "modern": true
    }
   ],
   "text": "August, 1946. OSS report final T-7. All of the Group 935 and Division 9 facilities we were able to procure have been dismantled and crated. We have 215 scientists heading back to the United States for orientation.\nJuly, 1947. OSS asset transfer request. We are requesting that Dr. Shuster be transferred to Broomstick and the Titan Project because of extensive intimacy with Group 935’s long range ro"
  },
  "rev6": {
   "ok": true,
   "damaged": false,
   "trials": 4515,
   "ms": 27,
   "path": [
    {
     "op": "3-digit decimal codes → characters",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "reverse the hex string, hex → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "Serpent CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2190,
     "hits": 1,
     "modern": true
    },
    {
     "op": "keyword substitution (ZOMBIESACDFGHJKLNPQRTUVWXY)",
     "trials": 0,
     "hits": 0,
     "modern": false
    }
   ],
   "text": "oh zombies what will we do when your gone life without you will be dull but it is time to go somewhere new and sing a new song"
  },
  "rev7": {
   "ok": false,
   "damaged": false,
   "trials": 4515,
   "ms": 31,
   "path": [],
   "text": "83 B57B2 C3434 697F6 FCA3F 8EAD6 63C42 B7F20 041B5 B6A0D A4AE0 AD24B 93B27 FF54C\n6E79A 1136E 36860 C69C7 2D497 CDC98 2D49C D25B3 FCB36 D934C F0D31 512AF A78E6 26FFD\n81CAC AAED6 226DA CD449 86768 3A2E0 B9E64 406C6 10C14 04907 51A9D 4A5F2 4475C 91C91\n9AE5E 89D79 477DB 2B29C 5444D EA362 54E94 A14A7 58C42 096FE BD177 739B3 A4185 6272A\nD9A2F 9554F 80E68 504F9 2451C 27D00 68013 8373A FB6C2 91439 F7E83 A"
  },
  "rev8": {
   "ok": true,
   "damaged": true,
   "trials": 4380,
   "ms": 24,
   "path": [
    {
     "op": "hex → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "reverse the hex string, hex → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "Blowfish-compat CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2190,
     "hits": 1,
     "modern": true
    },
    {
     "op": "Base64 → bytes (damaged stretches decoded around)",
     "trials": 0,
     "hits": 0,
     "modern": false
    }
   ],
   "text": "Final entry: I have run out of pages for this journal so it seems fitting that this is my last entry. I am leaving the house today for good, and I dont think I will ever return. Father has been gone for many years now, and I miss him. I think of him often. Monty says he is not dead but has just evolved into a new form. I guess you can say that Monty is my father now, really the father to all of us"
  },
  "rev9": {
   "ok": true,
   "damaged": false,
   "trials": 4380,
   "ms": 38,
   "path": [
    {
     "op": "Base64 → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "DES CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2190,
     "hits": 1,
     "modern": true
    },
    {
     "op": "3-digit decimal codes → characters",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "reverse (the “=” padding is at the front), Base64 → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "Twofish CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2190,
     "hits": 1,
     "modern": true
    }
   ],
   "text": "My love we are now flowing among the stars, among creation, as one. I love this feeling. Me too. Where shall we go. Everywhere my love…Everywhere.\n"
  },
  "rev10": {
   "ok": true,
   "damaged": false,
   "trials": 6570,
   "ms": 36,
   "path": [
    {
     "op": "hex → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "RC4, key “Zombies”",
     "trials": 2190,
     "hits": 1,
     "modern": true
    },
    {
     "op": "3-digit octal codes → characters",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "hex → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "SAFER+ CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2190,
     "hits": 1,
     "modern": true
    }
   ],
   "text": "With the blood secured, Samuel, Russman, Abigail, and Marlton have been taken care of permanently. I buried them under the island prison below the lab. No one will ever find them. Not even Monty. There is not much time left. –R\n\n\n\n"
  },
  "rev11": {
   "ok": false,
   "damaged": false,
   "trials": 135,
   "ms": 7,
   "path": [],
   "text": "bx re yh zy bf lm kt ut yg se tb sx ky co jh km aq we tx wx cy ji ut vt kn vc gx aw ij av qn lg ef fj uq bd kn sv cx fn je wr rk kn cg aw xq vn zf li fh vz wt ta ia ij zf eh uf tj qm yg hl yq cx ij vw ig de qz tg nj rs er vk tm sa yv tw hr hs lt vy kr qc tv gh hb jn yb qh er ut gk et cs wv jl rh xo wr ex hr xt zi kc xs qs fd wd cm ku ah fh fj lf ui ly sh vf au xm hx qw dl gi cx vb dh wt xm kv un e"
  },
  "rev12": {
   "ok": true,
   "damaged": false,
   "trials": 2325,
   "ms": 14,
   "path": [
    {
     "op": "hex → bytes",
     "trials": 0,
     "hits": 0,
     "modern": false
    },
    {
     "op": "XTEA CFB-8, key “Zombies”, IV ASCII \"0\"s",
     "trials": 2190,
     "hits": 1,
     "modern": true
    },
    {
     "op": "reverse, ROT −6",
     "trials": 0,
     "hits": 0,
     "modern": false
    }
   ],
   "text": "Now that the many worlds are one, it has all reset. There are no Apothicon, Keepers, or 115 knocking around to cause trouble.  Now I can focus on the children, making sure they grow up in a better place. –M"
  }
 }
};
if (typeof module !== "undefined") module.exports = (typeof window !== "undefined" ? window : globalThis).ZBLIND_RESULTS;
