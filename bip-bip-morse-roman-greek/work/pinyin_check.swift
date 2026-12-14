import Foundation
for w in ["逼", "必", "哔哔", "逼必"] {
  let s = NSMutableString(string: w)
  CFStringTransform(s, nil, kCFStringTransformMandarinLatin, false)
  print(w, s)
}
