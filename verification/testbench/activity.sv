`timescale 1ns/1ps
module activity;
    reg clk=0,reset=1,start=0,in_valid=0;
    reg [15:0] a=0,b=0;
    reg [31:0] sa=0,sb=0;
    wire idle,in_ready,out_valid,last;
    wire [3:0] index;
    wire [55:0] result;
    reg [151:0] vectors [0:127];
    integer t,k;
    nexus_fp4_top dut(.clk(clk),.reset(reset),.clear(1'b0),.start(start),.in_valid(in_valid),
        .out_ready(1'b1),.blocks_minus_one(8'd0),.a(a),.b(b),.sa(sa),.sb(sb),
        .idle(idle),.in_ready(in_ready),.out_valid(out_valid),.last(last),.index(index),.result(result));
    always #20 clk=~clk;
    initial begin
        $readmemh("activity.hex",vectors);
        repeat(2) @(negedge clk);
        reset=0; #1;
        $dumpfile("activity.vcd");
        $dumpvars(2,dut);
        for(t=0;t<8;t=t+1) begin
            if(idle!==1'b1) $fatal;
            start=1;
            @(negedge clk);
            start=0;
            in_valid=1;
            for(k=0;k<16;k=k+1) begin
                if(in_ready!==1'b1) $fatal;
                {a,b,sa,sb}=vectors[16*t+k][151:56];
                @(negedge clk);
            end
            in_valid=0;
            repeat(16) @(negedge clk);
            for(k=0;k<16;k=k+1) begin
                if(out_valid!==1'b1 || index!==k[3:0] || last!==(k==15) ||
                   result!==vectors[16*t+k][55:0]) $fatal(1,"tile %d entry %d",t,k);
                @(negedge clk);
            end
        end
        $display("PASS 128 gate results in 392 cycles");
        $finish;
    end
endmodule
