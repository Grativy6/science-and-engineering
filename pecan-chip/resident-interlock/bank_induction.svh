// The complete production control program is retained. Data values cannot
// change this schedule except by trap, external prompt length and sampler
// completion. Abstract the latter two and consider the non-trapping path.
// Rows admitted in order before and after the current CPU instruction.
    wire [11:0] before_count=r1>=2492 ? 12'd2492 : r1[11:0];
    wire [11:0] after_count=r1>=2492 ? 12'd2492 : r1[11:0]+1'b1;
    wire cmd_end=stage==IDLE && cpu_wr && io==3;
    wire active_h=stage==DOT && recurrent && h_enabled;
    wire active_n=stage==DOT && !recurrent && job>=1284;
    wire active_c=stage==FC && c_enabled;
    wire [11:0] filled;wire [1:0] position;wire bad_now,lost;
    bank_guard verify_order(.clk(clk),.reset_n(reset_n),.advance(cmd_end),
        .request(write_pair),.ack_h(actual_wh),.ack_c(actual_wc),.write_addr(actual_w),
        .use_prev(active_h),.use_new(active_n),.use_cell(active_c),.hbank(used_bank),
        .cbank(cell_bank),.hrow(used_row),.crow(job),.job(job),.col(col),
        .bad_now(bad_now),.lost(lost),.filled(filled),.position(position));
    reg was_write;
    reg [12:0] saved_addr;
    reg [31:0] saved_a,saved_b,saved_c;
    always @(posedge clk)begin
        was_write<=write_pair;
        if(write_pair)begin
            saved_addr<=actual_w;
            saved_a<=factor_x;saved_b<=factor_y;saved_c<=cell_v;
        end
    end
    // The CPU polls the row engine until IDLE. Then it advances the
    // program counter. The last 120 jobs do not write recurrent state.
    wire valid_row=(stage==IDLE) ||
        ((stage==DOT || stage==ACC) && (col<first_bias ||
            (!head && col>first_bias && col<final_bias))) ||
        (stage==BIAS && (col==first_bias || col==final_bias)) ||
        (!head && stage>=MERGE && stage<=HID && col==final_bias) ||
        (head && stage==PROJECT && col==first_bias);
    wire done_row=stage==IDLE;
    wire same_job=r1<2612 && job==r1[11:0] && r2==2612;
    wire idle_empty=stage==IDLE && filled==0;
    reg path_ok;
    always @* case(pc)
       0:path_ok=idle_empty;
       1:path_ok=idle_empty && r1==0;
       2:path_ok=stage==IDLE && r1<2612 && r2==2612 && filled==before_count;
       3,4:path_ok=same_job && valid_row && filled==(done_row?after_count:before_count) &&
                   (pc==3 || r3!=0 || done_row);
       5:path_ok=same_job && done_row && filled==after_count;
       6:path_ok=done_row && r1>0 && r1<=2612 && r2==2612 && filled==before_count;
       7:path_ok=done_row && filled==2492;
       8,9:path_ok=filled==0 && (done_row || stage==PICK || stage==WAIT_PICK) &&
                   (pc==8 || r3!=0 || done_row);
       10:path_ok=idle_empty;
       11:path_ok=idle_empty && (r3==0)==finished;
       12:path_ok=idle_empty && finished;
       default:path_ok=0;
    endcase
    wire waiting=stage==PICK || stage==WAIT_PICK;
    wire [1:0] expected_pos=(waiting || finished) ? (bank?2:1):
        (time_index==0?0:bank?1:2);
    wire cpu_ok=path_ok && r0==0 && !cpu_fault && (!halted || pc==12) &&
        (!finished || (pc>=8 && stage==IDLE));
    wire epoch_ok=bank==time_index[0] && position==expected_pos &&
        time_index<=16'd64999+{8'b0,generated} && generated<=100 &&
        (generated<100 || finished);
    // The readback witness is meaningful only on the following idle
    // clock. Compare addresses and held arithmetic inputs symbolically.
    wire service_ok=checking==was_write && (!checking ||
        (stage==IDLE && (pc==3 || pc==4) && job<2492 &&
         saved_addr==actual_h && saved_addr==actual_c &&
         saved_a==factor_x && saved_b==factor_y && factor_t==0 && saved_c==cell_v));
    wire read_ok=(!active_h || (actual_h==(bank?13'd2492:13'd0)+
         (job<1284?col-13'd137:col-13'd1))) &&
         (!active_n || actual_h==(bank?13'd0:13'd2492)+
         (job<2492?col:col+13'd1284)) &&
         (!active_c || actual_c==(bank?13'd2492:13'd0)+job);
    wire mask_ok=(stage!=DOT || !recurrent || time_index!=0 || vector==0) &&
                 (stage!=FC || time_index!=0 || previous==0);
    wire datapath_ok=(!(active_h||active_n) || vector==arbitrary_h) &&
        (!active_c || previous==arbitrary_c) &&
        (checking ? trip==((arbitrary_h!=arbitrary_data[31:0]) || (arbitrary_c!=cell_v)) : !trip);
    wire store_ok=!write_pair || (stage==HID && !checking && factor_t==0 && job<2492 &&
        actual_w==(bank?13'd0:13'd2492)+job);
    assign inv_bits={mask_ok && datapath_ok,read_ok,store_ok,service_ok,cpu_ok,epoch_ok,!lost,!bad_now};
    assign invariant=&inv_bits;
    assign admissible=prompt_length>=1 && prompt_length<=65000 &&
                      prompt_value<480 && choice<480;
