`default_nettype none
module array_controller #(parameter integer COUNT=16, IW=4)(
    input wire clk,reset,clear,start,in_valid,out_ready,
    input wire [7:0] blocks_minus_one,
    output wire idle,in_ready,out_valid,last,first,scale,initial_block,
    output reg [IW-1:0] index
);
    localparam [1:0] IDLE=0, LOAD=1, SCALE=2, DRAIN=3;
    localparam [IW-1:0] FINAL=IW'(COUNT-1);
    reg [1:0] state;
    reg [3:0] beat;
    reg [7:0] remaining;
    reg fresh;
    wire active = !(reset || clear);
    assign idle = active && state==IDLE;
    assign in_ready = active && state==LOAD;
    assign scale = state==SCALE;
    assign out_valid = active && state==DRAIN;
    assign first = beat==0;
    assign last = out_valid && index==FINAL;
    assign initial_block = fresh;
    always @(posedge clk) begin
        if (!active) begin
            state<=IDLE;
            beat<=0;
            index<=0;
            remaining<=0;
            fresh<=0;
        end else case(state)
            IDLE: if(start) begin
                remaining<=blocks_minus_one;
                fresh<=1;
                state<=LOAD;
            end
            LOAD: if(in_valid) begin
                beat<=beat+1'b1;
                if(beat==15) state<=SCALE;
            end
            SCALE: if(index==FINAL) begin
                index<=0;
                fresh<=0;
                if(remaining==0) state<=DRAIN;
                else begin
                    remaining<=remaining-1'b1;
                    state<=LOAD;
                end
            end else index<=index+1'b1;
            DRAIN: if(out_ready) begin
                if(index==FINAL) begin
                    state<=IDLE;
                    index<=0;
                end else index<=index+1'b1;
            end
        endcase
    end
endmodule
