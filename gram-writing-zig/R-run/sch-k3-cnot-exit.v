`timescale 1ns/1ps
// SCH-K3 / CNOT + plugin-idle + exit status
// proof[0..5]: BASE64, DECODE, TIMESTAMP, UUID, SHA256, HANDSHAKE.
// Default 6'b001111 represents 111100 in input index order.
// x represents K3 U. Only known true can enable activation.
// This is a local simulation, not a plugin, process, or Git operation.
module sch_k3_cnot_exit(
 input [5:0] proof,
 input plugin, skills, registered, mcp, hooks, auth, wake,
 input exit_override, input [7:0] exit_in,
 output [23:0] gate_bits,
 output plugin_delta, plugin_valid, plugin_root, plugin_nand_root,
 output plugin_idle, plugin_active,
 output n6, n7, n8,
 output [7:0] exit_status,
 output e00, e01, e02, e7e, e7f, e80, e82, e89, e8f, efe, eff, e03_7d
);
 nand g0(gate_bits[0], proof[0], proof[1]);
 nand g1(gate_bits[1], gate_bits[0], gate_bits[0]);
 nand g2(gate_bits[2], gate_bits[1], proof[2]);
 nand g3(gate_bits[3], gate_bits[2], gate_bits[2]);
 nand g4(gate_bits[4], gate_bits[3], proof[3]);
 nand g5(gate_bits[5], gate_bits[4], gate_bits[4]);
 nand g6(gate_bits[6], gate_bits[5], proof[4]);
 nand g7(gate_bits[7], gate_bits[6], gate_bits[6]);
 nand g8(gate_bits[8], gate_bits[7], proof[5]);
 nand g9(gate_bits[9], gate_bits[8], gate_bits[8]);
 nand g10(gate_bits[10], gate_bits[9], gate_bits[9]);
 nand g11(gate_bits[11], gate_bits[10], gate_bits[10]);
 nand g12(gate_bits[12], gate_bits[11], gate_bits[11]);
 nand g13(gate_bits[13], gate_bits[12], gate_bits[12]);
 nand g14(gate_bits[14], gate_bits[13], gate_bits[13]);
 nand g15(gate_bits[15], gate_bits[14], gate_bits[14]);
 nand g16(gate_bits[16], gate_bits[15], gate_bits[15]);
 nand g17(gate_bits[17], gate_bits[16], gate_bits[16]);
 nand g18(gate_bits[18], gate_bits[17], gate_bits[17]);
 nand g19(gate_bits[19], gate_bits[18], gate_bits[18]);
 nand g20(gate_bits[20], gate_bits[19], gate_bits[19]);
 nand g21(gate_bits[21], gate_bits[20], gate_bits[20]);
 nand g22(gate_bits[22], gate_bits[21], gate_bits[21]);
 nand g23(gate_bits[23], gate_bits[22], gate_bits[22]);
 // The original plugin-idle data path; skills/registered/hooks remain observational.
 assign plugin_delta = (plugin !== 1'b0);
 assign plugin_valid = plugin & mcp & auth;
 assign plugin_root = plugin_valid & wake;
 assign plugin_nand_root = ~plugin_root;
 assign plugin_idle = plugin_valid & ~wake;
 assign plugin_active = (plugin_root === 1'b1);
 // Integration decision: require BOTH CNOT activation (gate 11) and plugin readiness.
 assign n6 = (gate_bits[11] === 1'b1) && plugin_active;
 not inv_result(n7,n6);
 not inv_activation(n8,n7);
 // Original extension: normal exit 00 on activation, 01 otherwise.
 // Override is diagnostic only and cannot activate the model.
 assign exit_status = (exit_override === 1'b1) ? exit_in : {7'b0,n7};
 assign e00 = (exit_status === 8'h00);
 assign e01 = (exit_status === 8'h01);
 assign e02 = (exit_status === 8'h02);
 assign e7e = (exit_status === 8'h7E);
 assign e7f = (exit_status === 8'h7F);
 assign e80 = (exit_status === 8'h80);
 assign e82 = (exit_status === 8'h82);
 assign e89 = (exit_status === 8'h89);
 assign e8f = (exit_status === 8'h8F);
 assign efe = (exit_status === 8'hFE);
 assign eff = (exit_status === 8'hFF);
 assign e03_7d = ((^exit_status !== 1'bx) && exit_status >= 8'd3 && exit_status <= 8'd125);
endmodule

`ifdef SCH_K3_TESTBENCH
module tb;
 reg [5:0] proof;
 reg plugin, skills, registered, mcp, hooks, auth, wake, exit_override;
 reg [7:0] exit_in;
 wire [23:0] gate_bits;
 wire plugin_delta,plugin_valid,plugin_root,plugin_nand_root,plugin_idle,plugin_active,n6,n7,n8;
 wire [7:0] exit_status;
 wire e00, e01, e02, e7e, e7f, e80, e82, e89, e8f, efe, eff, e03_7d;
 sch_k3_cnot_exit dut(.*);
 integer i,j;
 reg [11:0] expected, observed;
 initial begin
   proof=6'b001111; plugin=0; skills=0; registered=0; mcp=0; hooks=1'bx;
   auth=1'bx; wake=0; exit_override=0; exit_in=0; #1;
   if(n8!==0 || exit_status!==8'h01 || e01!==1) $fatal(1,"default");
   plugin=1; skills=1; registered=1; #1;
   mcp=1; #1;
   if(plugin_valid!==1'bx || n8!==0) $fatal(1,"unknown auth");
   auth=1; #1; if(plugin_idle!==1) $fatal(1,"ready idle");
   wake=1; #1; if(plugin_active!==1 || n8!==0) $fatal(1,"missing proof");
   for(i=0;i<64;i=i+1) begin
      proof=i; #1;
      for(j=9;j<24;j=j+1)
        if(gate_bits[j] !== ((i==63)^((j-9)%2==1))) $fatal(1,"gate %0d vector %0d",j,i);
      if(n8 !== (i==63)) $fatal(1,"integrated proof %0d",i);
   end
   if(exit_status!==0 || e00!==1) $fatal(1,"enabled example");
   auth=1'bx; #1; if(n8!==0) $fatal(1,"fail closed");
   auth=1; wake=0; #1; if(n8!==0 || plugin_idle!==1) $fatal(1,"idle");
   exit_override=1;
   for(i=0;i<256;i=i+1) begin
      exit_in=i; #1;
      expected={(i==0),(i==1),(i==2),(i==126),(i==127),(i==128),
                (i==130),(i==137),(i==143),(i==254),(i==255),(i>=3 && i<=125)};
      observed={e00,e01,e02,e7e,e7f,e80,e82,e89,e8f,efe,eff,e03_7d};
      if(expected!==observed || n8!==0) $fatal(1,"exit %0d",i);
   end
   $display("PASS: 64 CNOT vectors, 960 gate comparisons, 256 exit values, K3 recovery/fail-closed.");
   $finish;
 end
endmodule
`endif
