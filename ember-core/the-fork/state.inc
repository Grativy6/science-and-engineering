// Verification only. Exercise each private branch with a separate reset.
// The reference generator continues across the splice_point in original order.
unsigned side=0;
U pad[2]{},scans[2]{},splice_point=0,last_low=0,first_valid_high=0,first_hole=0;
void launch();
