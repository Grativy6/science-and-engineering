// Derived from the frozen, checked Still Cinder? enrollment.
function automatic [3:0] slot(input [255:0] handle);
    case(handle)
        256'h787d1e5c47800f3ef9ad84efec4373d3c664c04061b4f0b3d43170a66e66051a: slot = 4'd0; // root
        256'h33990fcbe7507199a9d27617d6a45abbb25503b8ae69cbb0a8c2d72cd4887cb8: slot = 4'd1; // A
        256'h1f35187ae30066c859663901ad34c0e50b3f8ee5b38a5dd922ad273e12c2d66b: slot = 4'd2; // B
        256'hd7d9b4c7bc645a8720155bd1db2972175ed31aa930303995767ba242d7d1c413: slot = 4'd3; // AA
        256'hc0bf768f3eecb102d5478b33a68c58cdb3860754a4edef01d70687fcdacdc32a: slot = 4'd4; // AB
        256'h92fdfa3624cb6c3ca16eee5c989fdc14642da24f65d5e38b1df41482943869e5: slot = 4'd5; // BA
        256'hc916c27c6c7a300cab90bf9bcbb46dedadda797fa819727b0da2462d3af41f8d: slot = 4'd6; // AAA
        256'hff18321fcd58ad1fc340fd71efca49dd8d2da423b7455e69b0ade81c140059e8: slot = 4'd7; // ABA
        256'h92f8045a4426bf6f648cd25396e901c9ceb83da7df8d44f705981b7cb92fcaa5: slot = 4'd8; // BAA
        default: slot = 4'd15;
    endcase
endfunction
function automatic [3:0] parent(input [3:0] child);
    case(child)
        4'd1: parent = 4'd0;
        4'd2: parent = 4'd0;
        4'd3: parent = 4'd1;
        4'd4: parent = 4'd1;
        4'd5: parent = 4'd2;
        4'd6: parent = 4'd3;
        4'd7: parent = 4'd4;
        4'd8: parent = 4'd5;
        default: parent = 4'd15;
    endcase
endfunction
