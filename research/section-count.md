# Counting cycles on one ordered section

Analytical reduction. Uses only the absorbing box and strict backward comparison in [global dynamics](global-dynamics.md). It does not require the critical-gain or disk finiteness arguments.

Write x,y,z for gamma,H,I and p for the equilibrium. On the compact attractor no two distinct points are even weakly ordered in (x,−y,−z): a nonzero nonnegative difference becomes strictly positive in reverse time and its first component then grows without bound. Consequently **each coordinate pair projects injectively**, since equality of two coordinates implies comparability. The inverse on the image is continuous by compactness. In particular each cycle projects to a Jordan curve in (x,y).

At x=p_x the sign of x' is exactly that of z−p_z. At such a point y and z must be strictly oppositely ordered relative to their equilibrium values unless the point is p. Thus every crossing below p_y goes right, every crossing above goes left, and tangency is impossible. Moreover z strictly decreases with y among all attractor points of this section.

Every nonconstant cycle meets both rays. Otherwise x stays strictly on one side (a tangent contact is impossible). If x>p_x, then z>p_z at the minimum of x by the first nullcline. At a minimum of x, x'' ≥ 0 implies z' ≥ 0, hence y' > 0 if z>p_z. This implies y < v(x_min), whereas y ≥ v(x_min) everywhere by evaluating the y minimum. Contradiction. At a maximum of x below p_x the reversed inequalities give the same contradiction. Therefore x straddles p_x.

Crossings are isolated and finite by transversality and compactness. The signed number of intersections of the projected Jordan curve with the downward vertical ray from p is its winding number up to sign. All crossings have one sign and at least one occurs, so exactly one occurs and p is enclosed. Likewise for the upper ray. Distinct projected cycles are disjoint and nested, with the smaller y on the lower ray corresponding to the enclosing cycle.

## Consequences for the test gain

Every periodic orbit is represented exactly once on x=1/2, 0<y<p_y, z>1. In particular the attracting cycle surrounds the saddle by the [disjoint return boxes](wider.log). A third cycle must have a different y; the two local uniqueness squares do not exclude the rest of this ordered section. The remaining exclusion problem is to rule out additional first-return fixed points on the attractor trace, including both exterior intervals. This reduction does not supply the unknown function z(y).
