"""Transcription of the two notebook pages (read from the film frames)."""
SALTER_TEXT=["ROYTR GWYRC YTROCXM","37Y RQY LLMONXY","TLMYES 479XY TMN","GYLETTRTE EVRCH 179X"]
HEADER="1 1 2 3 4 5 6 7 8 9 10 11 12"
TABLE={2:"EFGAKBLMOXCUD",3:"GPANLDEXCLRVW",4:"LQJOCEFTHMTV",5:"MRSPBIWDKOUX"}
SALTER_FOOT=["49","60","TEXT"]
STERNWOOD=[
 ["JEVTWQP IXGYLTWIP","IPTRS GWYOGWT TRS","PSWOX XYW"],
 ["RTFGO BLMPD CXRVE","GPAN LDXEC LRVLQ","WKOUX JOCEFH XE"],
 ["WFEL DTXMOCH CRTU"],
 ["RT4 TH5","RS6 TR5"],
 ["SK4 RQRS 11 F 41"],
 ["GTOAB LEXIN"],["LDXCD TRUCX"]]
def letters(s): return "".join(c for c in s if c.isalpha())
def block(i): return letters("".join(STERNWOOD[i]))
