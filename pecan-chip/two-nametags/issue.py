"""Materialize one assigned mask constant from a public serial number in an offline test.
This has no global registry and confers no authority. Use an independent allocator.
"""
from pathlib import Path
import argparse,re
def checked(value):
    if not re.fullmatch('[0-9A-Fa-f]{32}',value):raise ValueError('supply exactly 32 hex digits')
    uid=bytes.fromhex(value)
    if uid in (bytes(16),b'\xff'*16):raise ValueError('two reserved labels')
    return uid
def stamp(uid):
    serial=checked(uid)
    body=(Path(__file__).resolve().parent/'amber/project.sv').read_text(encoding='utf8')
    key="128'hc45a97d0d3a6b17f83cf009ce4b92776"
    if body.count(key)!=1:raise ValueError('template drift')
    return body.replace(key,"128'h"+serial.hex())
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('serial');ap.add_argument('new_output',type=Path)
    args=ap.parse_args()
    text=stamp(args.serial)
    with args.new_output.open('x',encoding='utf8',newline='\n') as f:f.write(text)
