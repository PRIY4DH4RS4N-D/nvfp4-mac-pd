`default_nettype none
module fp4_decoder(input wire [3:0] code, output wire signed [4:0] q);
    reg signed [4:0] magnitude;
    always @* begin
        case (code[2:0])
            0: magnitude = 0;
            1: magnitude = 1;
            2: magnitude = 2;
            3: magnitude = 3;
            4: magnitude = 4;
            5: magnitude = 6;
            6: magnitude = 8;
            default: magnitude = 12;
        endcase
    end
    assign q = code[3] ? -magnitude : magnitude;
endmodule
