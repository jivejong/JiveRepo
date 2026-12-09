// The only source of randomness for readings.

const UINT32_RANGE = 2 ** 32;

const cryptoWord = () => crypto.getRandomValues(new Uint32Array(1))[0];

export function createRng(nextWord = cryptoWord) {
  // Integer from 0 to n - 1. Words past the last full multiple of n are
  // thrown away, so no value comes up more often than another.
  const int = (n) => {
    const limit = UINT32_RANGE - (UINT32_RANGE % n);
    let word;
    do word = nextWord();
    while (word >= limit);
    return word % n;
  };

  return { int, pick: (list) => list[int(list.length)] };
}
