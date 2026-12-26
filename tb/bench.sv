`timescale 1ns/1ps
module bench;

    reg clk=0,rst,en,up,load,serial,gate;
    reg [7:0] data;
    wire latched,dff,tff;
    wire [7:0] held,shift;
    wire [3:0] count;
    storage dut(.*);
    reg d,t,l;
    reg [7:0] h,s;
    reg [3:0] c;
    integer i,cycles=0,wrap_up=0,wrap_down=0;
    task automatic cycle(input [5:0] controls,input [7:0] word_in);
        begin
            {rst,en,up,load,serial,gate}=controls;
            data=word_in;
            if (gate) l=data[0];
            #2;
            assert(latched===l) else $fatal(1,"latch before edge %d",cycles);
            if (cycles>0)
                assert({dff,tff,held,count,shift}==={d,t,h,c,s})
                    else $fatal(1,"state changed early %d",cycles);
            #3 clk=1;
            if (rst) begin
                d=0; t=0; h=0; c=0; s=0;
            end else begin
                d=data[0];
                if (en) begin
                    t=t^1'b1; h=data;
                    if(up && c==15) wrap_up=wrap_up+1;
                    if(!up && c==0) wrap_down=wrap_down+1;
                    c=up ? c+4'd1 : c+4'd15;
                    if(up) s=(s<<1) | {7'b0,serial};
                    else s=(s>>1) | {serial,7'b0};
                end
                if (load) s=data;
            end
            #1;
            assert({dff,tff,held,count,shift}==={d,t,h,c,s})
                else $fatal(1,"state mismatch cycle=%d controls=%b",cycles,controls);
            #1 data=~data;
            if(gate) l=data[0];
            #1;
            assert(latched===l && {dff,tff,held,count,shift}==={d,t,h,c,s})
                else $fatal(1,"between edges %d",cycles);
            #2 clk=0;
            cycles=cycles+1;
        end
    endtask
    initial begin
        `ifndef VERILATOR
        $dumpfile("build/trace.vcd");
        $dumpvars(0,bench);
`endif
        cycle(6'b111111,8'hff);
        for(i=0;i<16;i=i+1) cycle(6'b011010 | (i[5:0]&1),i[7:0]);
        cycle(6'b010100,8'h81);
        for(i=0;i<256;i=i+1) cycle(i[5:0],i[7:0]*8'd73);
        assert(wrap_up>0 && wrap_down>0) else $fatal(1,"missing rollover");
        $display("PASS %0d cycles | 64 controls | up wraps %0d | down wraps %0d",cycles,wrap_up,wrap_down);
        $finish;
    end

endmodule
