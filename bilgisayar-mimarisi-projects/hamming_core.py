"""
Hamming single-error-correcting code for arbitrary data length m.
Parity bits sit at positions that are powers of two (1, 2, 4, 8, ...).
Total codeword length n = m + r where 2^r >= m + r + 1.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


def _num_parity_bits(data_len: int) -> int:
    r = 0
    while (1 << r) < data_len + r + 1:
        r += 1
    return r


def _codeword_len(data_len: int) -> int:
    return data_len + _num_parity_bits(data_len)


def _is_parity_position(pos: int) -> bool:
    return pos > 0 and (pos & (pos - 1)) == 0


@dataclass(frozen=True)
class HammingParams:
    data_bits: int
    parity_bits: int
    total_bits: int


def params_for_data_len(data_len: int) -> HammingParams:
    if data_len not in (8, 16, 32):
        raise ValueError("Supported data lengths: 8, 16, 32")
    r = _num_parity_bits(data_len)
    n = data_len + r
    return HammingParams(data_bits=data_len, parity_bits=r, total_bits=n)


def _data_positions(n: int) -> List[int]:
    """1-based positions that carry data (non power-of-two)."""
    return [p for p in range(1, n + 1) if not _is_parity_position(p)]


def encode_data_bits(data: List[int], data_len: int) -> List[int]:
    """
    Build codeword c[1..n] as list index 0 unused, c[i] is bit at position i.
    data: left-to-right MSB..LSB of the user word (length data_len).
    """
    if len(data) != data_len:
        raise ValueError(f"Expected {data_len} data bits, got {len(data)}")
    for b in data:
        if b not in (0, 1):
            raise ValueError("Bits must be 0 or 1")

    p = params_for_data_len(data_len)
    n = p.total_bits
    c = [0] * (n + 1)
    dpos = _data_positions(n)
    # Map MSB..LSB data to ascending data positions (textbook order).
    for i, pos in enumerate(dpos):
        c[pos] = data[i]

    for pos in range(1, n + 1):
        if not _is_parity_position(pos):
            continue
        xor = 0
        for j in range(1, n + 1):
            if j == pos:
                continue
            if j & pos:
                xor ^= c[j]
        c[pos] = xor
    return c


def codeword_to_lists(c: List[int]) -> Tuple[List[int], List[int]]:
    """Split codeword into (parity_only_at_power_positions ordered 1,2,4,...), data_in_msb_order)."""
    n = len(c) - 1
    parity_positions = [pos for pos in range(1, n + 1) if _is_parity_position(pos)]
    data_positions = _data_positions(n)
    parity_vals = [c[pos] for pos in parity_positions]
    data_vals = [c[pos] for pos in data_positions]
    return parity_vals, data_vals


def syndrome(c: List[int]) -> int:
    """
    Recompute parity from full received word and XOR with received parity bits.
    Returns syndrome value in 1..n if single-bit error in those positions, 0 if no error detected.
    """
    n = len(c) - 1
    s = 0
    for pos in range(1, n + 1):
        if not _is_parity_position(pos):
            continue
        xor = 0
        for j in range(1, n + 1):
            if j & pos:
                xor ^= c[j]
        if xor != 0:
            s |= pos
    return s


def correct_single_error(c: List[int]) -> Tuple[List[int], int]:
    """
    If syndrome != 0, flip that bit. Returns (corrected_codeword, syndrome).
    """
    n = len(c) - 1
    out = c[:]
    s = syndrome(out)
    if s != 0 and s <= n:
        out[s] ^= 1
    return out, s


def extract_data_bits(c: List[int], data_len: int) -> List[int]:
    n = params_for_data_len(data_len).total_bits
    dpos = _data_positions(n)
    return [c[pos] for pos in dpos]
