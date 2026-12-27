`timescale 1ns/1ps
`default_nettype none
module tb_counter;
    logic clk = 0;
    logic reset, enable;
    wire [7:0] count;
    integer checks = 0;
    counter dut (.clk(clk), .reset(reset), .enable(enable), .count(count));
    always #10 clk = ~clk;

    task automatic step(input logic rst, en, input logic [7:0] expected);
        @(negedge clk);
        reset = rst;
        enable = en;
        @(posedge clk);
        #1;
        if (count !== expected)
            $fatal(1, "check %0d got %h expected %h", checks, count, expected);
        checks++;
    endtask

    initial begin
        reset = 1;
        enable = 0;
        step(1, 1, 0);
        step(0, 0, 0);
        for (int i = 1; i <= 255; i++) step(0, 1, i[7:0]);
        step(0, 0, 255);
        step(0, 1, 0);
        step(0, 1, 1);
        step(1, 1, 0);
        step(0, 1, 1);
        $display("PASS %0d counter checks", checks);
        $finish;
    end
endmodule
`default_nettype wire
