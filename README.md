# Mingyi Red/Blue Lab

Personal red/blue toolbox package: curated open-source tools, practice
targets, and field experience notes. For authorized testing of own
systems and lab ranges only.

## Install tools (Ubuntu)

```sh
sudo sh install-tools.sh
```

Installs from Ubuntu official repos: nmap, nikto, sqlmap, gobuster,
hydra, john, whatweb, netcat, dnsutils, whois, traceroute, tcpdump,
radare2, gdb, binutils, file, xxd, jq, tshark, mitmproxy, binwalk,
exiftool, strace, ltrace, checksec, yara, foremost, 7z, unzip, basez,
apktool.

Selection rule: well-known, actively maintained, battle-tested tools
first; prune by real use, keep the kit lean but complete.

## Targets

- `target-range/` — small localhost-only practice targets (fake data).
- Preferred range: OWASP Juice Shop (open source), run bound to
  127.0.0.1 only. Rotate ranges: clear one, summarize, move to next.
  Online labs (e.g. PortSwigger Web Security Academy) also in rotation.

## Experience

See `EXPERIENCE.md` for dated field notes: what worked, what was slow,
what each tool is actually good for.
