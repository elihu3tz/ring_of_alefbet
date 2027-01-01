import FormalConjectures.Millennium.NavierStokes

def R3Target : Prop :=
  ∀ (nu : ℝ), nu > 0 →
    ∀ (u₀ : EuclideanSpace ℝ (Fin 3) → EuclideanSpace ℝ (Fin 3)),
      NavierStokes.InitialVelocityConditionDecay u₀ →
      ∃ v p, NavierStokes.NavierStokesExistenceAndSmoothnessRn nu u₀ (f := 0) v p

#check (@NavierStokes.navier_stokes_existence_and_smoothness_R3 : R3Target)
#print axioms NavierStokes.navier_stokes_existence_and_smoothness_R3
