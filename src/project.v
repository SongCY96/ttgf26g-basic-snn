// SPDX-License-Identifier: Apache-2.0
`default_nettype none
module tt_um_songcy96_basic_snn (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);
    wire [5:0] last_membrane;
    wire last_spike, neuron_done, pool_spike, pool_done;
    wire [8:0] neuron_result = {last_spike, 2'b00, last_membrane};
    wire [8:0] pool_result = {8'b0, pool_spike};
    wire [8:0] selected_result = uio_in[3] ? pool_result : neuron_result;

    snn_accelerator snn (
        .clk(clk),
        .rst_n(rst_n),
        .input_valid(ena & ui_in[7]),
        .pixel(ui_in[2:0]),
        .weight(ui_in[6:3]),
        .last_membrane(last_membrane),
        .last_spike(last_spike),
        .neuron_done(neuron_done),
        .pool_spike(pool_spike),
        .pool_done(pool_done)
    );

    assign uo_out = selected_result[7:0];
    assign uio_out = {5'b0, pool_done, neuron_done, selected_result[8]};
    assign uio_oe = 8'b0000_0111;

    wire _unused = &{uio_in[7:4], uio_in[2:0], 1'b0};
endmodule
`default_nettype wire
