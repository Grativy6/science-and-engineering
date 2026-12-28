    // Physical model and injection points live only in this test fixture.
    // The controller has no port named face. Its six actual lamps may be
    // dark, stuck on or cross-wired despite the request on show.
    reg [5:0] extinguish,illuminate,bad_primary,bad_l,bad_r;
    reg [2:0] broken,invalid;
    reg [3:0] right_id;
    reg claim_split;
    wire [5:0] face=(show & ~extinguish) | illuminate;
    wire [5:0] seen=broken[0]?bad_primary:face;
    wire [5:0] optic_l=broken[1]?bad_l:face;
    wire [5:0] other_view=broken[2]?bad_r:face;
    // Fixture mapping only. The optical reader at ID 2 uses bank 0.
    // The C replacement at 14 shares bank 0. ID 5 uses bank 1.
    wire right_bank=(right_id/3)%2;
    wire [5:0] optic_r=right_bank?other_view:optic_l;
    wire [1:0] groups={claim_split || right_bank,1'b0};
    wire [1:0] optic_valid={!(right_bank?invalid[2]:invalid[1]),!invalid[1]};
    wire [17:0] reports;
    wire [2:0] quality;
    wire known,unanimous,separate;
    reg [5:0] lit_card,p,q,r;
    reg [2:0] health;
    reg [5:0] expected;
    reg independent;
    integer at;
