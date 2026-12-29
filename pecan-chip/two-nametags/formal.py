"""Turn the readout parameter into a universally quantified input, and exercise a broken control."""
import shutil
from pathlib import Path
from view import L
from live import execute
import tempfile
def prove():
    for label in ['any','fault']:
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            b=(L/'badge.sv').read_text()
            m='module mask_badge #(parameter [127:0] SERIAL=0) ('
            assert b.count(m)==1
            b=b.replace(m,'module any_mask (input wire [127:0] SERIAL,')
            if label=='fault':
                assert b.count('~uio_in[4:0]')==1
                b=b.replace('~uio_in[4:0]',"1'b0,~uio_in[3:0]")
            (d/'mask.sv').write_text(b)
            shutil.copy(L/'digits.sv',d/'digits.sv')
            (d/'proof.ys').write_text('read_verilog -sv mask.sv digits.sv\nprep -flatten -top digits\nsat -prove bad 0 -show-ports -timeout 35\n')
            s=execute(['yosys','-T','-Q','-s','proof.ys'],d,'proof.log')
            assert ('no model found: SUCCESS!' if label=='any' else 'model found: FAIL!') in s
            print('PASS',label,'all labels and inputs' if label=='any' else 'high half omitted, error detected')
if __name__=="__main__":prove()
