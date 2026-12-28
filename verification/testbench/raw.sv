`timescale 1ns/1ps
module raw;
    reg clk=0, reset=1, clear=0, take=0, first=0;
    reg [15:0] a=0,b=0;
    reg [239:0] vectors [0:255];
    reg [207:0] expected=0;
    wire [207:0] partial;
    fp4_mac_array dut(.*);
    always #20 clk=~clk;
    integer k;
    initial begin
        $readmemh("raw.hex",vectors);
        @(negedge clk);
        if(partial!==0) $fatal(1,"reset");
        reset=0;
        take=1;
        $dumpfile("raw.vcd");
        $dumpvars(2,dut);
        for(k=0;k<256;k=k+1) begin
            first=(k%16==0);
            {a,b,expected}=vectors[k];
            @(negedge clk);
            if(partial!==expected) $fatal(1,"beat %0d",k);
        end
        $dumpoff;
        take=0;
        @(negedge clk);
        if(partial!==expected) $fatal(1,"hold");
        clear=1;
        @(negedge clk);
        if(partial!==0) $fatal(1,"clear");
        $display("PASS 4096 raw partial sums");
        $finish;
    end
endmodule
