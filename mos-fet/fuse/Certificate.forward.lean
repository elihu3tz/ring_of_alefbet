def observations : List Bool := [true, true, true, true]
def order : List Nat := [0, 1, 2, 3]
example : observations.length = 4 := by decide
example : observations.all id = true := by decide
example : order = [0, 1, 2, 3] := by decide
