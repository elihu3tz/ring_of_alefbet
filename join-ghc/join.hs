-- join.hs: join.js in Haskell, base only (ghc -O0 join.hs). Same input files, same bytes on stdout; a missing file or a wrong count ends with exit 1, as in node.
module Main (main) where

import Data.Bits (testBit)
import Data.Char (isSpace)
import Data.List (dropWhileEnd, intercalate, isPrefixOf)
import System.IO

root, env :: String
root = "$elihu3tz"
env = "$els"

a, b, c :: [Int]
a = [149, 142, 59, 25, 179, 189, 117, 243, 12, 221, 202, 244, 94, 100, 174, 69, 247, 76, 119, 231, 32, 252, 207, 133, 59, 242, 37, 52, 33, 189, 233, 78]
b = [127, 208, 30, 235, 70, 125, 61, 98, 153, 93, 228, 180, 209, 254, 237, 52, 188, 47, 10, 156, 159, 159, 215, 94, 107, 110, 46, 108, 219, 126, 100, 59]
c = [234, 127, 229, 246, 253, 194, 202, 157, 247, 162, 63, 75, 175, 155, 83, 251, 75, 243, 253, 123, 255, 99, 56, 251, 212, 157, 219, 219, 254, 195, 159, 245]

data CNF = CNF { variables :: Int, clauses :: [[Int]], comments :: [String] }

parseCNF :: String -> Either String CNF
parseCNF source = go (map trim (lines source)) (CNF 0 [] []) (-1) []
  where
    trim = dropWhileEnd isSpace . dropWhile isSpace
    go [] (CNF v cs ms) declared open
      | not (null open) || length cs /= declared = Left "Invalid DIMACS CNF"
      | otherwise = Right (CNF v (reverse cs) (reverse ms))
    go (s : rest) f@(CNF v cs ms) declared open
      | null s = go rest f declared open
      | "c " `isPrefixOf` s = go rest (CNF v cs (s : ms)) declared open
      | "p cnf " `isPrefixOf` s = case words s of
          (_ : _ : n : m : _) -> go rest (CNF (read n) cs ms) (read m) open
          _ -> Left "Invalid DIMACS CNF"
      | otherwise = let (cs', open') = foldl token (cs, open) (map read (words s)) in go rest (CNF v cs' ms) declared open'
    token (cs, open) 0 = (reverse open : cs, [])
    token (cs, open) k = (cs, k : open)

main :: IO ()
main = do
  mapM_ (`hSetEncoding` utf8) [stdout, stderr]
  hSetNewlineMode stdout noNewlineTranslation
  let load p = do
        h <- openFile p ReadMode
        hSetEncoding h utf8
        text <- hGetContents h
        either (ioError . userError) return (parseCNF text)
  branch <- load "chnk_branch.cnf"
  base85 <- load "els_elihu3tz_base85.cnf"
  let shift k = signum k * (abs k + variables branch)
      offset = variables branch + variables base85
      nand i = [[x, z], [y, z], [-x, -y, -z], [set a x], [set b y], [set c z]]
        where
          (x, y, z) = (offset + i + 1, offset + 256 + i + 1, offset + 512 + i + 1)
          (byte, bit) = i `divMod` 8
          set bytes v = if testBit (bytes !! byte) bit then v else -v
      out = clauses branch ++ map (map shift) (clauses base85) ++ concatMap nand [0 .. 255]
      range from = show (offset + from + 1) ++ ".." ++ show (offset + from + 256)
  putStr $ unlines
    [ "c root=" ++ root
    , "c env=" ++ env
    , "c FRAME=CHNK"
    , "c ENCODING=BASE85"
    , "c RELATION=NAND"
    , "c SOURCE=chnk_branch.cnf offset=0"
    , intercalate "\n" (comments branch)
    , "c SOURCE=els_elihu3tz_base85.cnf offset=" ++ show (variables branch)
    , intercalate "\n" (comments base85)
    , "c NAND_A=" ++ range 0
    , "c NAND_B=" ++ range 256
    , "c NAND_C=" ++ range 512
    , "p cnf " ++ show (offset + 768) ++ " " ++ show (length out)
    , intercalate "\n" (map (\k -> unwords (map show k) ++ " 0") out)
    ]
