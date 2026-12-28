"""Generate two opposite-edge storage banks for a single next-state network."""
import re

BANK="""
// At either edge exactly one bank changes. Its input uses the other
// bank's held value. The XOR of the two banks is the logical register.
// Reset can be released in either half. No falling work before launch.
module edge_bank #(parameter integer N=1)(
    input wire clk,reset_n,primed,
    input wire [N-1:0] next_value,output wire [N-1:0] value
);
    reg [N-1:0] rising,falling;
    always @(posedge clk or negedge reset_n)
        if(!reset_n)rising<='0;else rising<=next_value ^ falling;
    always @(negedge clk or negedge reset_n)
        if(!reset_n)falling<='0;else if(primed)falling<=next_value ^ rising;
    assign value=rising ^ falling;
endmodule
"""
PRIME="""
    reg primed;
    always @(posedge clk or negedge reset_n)
        if(!reset_n)primed<=0;else primed<=1;
"""


def machine(text, names, arrays=()):
    """Convert one synchronous transition, preserving old-state RHS semantics."""
    start=text.index('    always @(posedge clk)begin')
    finish=start
    for m in re.finditer(r'//[^\n]*|\bbegin\b|\bend\b',text[start:]):
        if m[0].startswith('//'):continue
        if finish==start:level=0
        level+=1 if m[0]=='begin' else -1
        finish=start+m.end()
        if level==0:break
    if level:raise ValueError('unclosed sequence')
    code=text[start:finish].split('begin',1)[1].rsplit('end',1)[0]
    dec=[]; init=[]; inst=[]
    for name in names.split():
        kind={'winner':'wake_block_t','cert':'wake_fields_t'}.get(name,'reg [$bits('+name+')-1:0]')
        dec.append('    '+kind+' nx_'+name+';')
        ids=range(1,8) if name in arrays else [None]
        if name in arrays:
            dec[-1]='    integer nx_'+name+'[1:7];'
        for ix in ids:
            suffix='' if ix is None else '['+str(ix)+']'
            target=name+suffix
            init.append('        nx_'+target+'='+target+';')
            inst.append('    edge_bank #(.N($bits('+target+'))) cell_'+name+(str(ix) if ix else '')+
                        '(clk,reset_n,primed,nx_'+target+','+target+');')
        # All state assignments in the selected blocks have an unspaced
        # nonblocking operator. Comparisons use other operands or are
        # rewritten to explicit less-than tests by the caller.
        code,n=re.subn(r'(?<!\.)\b'+name+r'((?:\.\w+)?(?:\[[^\]\n]+\])?)<=',r'nx_'+name+r'\1=',code)
        if not n:raise ValueError('unassigned '+name)
    return text[:start]+'\n'.join(dec+inst+['    always @* begin']+init)+code+'end'+text[finish:]


def translate(name,s,bits):
    # One priming flag per module, no combinational clock generation.
    if name=='prefix.sv':
        groups=['state cnt sum_f sum_c sum_fc subtotal simple_kind w mask t ph m period',
                'left active','phase chosen step low spent total goal poisoned seen']
    elif name=='windows.sv':
        groups=['state narrow p q r w a b '+('total_offsets total_loss ready_axis x y stored_t stored_end u v' if bits==32 else 'total second')]
    elif name=='skip.sv':
        groups=['state w mask f t digit'+(' witness base' if bits==32 else '')]
    elif name=='resolve.sv':
        groups=['first_w last_w g within_row',
                'stage phase_index original family_index cursor expected_end quot rem count found bad selected lane k rel winner cert']
    else:raise ValueError(name)
    for fields in groups:s=machine(s,fields,('u','v','digit'))
    # Put primed ahead of the first generated instance in each module.
    parts=s.split('endmodule')
    for ix,block in enumerate(parts):
        if '    edge_bank #' in block:
            parts[ix]=block.replace('    edge_bank #',PRIME+'    edge_bank #',1)
    return 'endmodule'.join(parts)+(BANK if name=='prefix.sv' else '')
