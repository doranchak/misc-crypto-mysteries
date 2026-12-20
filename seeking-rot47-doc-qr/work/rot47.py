# ROT47 of the image transcription (and of OP's markdown-damaged comment text) -> Google Doc URL
import sys
def rot47(s):
    return ''.join(chr(33 + (ord(c) - 33 + 47) % 94) if 33 <= ord(c) <= 126 else c for c in s)
image_text = r'''9EEADi^^5@4D]8@@8=6]4@>^5@4F>6?E^5^`\_z'$qBseFt~<FB)%F8C&+}w(tg6_7_&+3t+6vA8x\"^65:E'''
rendered_comment = r'''9EEADi5@4D]8@@8=6]4@>5@4F>6?E5`_z'$qBseFt~<FB)%F8C&+}w(tg6_7_&+3t+6vA8x"65:E'''
print('image transcription :', image_text)
print('ROT47               :', rot47(image_text))
print('rendered comment     :', rendered_comment)
print('ROT47 (damaged)      :', rot47(rendered_comment))
print('round trip ok:', rot47(rot47(image_text)) == image_text)
