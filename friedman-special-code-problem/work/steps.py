"""Order in which the code-book was reconstructed, with the reasoning for each stage.
Every one of the 189 distinct groups appears in exactly one stage."""

STEPS = [
 dict(title="Names spelled letter by letter",
      why="The headers say the messages go between Generals SMITH and DAVIDSON, and the problem's note says the names "
          "are spelled out. Every message from Smith ends 40209 27521 22762 46896 20795 (five groups = S-M-I-T-H). "
          "Every message from Davidson ends 11719 00101 50932 22762 11719 40209 31222 30249 (eight groups = D-A-V-I-D-S-O-N). "
          "The checks agree: D appears twice in DAVID and 11719 appears twice, and I (22762) and S (40209) are the same "
          "in both names. Sorting the ten letters A D H I M N O S T V gives the same order as sorting their numbers, "
          "so this is a one-part code: the code-book lists words alphabetically and numbers them upward.",
      groups="40209 27521 22762 46896 20795 11719 00101 50932 31222 30249"),
 dict(title="The message frame",
      why="Some messages spell DAVIDSON as D-A-V-I-D + 43858, a group between S and T, so it is SON. Group 28715 opens "
          "every message and lies between M and N: MESSAGE. Group 19379 comes before every name and lies between G and H: GENERAL. "
          "Group 45504 is by far the most common (42 times), separates sentences, and lies between S and T: STOP. "
          "Each message ends 42707 14756 11719 GENERAL &lt;name&gt;. That is SIGN-E-D: SIGN lies between S and STOP, "
          "and 14756 lies between D and H, so it is E.",
      groups="43858 28715 19379 45504 42707 14756"),
 dict(title="Message numbers and addressing",
      why="The headers read MESSAGE x TO/FOR GENERAL y. Group 48332 is TO (in the T range) and 18324 is FOR (in the F range). "
          "The serial numbers then fall into place by their alphabetical position: FOUR 18567, SIX 42953, NUMBER FIVE 31142 17718, "
          "THREE 48001. Smith's messages are numbered 3, 4, 5, 6. Davidson's first message is MESSAGE ONE FIVE (31705 17718) "
          "and his second is SIXTEEN (42958, just after SIX). Smith then writes ACKNOWLEDGE YOUR MESSAGE FIFTEEN "
          "(17451 is just before FIVE, and 53608 comes near the end of the code, where YOUR belongs).",
      groups="48332 18324 18567 42953 17718 31142 48001 31705 42958 17451 00602 53608"),
 dict(title="Suffixes and the casualty report",
      why="Message 1 ends 49653 25474 E D SIXTEEN 53314 E D 01934 SIX 29284 I N 19073 STOP. With 19073 = G "
          "(between FURTHER and GENERAL) this reads TWO KILL-ED SIXTEEN WOUND-ED AND SIX MISS-ING, a casualty list. "
          "The line before it, 07411 38827 FOR 48365 18220 S, is CASUALTY REPORT FOR TODAY FOLLOW-S. "
          "The code adds -S, -ED, -ING and -LY by appending single-letter groups.",
      groups="19073 25474 53314 29284 49653 01934 07411 38827 48365 18220"),
 dict(title="The commonest small words",
      why="Frequent groups are matched to the short words that belong in their alphabetical slot: OF 31489, OUR 32157, WE 52215, "
          "ARE 02642 (WE ARE four times), WILL 52780, IN 23262 (it also supplies the IN of -ING), IS 24825 and IT 24871 "
          "(IS IT POSSIBLE), THE 47753, THAT 47728, THEY 47869, YOU 53601 (just before YOUR 53608), ON 31689 and AT 03157. "
          "15474 is ENEMY: it appears 8 times, always as the subject or object of an attack. 03222 is ATTACK, and "
          "03230 (ATTEMPT) is its immediate neighbour.",
      groups="31489 32157 52215 02642 52780 23262 24825 24871 47753 47728 47869 53601 31689 03157 15474 03222"),
 dict(title="Message 1: the warning",
      why="RECENT INFORMATION FROM CAPTURE-D PRISONER OF WAR INDICATE-S THAT ENEMY IS PLAN-ING TO ATTACK AT DAWN ON THURSDAY. "
          "Each guess must fit the gap between its known neighbours. For example, 11885 must be a word just after D, "
          "and DAWN fits; 48102 must lie between THREE and TO, and THURSDAY fits. "
          "The rest of the message is advice: KEEP YOUR FORCES ON ALERT, WE WILL PROVIDE AIR SUPPORT, KEEP IN RADIO CONTACT WITH "
          "OUR HEAD QUARTERS, ENEMY CAN BE EXPECTED TO ATTEMPT TO OVERRUN YOUR POSITIONS USING TANKS AND INFANTRY.",
      groups="38078 23903 18806 07103 36161 51923 23619 34719 11885 48102 18337 01393 25352 36659 01284 46424 37566 10129 53018 "
             "21282 37210 06887 04113 16423 03230 32356 40057 35436 50924 47169 23825"),
 dict(title="Message 2: Smith's reply",
      why="OUR TROOP-S HAVE BEEN PUT ON ALERT AND WE ARE PREPARE-D FOR ENEMY ATTACK. WE WILL STAY IN RADIO CONTACT WITH YOUR "
          "HEADQUARTERS. ANTI TANK WEAPON-S HAVE BEEN PUT IN POSITION ... CONFIDENT OF OUR ABILITY TO REPULSE THE ENEMY. "
          "OUR MORALE IS HIGH. WE DO NEED MORE AMMUNITION AND GASOLINE. IS IT POSSIBLE TO AIR DROP THESE SUPPLY-S? "
          "Several pairs of neighbouring words have nearly consecutive numbers, which confirms the readings: "
          "HEAD 21282 and HEADQUARTERS 21323, SUPPLY 46423 and SUPPORT 46424, POSITION 35436 and POSSIBLE 35464.",
      groups="49223 21220 04382 37022 35854 45135 21323 02194 52261 09769 00224 38901 29673 21817 13864 30472 29702 "
             "01781 19275 35464 14466 47862 46423"),
 dict(title="Message 3: the plan",
      why="The captured prisoner is FROM ENEMY-S EIGHTH DIVISION. HIS UNIT HAS MOVE-D INTO THE VICINITY OF HILL NINE EIGHT ZERO ZERO, "
          "and ALL DIVISION-A-L TROOPS HAVE BEEN SPECIAL-L-Y BRIEF-ED FOR OPERATIONS TO COMMENCE AT TWELVE HUNDRED HOURS. "
          "Davidson's counter-measures: a BRIGADE OF HEAVY ARTILLERY FROM ARMY RESERVE FORCES, and a DIVISION OF P-A-R-A TROOPS "
          "TO JUMP BEHIND ENEMY FORCES NOW CONCENTRATE-D AROUND HILL NINETY EIGHT HUNDRED. "
          "The single letters L 25689, P 32608, R 37433 and Y 53491 each fall where that letter begins in the code.",
      groups="19018 01829 15014 13851 21921 50358 21165 29873 24514 51431 21865 30780 15012 53664 01453 25689 44175 53491 "
             "06051 31811 09263 49608 22490 22337 10751 47918 06086 06058 21453 02863 02775 38931 00729 32608 37433 25225 "
             "04435 31110 09605 02786 30788 00971"),
 dict(title="Message 4: the medical crisis",
      why="WE URGE-N-T-L-Y NEED TO AIR EVACUATE TWENTY SIX WOUND-ED. OUR MEDICAL FACILITY IS NOT ABLE TO HANDLE THESE WOUND-ED "
          "CASE-S AS IT IS NOW ALMOST COMPLETE-L-Y FILL-ED. WE ALSO HAVE ONLY TWO DOCTOR-S AVAILABLE ... ADDITIONAL DOCTOR-S AND "
          "NURSE-S ASSIGN-ED TO THIS COMMAND. PLEASE REPLY SOON-E-S-T. "
          "More consecutive pairs back these readings up: REPLY 38826 / REPORT 38827, ADDITION 00729 / ADDITIONAL 00730, "
          "ONE 31705 / ONLY 31712.",
      groups="50882 16076 49611 28511 16762 31026 00240 20966 07321 02876 01558 09475 17507 01599 31712 13915 03444 00730 "
             "31176 03031 09251 34876 38826 43872"),
 dict(title="Messages 5 and 6: the lost brigade",
      why="WE HAVE LOST CONTACT WITH SIXTH BRIGADE EAST OF US. CAN YOU REACH THEM BY TELEPHONE? Sixteen minutes later: "
          "CANCEL OUR MESSAGE ... WE HAVE JUST ESTABLISH-ED RADIO CONTACT WITH SIXTH BRIGADE. THEY ADVISE THAT THEY ARE "
          "RUN-N-IN-G LOW ON AMMUNITION AND ENEMY HAS MADE FOUR PROBE-IN-G ATTACK-S IN LAST TWENTY FOUR HOUR-S.",
      groups="27262 42959 14816 50920 37923 47762 06580 47425 06911 25278 15965 27312 27569 36212 26010"),
]

