`default_nettype none
module fp4_mac_baseline #(parameter integer W=13)(
    input wire clk, reset, clear, valid,
    input wire [3:0] a,b,
    output wire signed [W-1:0] sum,
    output wire out_valid, overflow,
    output wire signed [8:0] p
);
    fp4_multiplier_baseline mult(a,b,p);
    mac_accumulator #(W) acc(clk,reset,clear,valid,p,sum,out_valid,overflow);
endmodule
