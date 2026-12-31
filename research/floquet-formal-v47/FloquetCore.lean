import Std

namespace FloquetV45
set_option maxRecDepth 1000
set_option maxHeartbeats 20000000
abbrev Iv := Int × Int
abbrev Vec := List Iv
abbrev Mat := List Vec

def S : Int := 6277101735386680763835789423207666416102355444464034512896
def ceilD (a b : Int) : Int := -((-a) / b)
def q (a : Int) : Iv := (a*S,a*S)
def add (a b : Iv) : Iv := (a.1+b.1,a.2+b.2)
def neg (a : Iv) : Iv := (-a.2,-a.1)
def sub (a b : Iv) : Iv := add a (neg b)
def mul (a b : Iv) : Iv :=
  let p := a.1*b.1
  let q' := a.1*b.2
  let r := a.2*b.1
  let t := a.2*b.2
  (min (min p q') (min r t) / S, ceilD (max (max p q') (max r t)) S)
def divN (a : Iv) (n : Int) : Iv := (a.1/n,ceilD a.2 n)
-- Only used with strictly positive denominator intervals in this pilot.
def divI (a b : Iv) : Iv :=
  let p := a.1*S / b.1
  let q' := a.1*S / b.2
  let r := a.2*S / b.1
  let t := a.2*S / b.2
  let P := ceilD (a.1*S) b.1
  let Q := ceilD (a.1*S) b.2
  let R := ceilD (a.2*S) b.1
  let T := ceilD (a.2*S) b.2
  (min (min p q') (min r t), max (max P Q) (max R T))
def mag (a : Iv) : Int := max (max a.1 (-a.1)) (max a.2 (-a.2))
def sym (r : Int) : Iv := (-r,r)
def pt (r : Int) : Iv := (r,r)
def valid (a : Iv) : Bool := decide (a.1 ≤ a.2)
def va (a b : Vec) : Vec := List.zipWith add a b
def ma (a b : Mat) : Mat := List.zipWith va a b
def dot (a b : Vec) : Iv := (List.zipWith mul a b).foldl add (0,0)
def col (A : Mat) (i : Nat) : Vec := A.map (fun a => (a[i]?).getD (0,0))
def mm (A B : Mat) : Mat := A.map (fun a => [dot a (col B 0),dot a (col B 1),dot a (col B 2)])
def ms (A : Mat) (h : Iv) : Mat := A.map (fun a => a.map (fun x => mul x h))
def md (A : Mat) (n : Int) : Mat := A.map (fun a => a.map (fun x => divN x n))
def zeroM : Mat := [[q 0,q 0,q 0],[q 0,q 0,q 0],[q 0,q 0,q 0]]
def eye : Mat := [[q 1,q 0,q 0],[q 0,q 1,q 0],[q 0,q 0,q 1]]
def atV (a : Vec) (k : Nat) : Iv := (a[k]?).getD (0,0)
def atM (a : List Mat) (k : Nat) : Mat := (a[k]?).getD zeroM
def atC (a : List Vec) (k : Nat) : Vec := (a[k]?).getD []
def conv (a b : Vec) (k : Nat) : Iv :=
  (List.range (k+1)).foldl (fun acc i => add acc (mul (atV a i) (atV b (k-i)))) (q 0)
def reductions (k : Int) : Nat := (List.range 32).foldl (fun n _ => if k > (S/2)*2^n then n+1 else n) 0
def expPos (k : Int) : Iv :=
  let n := reductions k
  let x := divN (pt k) (2^n)
  let (term,total) := (List.range 48).foldl (fun (term,total) j =>
    let t := divN (mul term x) (Int.ofNat (j+1)); (t,add total t)) (q 1,q 1)
  let tail := divN (mul term x) 49
  let a := (total.1,total.2+2*tail.2)
  (List.range n).foldl (fun v _ => mul v v) a
def expPoint (k : Int) : Iv := if k < 0 then divI (q 1) (expPos (-k)) else expPos k
def expI (a : Iv) : Iv := ((expPoint a.1).1,(expPoint a.2).2)
def tanhPos (k : Int) : Iv := let e := expPos (2*k); divI (sub e (q 1)) (add e (q 1))
def tanhPoint (k : Int) : Iv := if k < 0 then neg (tanhPos (-k)) else tanhPos k
def tanhI (a : Iv) : Iv := ((tanhPoint a.1).1,(tanhPoint a.2).2)
def field (X : Vec) (R : Iv) : Vec :=
  let g := atV X 0; let h := atV X 1; let i := atV X 2
  let hd := sub (mul g (sub (q 2) h)) (mul R (tanhI h))
  [sub (mul i (sub (q 1) g)) g,hd,sub (add (mul (mul (q 20) (tanhI i)) hd) (q 1)) i]
structure Jet where
  g : Vec
  h : Vec
  i : Vec
  a : Vec
  b : Vec
  c : Vec
  d : Vec
  hd : Vec
  J : List Mat

def coeffs (j : Jet) (k : Nat) : Vec := [atV j.g k,atV j.h k,atV j.i k]
def jetInit (j : Jet) (X : Vec) (n : Nat) (variation : Bool) : Bool :=
  [j.g,j.h,j.i,j.a,j.b].all (fun v => v.length == n+1 && v.all valid) &&
  [j.c,j.d,j.hd].all (fun v => v.length == n && v.all valid) &&
  j.J.length == (if variation then n else 0) && coeffs j 0 == X &&
  atV j.a 0 == tanhI (atV X 1) && atV j.b 0 == tanhI (atV X 2)
def jac (j : Jet) (R : Iv) (k : Nat) : Mat :=
  let t := q (if k == 0 then 1 else 0)
  [[sub (neg t) (atV j.i k),q 0,sub t (atV j.g k)],
   [sub (mul (q 2) t) (atV j.h k),sub (neg (atV j.g k)) (mul R (atV j.c k)),q 0],
   [mul (q 20) (sub (mul (q 2) (atV j.b k)) (conv j.b j.h k)),
    mul (q (-20)) (add (conv j.b j.g k) (mul R (conv j.b j.c k))),
    sub (mul (q 20) (conv j.d j.hd k)) t]]
def jetStep (j : Jet) (R : Iv) (variation : Bool) (k : Nat) : Bool :=
  let t := q (if k == 0 then 1 else 0)
  let n := Int.ofNat (k+1)
  atV j.c k == sub t (conv j.a j.a k) &&
  atV j.d k == sub t (conv j.b j.b k) &&
  atV j.hd k == sub (sub (mul (q 2) (atV j.g k)) (conv j.g j.h k)) (mul R (atV j.a k)) &&
  atV j.g (k+1) == divN (sub (sub (atV j.i k) (conv j.i j.g k)) (atV j.g k)) n &&
  atV j.h (k+1) == divN (atV j.hd k) n &&
  atV j.i (k+1) == divN (sub (add (mul (q 20) (conv j.b j.hd k)) t) (atV j.i k)) n &&
  atV j.a (k+1) == divN (conv j.c j.hd k) n &&
  atV j.b (k+1) == divN ((List.range (k+1)).foldl (fun acc u => add acc (mul (mul (atV j.d (k-u)) (q (Int.ofNat (u+1)))) (atV j.i (u+1)))) (q 0)) n &&
  (if variation then atM j.J k == jac j R k else true)
def varStep (J V : List Mat) (k : Nat) : Bool :=
  atM V (k+1) == md ((List.range (k+1)).foldl (fun acc i => ma acc (mm (atM J i) (atM V (k-i)))) zeroM) (Int.ofNat (k+1))
def hornerV (A : List Vec) (h : Iv) : Vec :=
  match A.reverse with
  | [] => []
  | a :: rs => rs.foldl (fun acc v => va v (acc.map (fun x => mul x h))) a
def hornerM (A : List Mat) (h : Iv) : Mat :=
  match A.reverse with
  | [] => []
  | a :: rs => rs.foldl (fun acc v => ma v (ms acc h)) a
def rowNorm (A : Mat) : Int := A.foldl (fun m r => max m (r.foldl (fun s x => s+mag x) 0)) 0

def wallR : Iv := (4121028034615899177267292420124001785727364342073107595262, 4121028034615899177267292420124001785727364342073107595421)
theorem wallR_eq : wallR = divI (q 1) (mul (q 2) (tanhI (q 1))) := by decide +kernel
end FloquetV45
