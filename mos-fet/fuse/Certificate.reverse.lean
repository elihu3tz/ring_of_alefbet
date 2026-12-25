def observations : List Bool := [true, true, true, true]
def order : List Nat := [3, 2, 1, 0]
example : observations.length = 4 := by decide
example : observations.all id = true := by decide
example : order = [3, 2, 1, 0] := by decide
