# The threshold case without a nonzero Lyapunov coefficient

Analytical proof for review. Assume the positive parameters of [the original system](global-dynamics.md) and exactly the critical gain. The conclusion of the [disk argument](attractor-disk.md) extends to this case: singleton or disk, finitely many nested cycles, and only connections between successive levels besides those cycles and the equilibrium. The sign of the focus need not be known to classify the possibilities.

## 1. A compact period annulus cannot end here

Project along the positive strong stable eigenvector onto the center plane. Write D for the projected global attractor, p for the origin. Define E to be the points every neighborhood of which meets infinitely many distinct projected cycles. E is closed and contained in compact D. We claim E minus p is open in the punctured plane.

Indeed, for q in E distinct from p, choose distinct cycles approaching q and pass to a strictly nested subsequence as in the [finiteness proof](attractor-disk.md). For increasing disks the first disk already supplies a common ball about p. For decreasing disks we need to rule out pinching at p. Use the following local alternative, proved in §2:

* there is a whole neighborhood of p in D foliated off p by small cycles, or
* a fixed neighborhood of p is missed by all cycles.

In the first case one of the small Jordan cycles encloses a ball about p and lies in a ball of radius less than half the distance to q. All sufficiently late cycles approaching q must surround it by nesting. This also gives a common ball in the decreasing case. In either case the compact invariant limit of the disks has p in its interior. The boundary, convergence, winding and analytic transverse return arguments of the finiteness proof now apply verbatim: an orbit missed by all increasing disks stays outside the common ball in both time directions. Consequently q lies in an open annulus of cycles, proving the claim.

The punctured plane is connected and E is bounded. Therefore E minus p is empty. The foliated alternative would put an entire punctured neighborhood in E, so is impossible. The second alternative excludes p from E as well. Compactness gives finiteness.

## 2. Local alternative

Use linear coordinates (center, stable) with stable eigenvalue −S. In polar center coordinates and stable height r u, the blown-up equations have analytic one-turn map (R,U) near (0,0), with R=r+O(r²), U(0,u)=exp(−2πS/ω)u, as derived in [the critical return argument](global-dynamics.md). Solve U(r,h)=h analytically. If R(r,h)−r vanishes identically, the fixed points sweep small periodic orbits. Their projections cover a punctured neighborhood because at each angle their radius is r+O(r²) with derivative 1+O(r) uniformly. All belong to D and projection is injective.

Otherwise let n be the finite order of that displacement. Take a local center manifold of class at least n+3. On its section u=k(r)=O(r), let d=R(r,k)−r. Invariance gives U(r,k)−k=k(r+d)−k(r)=O(|d|). Since U_u−1 stays away from zero, k−h=O(|d|); since R_u=O(r²), d agrees with the analytic displacement up to O(r²|d|). Thus the center return has strict constant drift on a punctured interval.

For inward drift the center equilibrium is asymptotically stable, hence so is the full equilibrium by center manifold stability reduction. Its basin excludes all cycles locally. For outward drift every sufficiently small point on the center manifold stays local in backward time and tends to p, by iterating the inverse radial return and bounding the intervening turns. Its entire trajectory is bounded by forward absorption. Therefore this local graph belongs to the attractor. By injective projection it exhausts D near p. Hence p is a relative source, again excluding visiting cycles. This proves the alternative without assuming analyticity of a center manifold.

## 3. Consequences

For inward drift use the sink proof, for outward drift the relative-source proof. Every full forward trajectory has omega limit either p or a cycle: in the source case a mixed limit containing p would give a nontrivial orbit staying in a small closed source neighborhood in D forever forward. Indeed take increasingly late approaches to p preceded by last entries through its boundary. The times from entry to approach diverge by uniqueness and compactness, so a subsequential entry limit gives that orbit. If eventually trapped, the omega set itself is invariant there and reduces to p. For limits avoiding p use competitive Poincaré–Bendixson. This classification does not determine the focus sign at a particular parameter, the number of cycles, or all basins.
