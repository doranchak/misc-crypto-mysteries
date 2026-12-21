"""Last d decimal digits of Graham's number (a power tower of 3s; last digits stabilise)."""
def graham_tail(d):
    m = 10 ** d; x = 3
    for _ in range(d + 10):
        x = pow(3, x, m)
    return str(x).zfill(d)
if __name__ == '__main__':
    print(graham_tail(100))
