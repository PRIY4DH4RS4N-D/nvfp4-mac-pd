`default_nettype none
module nexus_fp4_top #(parameter integer M=4,N=4,
    parameter integer IW=(M*N>1)?$clog2(M*N):1)(
    input wire clk,reset,clear,start,in_valid,out_ready,
    input wire [7:0] blocks_minus_one,
    input wire [M*4-1:0] a,
    input wire [N*4-1:0] b,
    input wire [M*8-1:0] sa,
    input wire [N*8-1:0] sb,
    output wire idle,in_ready,out_valid,last,
    output wire [IW-1:0] index,
    output wire signed [55:0] result
);
    wire first,scale,fresh;
    wire take = in_ready && in_valid;
    array_controller #(M*N,IW) control(clk,reset,clear,start,in_valid,out_ready,
        blocks_minus_one,idle,in_ready,out_valid,last,first,scale,fresh,index);
    wire [13*M*N-1:0] partial;
    fp4_mac_array #(M,N) array_core(clk,reset,clear,take,first,a,b,partial);
    reg [8*M-1:0] row_scale;
    reg [8*N-1:0] col_scale;
    reg signed [55:0] sums [0:M*N-1];
    // E4M3FN sign must be zero. Host validates the scale bytes.
    wire [6:0] x = row_scale[8*(32'(index)/N)+:7];
    wire [6:0] y = col_scale[8*(32'(index)%N)+:7];
    wire [3:0] ex=x[6:3], ey=y[6:3];
    wire [3:0] mx={|ex,x[2:0]}, my={|ey,y[2:0]};
    wire [4:0] shift=(ex==0 ? 5'd0 : {1'b0,ex}-5'd1)
                     +(ey==0 ? 5'd0 : {1'b0,ey}-5'd1);
    wire signed [12:0] dot=partial[13*index+:13];
    wire signed [20:0] mant=dot*$signed({1'b0,mx})*$signed({1'b0,my});
    wire signed [55:0] contribution=$signed({{35{mant[20]}},mant}) <<< shift;
    assign result=sums[index];
    integer i;
    always @(posedge clk) begin
        if(reset || clear) begin
            row_scale<=0;
            col_scale<=0;
            for(i=0;i<M*N;i=i+1) sums[i]<=0;
        end else begin
            if(take && first) begin
                row_scale<=sa;
                col_scale<=sb;
            end
            if(scale) sums[index]<=(fresh ? 56'sd0 : result)+contribution;
        end
    end
endmodule
