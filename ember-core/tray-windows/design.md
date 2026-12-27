# When can a whole tray family disappear?

[Download the offline lab](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/ember-core/tray-windows/Tray-Windows.html) · [Circuit](windows.sv) · [Results](results.json) · [Original rule](../no-catalog/argument.md)

## Contract

Keep every number from [Skip Ahead](../skip-ahead/README.md) in its original position. The 32-bit rule counts a description only if the full [attainability check](../no-catalog/corpus.hpp) succeeds. The 33-bit rule counts all allocated descriptions, including holes. The two builds therefore need different optimizations. Neither scanner reads the saved word. The private selector alone chooses the matching member.

Write p and q for the lowest and highest capacities, with 1 ≤ p < q ≤ 7 and d = q − p. A and B are the earlier integer boundary sequences. Both are nondecreasing and concave. Their successive increments lie between zero and d and cannot increase. A starts at zero. B starts at zero for a narrow interval but may start higher for a wide interval. In the formulas below an absent first increment is zero.

## From many slope checks to one pair of limits

For each capacity k from p to q compute

    U(k) = max over j of [A(j) − (q−k)j]
    V(k) = max over j of [B(j) − (k−p)j].

These are the tightest lower and upper corrections from the two families of inequalities. They are independent of both endpoint offsets x,y and of the trial tray count t. Once an increment becomes zero all later increments are zero. Both sequences are bounded by six, so checking j = 0 through min(6, last) suffices. The circuit evaluates seven lanes and registers these corrections once per slope pair.

Every required boundary point is attained before any extra constraints are applied. For a concave sequence A at index j one can use its right increment as a supporting slope s, with zero at the last index. The line of slope s through A(j) lies above the entire sequence. Since s is an integer in 0…d, capacity k = q−s realizes that point of A. The corresponding capacity for B is k = p+s. What remains is to check whether clipping a row removes a needed point.

## Wide windows

Hold p,q,A,B,x,y fixed while t varies. The global endpoints are X = (t−1)p + 1 + x and Y = tq − y. The previous rules require Y−X ≥ 7 and Y ≤ 255. At capacity k the complete intersected interval is

    lower(k) = max(X, (t−1)k + 1 + U(k))
    upper(k) = min(Y, tk − V(k)).

Let r be the last boundary index, a the first increment of A, b the first increment of B, and b₀ = B(0). The original offset ranges give x ≤ p−1−B(r) and y ≤ q−1−A(r).

**The global endpoints.** For the maximum to equal Y, we need y ≥ b₀, since V(k) ≥ b₀ for all k. When this holds, capacity q attains Y because V(q)=b₀. Capacity p attains X because U(p)=0. Both endpoints are actually present. To see why, U(p)+V(p)=B(r) ≤ p−1 and U(q)+V(q)=A(r)+b₀ ≤ q−1. The sum U(k)+V(k) is convex in k as a sum of maxima of affine functions. It follows that U(k)+V(k) ≤ k−1 everywhere between p and q. Thus each uncut row is nonempty. The offset bounds also give X ≤ tk−V(k) and Y ≥ (t−1)k+1+U(k). Intersecting with [X,Y] cannot erase a row.

**The lower boundary.** Clipping raises the effective lower correction at k to max(U(k), x−(t−1)(k−p)). A(0) can still be attained exactly when

    x ≤ (t−1)(d−a).

Indeed U(k)=0 just when k ≤ q−a. The largest such k is the easiest place to retain zero. That same test suffices for all other points. Their supporting slopes are at most a, so we can take k ≥ q−a, where the added correction is already nonpositive.

**The upper boundary.** Clipping raises the effective upper correction to max(V(k), y−t(q−k)). The lowest k with V(k)=b₀ is p+b. The analogous necessary and sufficient test is

    y − b₀ ≤ t(d−b).

For later points we can take k ≤ p+b, where the added correction is at most b₀.

**The jump.** Define D(n,s) to be zero when n ≤ 0, the ceiling of n/s for positive n and s, and infinity for positive n with s=0. The hardware uses 256 for infinity because t cannot exceed 128.

    first = max(1, D(8−p+x+y,d), 1+D(x,d−a), D(y−b₀,d−b))
    last  = min(ceil(255/q), floor((255+y)/q)).