# Groups whose reading is less certain: (alternatives / reason)
DOUBTS = {
 "38078": 'Seen once, as the opening word of the report in Message 1. RECENT fits the sentence best, and of the candidates tested it is the closest fit by position (figures below). RECEIVED cannot be ruled out.',
 "47425": "TELEPHONE or TELEGRAPH: both fall in the gap between TANK and THAT. TELEPHONE reads more naturally.",
 "19275": "GASOLINE or GAS: both fall between G and GENERAL.",
 "13864": 'DO (WE DO NEED MORE AMMUNITION). Only DO-words fit between DIVISION and DOCTOR. The position test is unreliable here: the web-derived word list fills this narrow gap with abbreviations such as DJ, DMCA and DNA.',
 "01453": "ALL (AND ALL DIVISIONAL TROOPS). It lies between ALERT and ALMOST.",
 "16762": "FACILITY (the number does not show whether it is singular or plural).",
 "37210": "QUARTER (HEAD QUARTER-S in Message 1; Message 2 uses the single group HEADQUARTERS 21323).",
 "34719": "PLAN, followed by I-N-G. The coder spelled the suffix without doubling the N.",
 "50920": 'US (SIXTH BRIGADE EAST OF US). It is 4 numbers before USE 50924, which appears in USE-I-N-G. The position test is unreliable for this narrow gap (the word list includes URL, URUGUAY and similar).',
 "06911": "CANCEL. Message 6 reads CANCEL OUR MESSAGE FIFTEEN, but Smith's previous message was FIVE, and Message 6 "
          "reverses Message 5. The text probably has FIFTEEN (17451) where FIVE (17718) was meant.",
}
