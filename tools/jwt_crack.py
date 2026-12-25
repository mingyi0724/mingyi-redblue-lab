#!/usr/bin/env python3
"""Crack a weak HS256 JWT secret with a wordlist. For own/range tokens only.

Usage: jwt_crack.py TOKEN WORDLIST
Ubuntu's john (core) has no HMAC/JWT format, hence this small tool.
"""
import base64, hashlib, hmac, sys


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    token, wordlist = sys.argv[1], sys.argv[2]
    head, body, sig = token.split(".")
    for line in open(wordlist, encoding="utf-8", errors="ignore"):
        word = line.strip()
        if not word:
            continue
        calc = b64u(hmac.new(word.encode(), f"{head}.{body}".encode(), hashlib.sha256).digest())
        if hmac.compare_digest(calc, sig):
            print(f"secret found: {word}")
            return 0
    print("secret not in wordlist")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
