// Exhaustive Boolean comparison. One address may settle on either bit.
module proof(input wire [2:0] original,input wire [1:0] goal,output wire bad);
    wire [1:0] old,a,b,c;
    wire [2:0] m0,m1,m2,m3,t0,t1,t2,t3;
    wire [2:0] i1=original^m0;
    wire [2:0] i2=i1^m1;
    wire [2:0] i3=i2^m2;
    receipt_step u(original,goal,old,m0,t0);
    receipt_step v(i1,goal,a,m1,t1);
    receipt_step w(i2,goal,b,m2,t2);
    receipt_step x(i3,goal,c,m3,t3);
    wire prior_turn=original[2] && (original[1]^original[0]);
    wire legal=goal[1]!=prior_turn;
    function automatic one(input [2:0] m);
        one=(m==0||m==1||m==2||m==4);
    endfunction
    assign bad=legal && (
        !one(m0) || !one(m1) || !one(m2) ||
        (original[2] && (m0==0 || m0==4 || m1!=0 || a!=goal)) ||
        (i1[2] && (a!=goal || m1!=0)) ||
        (i2[2] && (b!=goal || m2!=0)) ||
        !i3[2] || c!=goal || m3!=0 ||
        ((original & ~m0)|(t0 & m0))!=i1 ||
        ((i1 & ~m1)|(t1 & m1))!=i2 ||
        ((i2 & ~m2)|(t2 & m2))!=i3);
endmodule
