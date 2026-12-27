`default_nettype none
module mac_accumulator #(parameter integer W=13)(
    input wire clk, reset, clear, valid,
    input wire signed [8:0] p,
    output reg signed [W-1:0] sum,
    output reg out_valid, overflow
);
    wire signed [W:0] next_sum = {sum[W-1],sum} + {{(W-8){p[8]}},p};
    always @(posedge clk) begin
        if (reset || clear) begin
            sum <= 0;
            out_valid <= 0;
            overflow <= 0;
        end else begin
            out_valid <= valid;
            overflow <= valid && (next_sum[W] ^ next_sum[W-1]);
            if (valid) sum <= next_sum[W-1:0];
        end
    end
endmodule
