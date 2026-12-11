// SPDX-License-Identifier: Apache-2.0
`default_nettype none
module snn_accelerator (
    input  wire              clk,
    input  wire              rst_n,
    input  wire              input_valid,
    input  wire        [2:0] pixel,
    input  wire signed [3:0] weight,
    output reg         [5:0] last_membrane,
    output reg               last_spike,
    output reg               neuron_done,
    output reg               pool_spike,
    output reg               pool_done
);
    // Use one signed multiplier for all nine taps of all four neurons.
    // Isolate both operands between accepted inputs to reduce switching.
    wire signed [3:0] mac_pixel = $signed({1'b0, pixel & {3{input_valid}}});
    wire signed [3:0] mac_weight = weight & {4{input_valid}};
    wire signed [6:0] product = mac_pixel * mac_weight;
    reg signed [6:0] product_q;
    reg              product_valid;
    reg        [3:0] tap_count;
    reg signed [15:0] accumulator;
    wire signed [15:0] extended_product = {{9{product_q[6]}}, product_q};
    wire signed [15:0] next_sum = accumulator + extended_product;
    wire window_ready = product_valid && (tap_count == 4'd8);
    reg signed [15:0] window_sum;
    reg               window_valid;

    // Each window addresses one of four spatial neurons in raster order.
    // Six bits suffice because state at or above the threshold resets to zero.
    localparam signed [15:0] SpikeThreshold = 16'sd64;
    reg [5:0] membrane [0:3];
    reg [1:0] neuron_index;
    wire signed [15:0] leaked = $signed({11'b0, membrane[neuron_index][5:1]});
    wire signed [15:0] integrated = window_sum + leaked;
    wire spike = integrated >= SpikeThreshold;
    wire [5:0] next_membrane = (spike || integrated[15]) ? 6'd0 : integrated[5:0];
    reg pool_any;
    reg pool_pending;
    reg pending_spike;

    // The valid bits guard these data registers after reset and between windows.
    always @(posedge clk) begin
        if (input_valid)
            product_q <= product;
        if (window_ready)
            window_sum <= next_sum;
    end

    always @(posedge clk) begin
        if (!rst_n) begin
            product_valid <= 1'b0;
            tap_count     <= 4'd0;
            accumulator   <= 16'sd0;
            window_valid  <= 1'b0;
            neuron_index  <= 2'd0;
            membrane[0]   <= 6'd0;
            membrane[1]   <= 6'd0;
            membrane[2]   <= 6'd0;
            membrane[3]   <= 6'd0;
            last_membrane <= 6'd0;
            last_spike    <= 1'b0;
            neuron_done   <= 1'b0;
            pool_any      <= 1'b0;
            pool_pending  <= 1'b0;
            pending_spike <= 1'b0;
            pool_spike    <= 1'b0;
            pool_done     <= 1'b0;
        end else begin
            product_valid <= input_valid;
            window_valid  <= window_ready;
            neuron_done   <= window_valid;
            pool_pending  <= window_valid && (neuron_index == 2'd3);
            pool_done     <= pool_pending;

            if (product_valid) begin
                if (window_ready) begin
                    accumulator <= 16'sd0;
                    tap_count   <= 4'd0;
                end else begin
                    accumulator <= next_sum;
                    tap_count   <= tap_count + 4'd1;
                end
            end

            if (window_valid) begin
                membrane[neuron_index] <= next_membrane;
                neuron_index           <= neuron_index + 2'd1;
                last_membrane          <= next_membrane;
                last_spike             <= spike;
                // The maximum of four binary spikes is their logical OR.
                if (neuron_index == 2'd3) begin
                    pending_spike <= pool_any | spike;
                    pool_any      <= 1'b0;
                end else begin
                    pool_any <= pool_any | spike;
                end
            end

            if (pool_pending)
                pool_spike <= pending_spike;
        end
    end
endmodule
`default_nettype wire
