# Check the published answer to Kit Palencar's 2019 "13th casque" hint note (r/codes elwi05):
# take every 13th word, wrapping around ("wheel"), until 11 words are collected.
NOTE = """SOME CLUES HAVE BEEN FOUND OTHERS HAVE BEEN OVERLOOKED TO FIND THE TREASURE GROUND
YOU MUST REFER TO A BOOK A PUZZLE IS YET TO BE SOLVED DIRECTING TO A PLACE
SOME THINKING THAT IS ALL NOW BEGINS THE RACE GOOD LUCK JM"""
w = NOTE.split()
print(len(w), 'words')
for n_words, label in ((len(w), 'with GOOD LUCK -JM'), (len(w) - 3, 'poem only'), (len(w) - 1, 'without JM')):
    pos, out = 0, []
    for _ in range(11):
        pos = (pos + 13 - 1) % n_words + 1     # 1-based, step 13 with wraparound
        out.append(w[pos - 1])
    print(f'{label:20s} N={n_words}:', ' '.join(out))
