import hashlib
class CounterRandom:
    """Reproducible hash stream, with rejection to avoid modulo bias."""

    def __init__(self, seed_hex):
        self.seed = seed_hex
        self.counter = 0

    def randbelow(self, n):
        if n <= 0:
            raise ValueError('Nonpositive range')
        limit = (1 << 256) // n * n
        while True:
            x = int.from_bytes(hashlib.sha256(f'{self.seed}|{self.counter}'.encode('ascii')).digest(), 'big')
            self.counter += 1
            if x < limit:
                return x % n

def seed(master, scope, stage):
    return hashlib.sha256(f'BCN-HARMONIZED|{master}|{scope}|{stage}'.encode('ascii')).hexdigest()

def sample(population, k, seed_hex):
    if k > len(population):
        raise ValueError('Insufficient eligible addresses')
    rng = CounterRandom(seed_hex)
    indices = list(range(len(population)))
    for i in range(k):
        j = i + rng.randbelow(len(indices) - i)
        indices[i], indices[j] = (indices[j], indices[i])
    return sorted([population[i] for i in indices[:k]], key=lambda r: r['address_id'])

def packages(k, total, seed_hex):
    if total < k:
        raise ValueError('Cannot give a positive count to every customer')
    q = [1] * k
    rng = CounterRandom(seed_hex)
    for _ in range(total - k):
        q[rng.randbelow(k)] += 1
    return q
