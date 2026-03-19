#!/usr/bin/env python
import re
import sys
from xml.etree.ElementTree import Element, SubElement, ElementTree

def parse_time(t):
    # [mm:ss:xx] → 秒
    m, s, cs = map(int, t.split(':'))
    return m * 60 + s + cs / 100

def format_time(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int((t - int(t)) * 1000)
    return f"{h:02}:{m:02}:{s:02}.{ms:03}"

def parse_line(line):
    pattern = re.findall(r'\[(\d+:\d+:\d+)\]([^\[]*)', line)
    result = []

    for i, (time, text) in enumerate(pattern):
        start = parse_time(time)

        if i + 1 < len(pattern):
            end = parse_time(pattern[i + 1][0])
        else:
            end = start + 0.5

        result.append((start, end, text))

    return result

def main():
    if len(sys.argv) != 3:
        print("Usage: python3 lrctottml.py <source.lrc> <target.ttml>")
        return

    src = sys.argv[1]
    dst = sys.argv[2]

    tt = Element("tt", xmlns="http://www.w3.org/ns/ttml")
    body = SubElement(tt, "body")
    div = SubElement(body, "div")

    with open(src, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            chars = parse_line(line)
            if not chars:
                continue

            p = SubElement(div, "p")
            p.set("begin", format_time(chars[0][0]))
            p.set("end", format_time(chars[-1][1]))

            for start, end, char in chars:
                span = SubElement(p, "span")
                span.set("begin", format_time(start))
                span.set("end", format_time(end))
                span.text = char

    tree = ElementTree(tt)
    tree.write(dst, encoding="utf-8", xml_declaration=True, short_empty_elements=False)

if __name__ == "__main__":
    main()
