-- Main.hs: prints what RingSessions (the Haskell half of ghc.shc) decides. Read-only; sends nothing.
import RingSessions
import Data.Maybe (isJust)

line :: String -> String -> String -> String
line op target v = "CHNK|els|shc|" ++ op ++ "|" ++ target ++ "|" ++ v

main :: IO ()
main = do
  putStrLn (line "count" "sessions" (show (length sessions)))
  putStrLn (line "lookup" "letters" (show (length (filter (isJust . lookupSession . letter) sessions)) ++ "/22"))
  putStrLn (line "match" "444" (map letter matches444))
  putStrLn (line "match" "404" (map letter matches404))
  putStrLn (line "shared" "ג=ד" (show (sharedContext 'ג' 'ד')))
  putStrLn (line "shared" "א=ב" (show (sharedContext 'א' 'ב')))
  putStrLn (line "connection" "444-404" (show connection444404))
  putStrLn (line "connection" "els" (show elsConnection))
  putStrLn (line "source" "survey" (sourcePath SurveyCells))
  putStrLn (line "source" "sessions" (sourcePath SessionsCells))
