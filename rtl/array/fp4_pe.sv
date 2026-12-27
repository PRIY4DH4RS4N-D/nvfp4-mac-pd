`default_nettype none
module fp4_pe(
    input wire clk, reset, clear, take, first,
    input wire [3:0] a,b,
    output reg signed [12:0] partial
);
    wire signed [8:0] p;
    fp4_multiplier_baseline multiply(a,b,p);
    always @(posedge clk)
        if (reset || clear) partial <= 0;
        else if (take) partial <= (first ? 13'sd0 : partial) + {{4{p[8]}},p};
endmodule