If y < b₀ or first > last, skip the entire family. Otherwise exactly the consecutive integers first through last pass. A zero denominator can eliminate all positive x or every y above b₀ before the counter even visits those offsets.

For example, take p=2, q=5, A=(0,3), B=(0,0). With x=1 the lower test would require 1 ≤ 0. All 51 possible t values fail, independently of y. With x=0 and y=0 the usable window is 2…51.

## Narrow windows

Here W is 1…6. The original rules consider the rows

    lower(k) = max(U(k), 1 if k>q−x else 0)
    upper(k) = W − max(V(k), 1 if k<p+y else 0).

They start x at a and y at b. A zero increment already fixes its offset at zero. The new rule for a positive increment is simple. **If the next increment repeats it, keep only the first offset. Otherwise keep the entire original offset range.**

For the lower side, A(2)=2a forces the sole supporting slope at index 1 to be a. Its only capacity is q−a, whose lower correction must be zero. A larger x forces that correction to one. Every y paired with such an x is impossible. At x=a no required zero is disturbed. If the next increment is smaller, every positive index has a supporting right slope strictly below a. Its capacity is above q−a, where U(k) is already at least one. Raising the lower endpoint to at least one has no effect. Index zero still has a witness at q−x. The proof for the upper side exchanges A with B and the direction of the capacity axis with its reverse.

For completeness, U(k)+V(k) ≤ W by convexity and the endpoint bounds. Raising a zero to one can only conflict with an opposite W at p or q, where the extra restriction on that side does not apply. For W=1 both sides can raise zero simultaneously and erase an interior row. In that case the needed positive-index supports are at the extremes, and the required zero-index witnesses each have one unraised endpoint. The circuit drops the empty rows. The full comparison found 126 such absent lanes in accepted profiles.

The original 110,787 narrow offset pairs reduce to 50,870. Whole rows and columns disappear. Each narrow slope family retains at least one pair. Of 5,784 **wide** offset families, 3,701 disappear completely.

## Keeping reserved numbers in the general format

For each wide slope pair the scanner reports one group of

    (p−B(r)) × (q−A(r)) × ceil(255/q)

equal-stride blocks. The grouping order is x, then y, then t fastest. Narrow families group the Cartesian product of x and y with y fastest, preserving the zero-increment special case. The [group circuit](bundle.sv) needs only these arithmetic lengths. A 33-bit interval consumes group size × owner slots × position stride codes. The sum over all groups remains exactly 7,433,170,327.

The matched offset is divided by the original position stride. Its remainder is the stock base. Three additional fixed private ticks separate the owner ordinal, the tray count and the endpoint offsets. For narrow families the middle divisor is one. Non-tray words also wait all three ticks. A wide member is rejected if its original upper endpoint exceeds 255 or its width falls below seven. The original lane and position checks still run. The selector thus preserves both the arithmetic meaning and the reserved gaps. No temporary sequence of expanded blocks is stored in the device.

The largest group uses p=6, q=7, r=0, A(0)=B(0)=0. It contains 6 × 7 × 37 = 1,554 logical intervals, each with 13 owner slots and stride 256. Its 5,171,712 positions begin at 6,796,797,723. At t=2 and x=y=0 the width is seven. A base of 248 is valid. The next one would make the greatest stock 256. The [integrated edge tests](edges.cpp) probe that exact boundary.

## What is measured

[link.py](link.py) composes the existing startup logic, replaces its tray stage and augments the private selector. The input is the same retained word. The original crate module remains in place. The software reference is used only for comparison. The [test port](inspect.sv) expands group members without advancing the scanner so that their entire original ordering can be checked. A separate clocked test exercises the actual three-tick selector.

The 32-bit reader still needs 43 edges after scan completion to arm. The 33-bit reader now needs 46. The extra three apply to every valid saved word. These are simulated ticks, with reset at tick zero and immediately neutral controls. No clock frequency, area, power or physical information-channel result follows from them.

## Unresolved

The next large common stages are the anchor and periodic scans. Can they also jump by arithmetic while preserving the meaning of every old word?
