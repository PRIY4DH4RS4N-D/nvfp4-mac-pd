`default_nettype none
module fp4_mac_array #(parameter integer M=4,N=4)(
    input wire clk,reset,clear,take,first,
    input wire [M*4-1:0] a,
    input wire [N*4-1:0] b,
    output wire [13*M*N-1:0] partial
);
    genvar i,j;
    generate
        for(i=0;i<M;i=i+1) begin: rows
            for(j=0;j<N;j=j+1) begin: cols
                fp4_pe pe(clk,reset,clear,take,first,a[i*4+:4],b[j*4+:4],
                          partial[13*(i*N+j)+:13]);
            end
        end
    endgenerate
endmodule
