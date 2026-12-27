import Census.Leg

/-! The 18-vertex census once more, this time with compiled code
instead of the kernel: much faster, and one axiom more. -/

namespace Walk

theorem native18 : Leg 18 123867 (first 18) 0 :=
  leg_of_scan (by decide) (by native_decide) (by decide)

#print axioms native18

end Walk
