`timescale 1ns/1ps

module transparent_latch(input gate,d,output reg q);
    // Deliberate level-sensitive storage.
    /* verilator lint_off LATCH */
    always @* if (gate) q = d;
    /* verilator lint_on LATCH */
endmodule

module storage(input clk,rst,en,up,load,serial,gate,input [7:0] data,
               output latched,output reg dff,tff,
               output reg [7:0] held,shift,output reg [3:0] count);
    transparent_latch u(gate,data[0],latched);
    always @(posedge clk) begin
        if (rst) begin
            dff <= 0;
            tff <= 0;
            held <= 0;
            count <= 0;
            shift <= 0;
        end else begin
            dff <= data[0];
            if (en) begin
                tff <= ~tff;
                held <= data;
                count <= up ? count + 4'd1 : count - 4'd1;
            end
            if (load) shift <= data;
            else if (en)
                shift <= up ? {shift[6:0],serial} : {serial,shift[7:1]};
        end
    end
endmodule
