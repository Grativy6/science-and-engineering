# One full recurrent layer

[Ember Core](../README.md) · [Layer RTL](first_layer.sv) · [Arithmetic](row_math.sv) · [Two-layer circuit](../whole-model/README.md)

One step consumes 136 inputs, 1,284 previous hidden values and 1,284 previous cell values. The CPU runs an eight-instruction loop that launches one cell at a time. Each gate row holds the input coefficients, input bias, recurrent coefficients and recurrent bias. The two dot products are accumulated separately. Each gets its own bias before the two sums are combined.

For each unit, sigmoid produces the input, forget and output gates. The candidate uses tanh. The cell update adds the products of the forget gate with the old cell and the input gate with the candidate. The new hidden value is the output gate times tanh of the new cell. Every gate reads the previous hidden vector throughout this step.

## How to check it

From the parent folder, run `python3 -B verify.py --clock`. The [probe](probe.cpp) fills every coefficient and input array deterministically. The [adapter](native.cpp) checks addressing, row order, halt and all 7,293,120 product positions. A C++ reference sums the source operands in the selected order, with compiler contraction disabled except for explicit fused operations. It shares the activation table with the simulation.

| Mode | Active clock count | Values checked bit for bit |
| --- | ---: | ---: |
| Separate | 14,620,911 | 12,840 |
| Fused | 7,327,791 | 12,840 |

The ten values per cell are four preactivations, four gate values, the cell and the hidden state. These two probes use a dense synthetic input. The integrated example uses a different weight pattern, with four gates in parallel. Clock counts are specific to the simulated controllers.

[Diagnostics](diagnose.py) and the [arithmetic bench](bench.sv) exercise 4,927 multiply-add vectors and 16,500 activation vectors. The activation unit interpolates adjacent 49-bit logistic table entries. The wide arithmetic path supports finite normal binary32 operands and zero. Unsupported values raise faults. The cases cover a finite set of inputs.
