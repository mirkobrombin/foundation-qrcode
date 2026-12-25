"""Makes codes with the qrcode package of Python into testdata/codes.bin.

Each code is a line with the version, the level, the pattern or `-` when it is
the one with the fewest faults, the pattern taken and the content in hexadecimal. The fields
follow, row by row, eight in a byte. Every content has one kind of characters.
"""

import itertools
import os
import random

import qrcode
from qrcode import constants, exceptions, util

random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = {
    util.MODE_NUMBER: b"0123456789",
    util.MODE_ALPHA_NUM: b"ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:",
    util.MODE_8BIT_BYTE: b"abcxyz\x00\xff{}",
}
LEVELS = {name: getattr(constants, "ERROR_CORRECT_" + name) for name in "LMQH"}


def make(version, level, mask, mode):
    size = version * 17 + 20
    while True:
        content = bytes(random.choice(KINDS[mode]) for _ in range(size))
        code = qrcode.QRCode(version, LEVELS[level], border=0, mask_pattern=mask)
        code.add_data(util.QRData(content, mode=mode))
        try:
            code.make(fit=False)
            return content, code
        except exceptions.DataOverflowError:
            size = size * 9 // 10 if random.random() < 0.5 else size - 1


def faults(rows):
    """Counts the faults of a finished code by the four rules of the standard."""
    size = len(rows)
    lines = ["".join(str(int(field)) for field in row) for row in rows]
    lines += ["".join(column) for column in zip(*lines)]
    total = 0
    for line in lines:
        runs = [len(list(run)) for _, run in itertools.groupby(line)]
        total += sum(run - 2 for run in runs if run >= 5)
        total += 40 * sum(line.startswith(("10111010000", "00001011101"), at) for at in range(size))
    for y in range(size - 1):
        for x in range(size - 1):
            total += 3 * (len({lines[y][x], lines[y][x + 1], lines[y + 1][x], lines[y + 1][x + 1]}) == 1)
    percent = 100 * sum(line.count("1") for line in lines[:size]) / size ** 2
    return total + 10 * int(abs(percent - 50) / 5)


def best(code):
    found = []
    for mask in range(8):
        code.makeImpl(False, mask)
        found.append((faults(code.get_matrix()), mask))
    return min(found)[1]


with open(os.path.join(HERE, "..", "testdata", "codes.bin"), "wb") as out:
    cases = [(v, l, random.randrange(8)) for v in range(1, 41) for l in "LMQH"]
    cases += [(random.randint(1, 12), random.choice("LMQH"), None) for _ in range(120)]
    for version, level, mask in cases:
        content, code = make(version, level, mask, random.choice(list(KINDS)))
        taken = mask if mask is not None else best(code)
        code.makeImpl(False, taken)
        rows = code.get_matrix()
        fields = "".join(str(int(field)) for row in rows for field in row)
        fields += "0" * (-len(fields) % 8)
        wanted = "-" if mask is None else mask
        out.write(f"{version} {level} {wanted} {taken} {content.hex()}\n".encode())
        out.write(int(fields, 2).to_bytes(len(fields) // 8, "big"))
