-- Return.hs OUT STEP_EXIT: return.sh in Haskell, built with ghc.
-- Statuses defined in handshake/chnk-handshake.mlc (chunkic): 0 every law holds, 125 a law breaks,
-- 2 a bad record (nothing decided), 3 NAK; any other status is not decided. 124 stays a timeout.
-- Two fields: returned (what runtime.R returned) and exit (the step's exit). Read from the end to the start.
import System.Environment (getArgs)
import System.Exit (exitWith, ExitCode(..))
import System.Directory (doesFileExist)
import Data.Char (isDigit)
import Data.Maybe (listToMaybe, mapMaybe)

exitLine :: String -> Maybe String
exitLine l = case splitAt 5 l of
  ("EXIT=", v) | not (null v) && all isDigit v -> Just v
  _ -> Nothing

decided :: String -> String
decided "0" = "every law holds"
decided "125" = "a law breaks"
decided "2" = "bad record"
decided "3" = "NAK"
decided _ = "not decided"

code :: Int -> ExitCode
code 0 = ExitSuccess
code n = ExitFailure n

main :: IO ()
main = do
  args <- getArgs
  let out = head args
      step = if length args > 1 then args !! 1 else "U"
  ok <- doesFileExist out
  body <- if ok then readFile out else return ""
  let bad = putStrLn ("CHNK|runtime.R|returned=2|exit=" ++ step ++ "|decided=bad record") >> exitWith (ExitFailure 2)
  if null body then bad else
    case listToMaybe (mapMaybe exitLine (reverse (lines body))) of
      Nothing -> bad
      Just r -> do
        let d = if step == "124" then "timeout" else decided r
        putStrLn ("CHNK|runtime.R|returned=" ++ r ++ "|exit=" ++ step ++ "|decided=" ++ d)
        exitWith (code (if step == "124" then 124 else read r))
