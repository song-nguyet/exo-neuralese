"""Reference Python model for the Exo-Neuralese space/alien-tech protocol."""
from fractions import Fraction

def encode(a, b):
    return (a, b, a + b)

def recover_01(a, b): return (a, b)
def recover_02(a, c): return (a, c - a)
def recover_12(b, c): return (c - b, b)

def encode_xor(a, b):
    return (a, b, a ^ b)

def recover_xor_01(a, b): return (a, b)
def recover_xor_02(a, c): return (a, c ^ a)
def recover_xor_12(b, c): return (c ^ b, b)

def parity4(x):
    return sum((x >> i) & 1 for i in range(4)) % 2

def flip_bit(x, b):
    return x ^ (1 << b)

def fold_flips(x, bits):
    for b in bits:
        x = flip_bit(x, b)
    return x

def odd_b(n):
    return n % 2 == 1

def popcount4(x):
    return bin(x).count("1")

def quorum_intersect(a, b):
    return popcount4(a) >= 3 and popcount4(b) >= 3 and (a & b) != 0

def popcount_n(n, x):
    return sum((x >> i) & 1 for i in range(n))

def quorum_intersect_n(n, threshold, a, b):
    return (popcount_n(n, a) >= threshold and
            popcount_n(n, b) >= threshold and (a & b) != 0)

def parity_n(n, x):
    return popcount_n(n, x) % 2

def parity8(x):
    return parity_n(8, x)

def maj3(a, b, c):
    return 1 if a + b + c >= 2 else 0

def delivery(send, hops, hop_delay):
    return send + hops * hop_delay

def ratchet(cur, received):
    return received if cur < received else cur

def enqueue(q, packet_id):
    return list(q) + [packet_id]

def deliver_one(pending, delivered):
    if not pending:
        return None
    p, rest = pending[0], list(pending[1:])
    return rest, [p] + list(delivered)

def ingest_packet(cur_epoch, seen, epoch, packet_id):
    next_epoch = ratchet(cur_epoch, epoch)
    key = (epoch, packet_id)
    new_seen = list(seen) if key in seen else [key] + list(seen)
    return next_epoch, new_seen

def admit_packet(seen, packet_id):
    """Return updated seen list if accepted, or None on replay."""
    if packet_id in seen:
        return None
    return [packet_id] + list(seen)

def causal(a, b):
    """a=(t,x), b=(t,x); true iff |dx| <= dt and dt >= 0."""
    dt, dx = b[0] - a[0], b[1] - a[1]
    return dt >= abs(dx)

FRAME_BYTES = 4 + 1 + 1 + 4 + 4 + 8 + 24 + 6 + 12  # 64
FIELD_OFFSETS = (0, 4, 5, 6, 10, 14, 22, 46, 52)
FIELD_SIZES = (4, 1, 1, 4, 4, 8, 24, 6, 12)
