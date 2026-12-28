# Collects post/comment text from the saved Reddit page and Wayback snapshots into src/ JSON files.
import sys,json,re,subprocess
S=sys.argv[1]
sys.path.insert(0,S)
# 1) r/CipherBrowser wnob3f
saved=subprocess.run(['/opt/homebrew/bin/python3.11','-I',S+'/ext2.py']+[sys.argv[2]],capture_output=True,text=True).stdout
cb={'post':{'id':'wnob3f','subreddit':'CipherBrowser','author':'RaddSauce','created':'2022-08-13T20:51:09Z','title':'Need help determining what type of Cipher this is',
 'url':'https://www.reddit.com/r/CipherBrowser/comments/wnob3f/need_help_determining_what_type_of_cipher_this_is/',
 'selftext':'136 67 12 186 127 24 125 181 42 51 132 109 57 115 101 129 176 76 135 100 138 94 6 156 169 67 133 96 130 175 161 16 118 81 130 17 158 126 149','score':2},
 'comments':[
  {'id':'ik8zv6e','author':'LordKitchenersValet','created':'2022-08-14 (Wayback 20220814131341)','parent':'t3_wnob3f','body':'Not answered yet, but monitor this:https://www.reddit.com/r/codebreak/comments/wnz4dh/help_me_with_a_code/','source':'Wayback; not in the saved page (deleted later)'},
  {'id':'iketqdl','author':'BillyCheese1969 (later [deleted], "Comment removed by moderator")','created':'2022-08-15T18:01:36Z','parent':'t3_wnob3f','score':3,'body':"I see you're hunting for treasure",'source':'Wayback 20220815180437 (before removal)'},
  {'id':'ilp3yjy','author':'Albchosen','created':'2022-08-25T05:21:40Z','parent':'t3_wnob3f','score':3,'body':'that must be octal','source':'saved page'},
  {'id':'ilxq3kl','author':'RaddSauce (OP)','created':'2022-08-26T23:34:53Z','parent':'t1_iketqdl','score':1,'body':'You got any luck on the cipher?','source':'saved page'}],
 'related':{'r/codebreak wnz4dh (u/AncientMinute1634, "Help me with a code?", 2022-08-14)':{'ik8zgyh u/LordKitchenersValet':'67 and 130 are the only numbers that repeat. There are 39 numbers, (and 37 unique ones). The numbers are wrong for ASCII. [five-number groups follow]'}}}
json.dump(cb,open('src/reddit_cipherbrowser_wnob3f/thread.json','w'),indent=1,ensure_ascii=False)
# 2) r/codes wsj7bp
com=[json.loads(l) for l in open(S+'/codes_comments.jsonl')]
for c in com: c.pop('src',None); c.pop('parent',None)
codes={'post':{'id':'wsj7bp','subreddit':'codes','author':'spoilerdudegetrekt','created_utc':1660928722,'title':'Create QR code from 4 sets of 10 three digit numbers','flair':'Unsolved',
 'url':'https://www.reddit.com/r/codes/comments/wsj7bp/create_qr_code_from_4_sets_of_10_three_digit/',
 'selftext':" I need to get a QR code by decoding the following: No key or question was provided.\n\n 136 67 12 186 127 24 125 181 42 51 \n\n 132 109 57 115 101 129 176 76 135 \n\n 100 138 94 6 156 169 67 133 96 130 \n\n 175 161 16 118 81 130 17 158 126 149   \n\n\nI've tried using decimial to decode this and it didn't work. Any thoughts or ideas?\n\n&#x200B;\n\nV sbyybjrq gur ehyrf",
 'source':'reddit-codes-index/data/posts_raw.jsonl (local index)'},
 'comments':com,'comments_source':'old.reddit.com comment permalinks in the Wayback Machine (2022-08-19 .. 2023); comment il28w9e not recoverable'}
json.dump(codes,open('src/reddit_codes_wsj7bp/thread.json','w'),indent=1,ensure_ascii=False)
print('ok',len(com))
