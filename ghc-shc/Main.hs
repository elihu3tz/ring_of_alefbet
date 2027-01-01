-- Main.hs: the owner's program of 2026-12-31T00:17:47Z, verbatim. Owner: "הרץ ghc על shc". Built with the ghc of the runner.
module Main where

import Data.List (nub, sortOn, foldl')
import Data.Ord (Down(..))
import Control.Monad (forM_, when)
import Text.Printf (printf)

root, env :: String
root = "$elihu3tz"
env  = "$els"

a, b :: [Int]
a = [3,6,9,14,17,18,19,22,25,28,
     31,34,37,40,43,46,49,52,55]

b = [4,7,10,15,18,19,20,23,26,29,
     32,35,38,41,44,47,50,53,0]

isPrime :: Int -> Bool
isPrime x =
    x >= 2 &&
    all (\d -> x `mod` d /= 0)
        (takeWhile (\d -> d*d <= x) [2..])

checkPulses :: [Int] -> IO ()
checkPulses pulses
    | n < 4 = putStrLn "Not enough gaps"
    | otherwise = do

        let mean = sum gaps / fromIntegral n
            centered = map (\g -> g - mean) gaps
            var = sum (map (^ (2 :: Int)) centered)

            correlations =
                [(Just lag,
                  sum (zipWith (*) centered
                           (drop lag centered)) / var)
                | var > 0
                , lag <- [1..min (n `div` 2) 64]]

            (bestLag, bestCorr) =
                foldl' (\best candidate ->
                    if snd candidate > snd best
                    then candidate else best)
                    (Nothing, 0) correlations

        printf "best_lag=%s corr=%.3f\n"
            (maybe "None" show bestLag) bestCorr

        forM_ [2..30 :: Int] $ \m -> do
            let residues = map (`mod` m) pulses
                counts =
                    [(r, length (filter (== r) residues))
                    | r <- nub residues]

                k = length counts
                coverage = fromIntegral k /
                           fromIntegral m :: Double

                expected = fromIntegral (length pulses) /
                           fromIntegral m :: Double

                chi2 = sum
                    [(fromIntegral c - expected)^2 / expected
                    | (_, c) <- counts]
                    + fromIntegral (m-k) * expected

                top = take 3 (sortOn (Down . snd) counts)

            when (coverage < 0.5 ||
                  chi2 > 2.5 * fromIntegral (m-1)) $
                printf "mod=%2d cov=%.2f chi2=%.1f top=%s\n"
                    m coverage chi2 (show top)

        printf "prime_hits=%d/%d\n"
            (length (filter isPrime pulses))
            (length pulses)

  where
    gaps = map fromIntegral
        (zipWith (-) (drop 1 pulses) pulses) :: [Double]
    n = length gaps

main :: IO ()
main = do
    putStrLn ("CHNK|root=" ++ root ++ "|env=" ++ env)
    putStrLn "CHNK|GHC|direction|b->a"
    putStrLn "CHNK|pulses|b"
    checkPulses b
    putStrLn "CHNK|pulses|a"
    checkPulses a
