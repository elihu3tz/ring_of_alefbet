-- Haskell port of chmod-xor-chown-nand.sh (same steps, same output lines).
-- chmod applies the XOR chain to the exec bits of one fixture file; chown runs only when
-- NAND(x,x) over the XOR result is 111, and only to the current uid:gid (no owner change).
-- Build: ghc -O ChmodXorChownNand.hs   Run in any folder: it works in a temp subfolder and removes it.
import Control.Exception (bracket)
import Control.Monad (forM_, unless, when)
import Data.Bits ((.&.), (.|.), complement, shiftL, shiftR, xor)
import Numeric (showOct)
import System.Directory (createDirectory, getCurrentDirectory, removeDirectoryRecursive)
import System.Exit (ExitCode (..), exitWith)
import System.FilePath ((</>))
import System.Posix.Files (fileGroup, fileMode, fileOwner, getFileStatus)
import System.Posix.Process (getProcessID)
import System.Posix.User (getEffectiveGroupID, getEffectiveUserID)
import System.Process (readProcessWithExitCode)

type Bit = Int

nand :: Bit -> Bit -> Bit
nand a b = 1 - (a .&. b)

xorN :: Bit -> Bit -> Bit
xorN a b = let n = nand a b in nand (nand a n) (nand b n)

xbits :: Int -> [Bit]
xbits m = [(m `shiftR` p) .&. 1 | p <- [6, 3, 0]]

asMask :: [Bit] -> Int
asMask bs = sum [v `shiftL` p | (v, p) <- zip bs [6, 3, 0]]

chars :: [Bit] -> String
chars = concatMap show

oct4 :: Int -> String
oct4 m = let s = showOct m "" in replicate (4 - length s) '0' ++ s

imode :: FilePath -> IO Int
imode p = (\s -> fromIntegral (fileMode s) .&. 0o7777) <$> getFileStatus p

invoke :: [String] -> IO ()
invoke (cmd : args) = do
  (code, _, err) <- readProcessWithExitCode cmd args ""
  let n = case code of ExitSuccess -> 0; ExitFailure k -> k
  putStrLn ("  $ " ++ unwords (cmd : args) ++ "  [exit code: " ++ show n ++ "]")
  when (n /= 0) $ putStrLn err >> exitWith code
invoke [] = error "invoke: empty command"

check :: String -> Bool -> IO ()
check what ok = unless ok $ error ("assertion failed: " ++ what)

chunks3 :: [a] -> [[a]]
chunks3 [] = []
chunks3 xs = take 3 xs : chunks3 (drop 3 xs)

main :: IO ()
main = do
  cwd <- getCurrentDirectory
  pid <- getProcessID
  let dir = cwd </> ("chmod-xor-chown-nand." ++ show pid)
  bracket (createDirectory dir >> pure dir) removeDirectoryRecursive $ \d -> do
    let path = d </> "fixture"
    writeFile path "Isolated chmod XOR / chown NAND fixture\n"
    uid <- getEffectiveUserID
    gid <- getEffectiveGroupID
    invoke ["chmod", "0644", path]
    initial <- imode path
    putStrLn ("INITIAL: MODE=" ++ oct4 initial ++ " UID=" ++ show uid ++ " GID=" ++ show gid)
    let masks = map (map (read . pure)) (chunks3 "000111111111") :: [[Bit]]
    forM_ (zip [1 :: Int ..] masks) $ \(i, mask) -> do
      old <- imode path
      let result = zipWith xorN (xbits old) mask
          target = (old .&. complement 0o111) .|. asMask result
      check "target == old ^ mask" (target == old `xor` asMask mask)
      invoke ["chmod", oct4 target, path]
      actual <- imode path
      check "actual == target, rw/special kept" (actual == target && actual .&. complement 0o111 == initial .&. complement 0o111)
      -- NAND on XOR result, with both gate inputs the same (bitwise inversion).
      let gate = map (\x -> nand x x) result
      putStrLn ("S" ++ (if i < 10 then "0" else "") ++ show i ++ ": OLD=" ++ oct4 old ++ " XOR_MASK=" ++ oct4 (asMask mask)
                ++ " NEW=" ++ oct4 actual ++ " XOR_X=" ++ chars result ++ " NAND=" ++ chars gate)
      -- An explicit policy: only all-one NAND permits chown, and only to current uid:gid.
      if gate == [1, 1, 1]
        then do
          invoke ["chown", show uid ++ ":" ++ show gid, path]
          s <- getFileStatus path
          check "owner unchanged" (fileOwner s == uid && fileGroup s == gid)
          putStrLn ("  CHOWN: EXECUTED; UID=" ++ show (fileOwner s) ++ " GID=" ++ show (fileGroup s) ++ " (unchanged)")
        else putStrLn "  CHOWN: SKIPPED_BY_GATE"
    -- Reverse precisely the same masks in reverse order.
    forM_ (reverse masks) $ \mask -> do
      old <- imode path
      invoke ["chmod", oct4 (old `xor` asMask mask), path]
    s <- getFileStatus path
    m <- imode path
    check "restored" (m == initial && fileOwner s == uid && fileGroup s == gid)
    putStrLn ("RESTORED: MODE=" ++ oct4 m ++ " UID=" ++ show (fileOwner s) ++ " GID=" ++ show (fileGroup s))
    putStrLn "RECONSTRUCTION=T; OWNER_CHANGE=F; PRODUCTION_FILES_UNTOUCHED=T"
