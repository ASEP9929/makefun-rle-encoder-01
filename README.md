# Fastest Run-Length Encoder

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/ASEP9929/makefun-rle-encoder-01/rank.svg)](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/ASEP9929/makefun-rle-encoder-01/reward.svg)](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Entry for the make.fun bounty [Fastest Run-Length Encoder](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58): a Python 3.13 program (`main.py`, standard library only) that reads the single input file in `/input` and writes its run-length encoding to `/output` — `aaabbc` becomes `a3b2c1`, with a count of 1 written for single letters.

The encoder is one tight pass over the input bytes using precomputed letter+count pieces for short runs, with verified shortcuts for a single long run, short-period inputs, two-letter inputs (memoised 8-byte chunks), and inputs containing very long runs (split out via a big-integer XOR of adjacent bytes). Every shortcut is confirmed against the full input before use, and the plain encoder handles everything else.
