"""Five columns, seven rows, a one-pixel gutter. Each hex byte is a row."""
from pathlib import Path
L=Path(__file__).resolve().parent
# Deliberately diagonal zero and a foot on one.
rows={
" ":"00000000000000","/":"01010204081010","-":"0000001f000000",
".":"00000000000c0c",":":"000c0c000c0c00",
"0":"0e11131519110e","1":"040c040404040e","2":"0e11010204081f",
"3":"1e01010e01011e","4":"02060a121f0202","5":"1f10101e01011e",
"6":"0e10101e11110e","7":"1f010204080808","8":"0e11110e11110e","9":"0e11110f01010e",
"A":"0e11111f111111","B":"1e11111e11111e","C":"0f10101010100f",
"D":"1e11111111111e","E":"1f10101e10101f","F":"1f10101e101010",
"G":"0f10101711110f","H":"1111111f111111","I":"0e04040404040e",
"J":"0702020202120c","K":"11121418141211","L":"1010101010101f",
"M":"111b1515111111","N":"11191515131111","O":"0e11111111110e",
"P":"1e11111e101010","Q":"0e11111115120d","R":"1e11111e141211",
"S":"0f10100e01011e","T":"1f040404040404","U":"1111111111110e",
"V":"11111111110a04","W":"1111111515150a","X":"11110a040a1111",
"Y":"11110a04040404","Z":"1f01020408101f"}
def glyphs():
    fonts={k:bytes.fromhex(v+'00') for k,v in rows.items()}
    assert len(set(fonts.values()))==len(rows) and all(len(v)==8 and max(v)<32 for v in fonts.values())
    return fonts
def write(d):
    f=glyphs()
    image=b''.join(f.get(chr(x),b'\0'*8) for x in range(128))
    (d/'font.hex').write_text(''.join(f'{b:02x}\n' for b in image))
if __name__=='__main__':write(Path.cwd())

def unpack_display(bits):
    assert len(bits)==192*128
    scan=[bits[y*192:y*192+192] for y in range(128)]
    for i in range(39,48):scan[i]=''.join('0' if c=='1' else '1' for c in scan[i])
    top=[]
    for i in range(16,32,2):
        assert scan[i]==scan[i+1] and scan[i][::2]==scan[i][1::2]
        top.append(scan[i][::2]+'0'*96)
    scan[16:32]=top+['0'*192]*8
    return ''.join(scan)
