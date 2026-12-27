`default_nettype none
module fp4_multiplier_baseline(input wire [3:0] a,b, output wire signed [8:0] p);
    wire signed [4:0] x,y;
    fp4_decoder da(a,x), db(b,y);
    assign p = x*y;
endmodule
