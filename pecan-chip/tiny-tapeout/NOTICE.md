# One Tile · source credits

PECAN is an independent design study. The Apache License 2.0 applies to this kit. The repository also carries the license at its root.

- The project configuration comes from [Tiny Tapeout’s SKY template](https://github.com/TinyTapeout/ttsky-verilog-template/tree/9b7c4c5441c83268b3e53596b471a4e92a3e2ab5), Apache-2.0. The project RTL, metadata and tests implement PECAN.
- The outlines, pin positions and dimensions use [Tiny Tapeout support tools](https://github.com/TinyTapeout/tt-support-tools/tree/c32fff6af67e5c959a4ffdd608e95bfa8bf3b199/tech/sky130A), Apache-2.0. The repository viewer and layouts use these measurements.
- Copyright 2020 The SkyWater PDK Authors. The [SKY130 HD digital cells](https://github.com/google/skywater-pdk-libs-sky130_fd_sc_hd) are distributed under Apache-2.0. The repository layouts incorporate cell geometries and the replay uses behavioral models generated from the cell descriptions. The [OpenROAD platform files](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/d423e8686248803f39528875fbe37526f4da0349/flow/platforms/sky130hd) provided the physical and timing inputs. The assembled project adds placement, wires, pin coverage and project labels.

The separate source ZIP omits the layouts, replay models and PDK.
