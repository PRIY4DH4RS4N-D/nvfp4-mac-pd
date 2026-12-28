`timescale 1ns/1ps
module scales;
    reg clk=0, reset=1, clear=0, start=0, in_valid=0, out_ready=1;
    reg [7:0] blocks_minus_one=0;
    reg [15:0] a=0, b=0;
    reg [31:0] sa=0,sb=0;
    wire idle,in_ready,out_valid,last;
    wire [3:0] index;
    wire signed [55:0] result;
    reg [959:0] vectors [0:1023];
    reg [895:0] expected;
    nexus_fp4_top dut(.*);
    always #20 clk=~clk;
    integer k,i;
    initial begin
        $readmemh("scales.hex",vectors);
        @(negedge clk);
        reset=0;
        a=16'hf7f7; b=16'h7777;
        for(k=0;k<1024;k=k+1) begin
            start=1;
            @(negedge clk);
            start=0;
            {sa,sb,expected}=vectors[k];
            in_valid=1;
            repeat(16) begin
                if(in_ready!==1) $fatal(1,"input stall");
                @(negedge clk);
            end
            in_valid=0;
            repeat(16) @(negedge clk);
            for(i=0;i<16;i=i+1) begin
                if(out_valid!==1 || index!==i[3:0] || last!==(i==15) ||
                   result!==expected[56*i+:56]) $fatal(1,"tile %0d entry %0d valid %b index %d last %b got %h want %h",k,i,out_valid,index,last,result,expected[56*i+:56]);
                @(negedge clk);
            end
        end
        $display("PASS 16129 distinct scale pairs, 16384 outputs");
        $finish;
    end
endmodule
