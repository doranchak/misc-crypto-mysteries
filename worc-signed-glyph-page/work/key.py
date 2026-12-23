"""Key found by the homophonic solver (azsolve, 5-grams) and refined by hand: three word-divider signs, digits from context."""
KEY = {
 'A': 'A', 'V': 'A', 'M': 'B', 'N': 'C', 'O': 'D', 'H': 'E', 'T': 'F', 'd': 'G', 'U': 'H', '.I': 'I',
 'R': 'J', 'X': 'K', 'F': 'L', 'K': 'M', 'S2': 'N', 'P': 'O', 'Y': 'P', 'y': 'R', 'Z': 'S', 'B1': 'T',
 'W': 'U', 'L': 'V', 'G': 'W', 'x': 'Y',
 'Q': ' ', 'B3': ' ', 'D': ' ',          # three different word dividers
 '$': '5', 'J': '1', 'n': '0', 'E': '0',  # digits (from "such as 5, 10 or 15" context)
}
