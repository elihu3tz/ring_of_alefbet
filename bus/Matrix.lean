-- bus matrix in Lean 4: the NAND tree of bus.py matrix_word, moved to Lean.
-- Tree rule = pairwise NAND per level, an odd last bit carried up.
-- This rule is the agent's (bus.py), not the owner's definition.
def nand (a b : Bool) : Bool := !(a && b)

def level : List Bool → List Bool
  | a :: b :: rest => nand a b :: level rest
  | xs => xs

def rootF : Nat → List Bool → Option Bool
  | 0, _ => none
  | _, [] => none
  | _, [x] => some x
  | n + 1, xs => rootF n (level xs)

def isBit (c : Char) : Bool := c == '0' || c == '1'

def word (cs : List Char) : String :=
  if (cs.length == 6 || cs.length == 7) && cs.all isBit then
    match rootF 8 (cs.map (· == '1')) with
    | some true => "T"
    | some false => "F"
    | none => "U"
  else "U"

-- the bus selftest cases, checked by the Lean kernel
example : rootF 8 [true, true, true, true, false, false] = some false := by decide
example : rootF 8 [true, true, false, true, true, false, false] = some false := by decide
example : rootF 8 [true, true, false, false, false, false, true] = some true := by decide

def allWords (n : Nat) : List (List Bool) :=
  (List.range (2 ^ n)).map fun v => (List.range n).reverse.map fun i => v.testBit i

-- every 6- and 7-bit word has a root (compiled check)
theorem total6 : (allWords 6).all (fun w => (rootF 8 w).isSome) = true := by native_decide
theorem total7 : (allWords 7).all (fun w => (rootF 8 w).isSome) = true := by native_decide

def chunks7 : Nat → List Char → List (List Char)
  | 0, _ => []
  | _, [] => []
  | n + 1, cs => cs.take 7 :: chunks7 n (cs.drop 7)

def main : IO Unit := do
  for w in ["111100", "1101100", "1100001", "1011011", "0000111", "11011001"] do
    IO.println s!"CHNK|bus|lean|matrix|{w}|root={word w.toList}"
  let r := String.join ((chunks7 8 "110000110110110000111".toList).map word)
  IO.println s!"CHNK|bus|lean|matrix|21bit|root={r}"
  let t6 := ((allWords 6).filter fun w => rootF 8 w == some true).length
  let t7 := ((allWords 7).filter fun w => rootF 8 w == some true).length
  IO.println s!"CHNK|bus|lean|matrix|words6=64|root_T={t6}"
  IO.println s!"CHNK|bus|lean|matrix|words7=128|root_T={t7}"
