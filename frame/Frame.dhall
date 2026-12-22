-- Frame.dhall: env = .els | root = @elihu3tz | namespace = .ymlc (github.com/elihu3tz)
-- The frame below is the owner's, unchanged. Frame.reg.zig derives the links from it:
--   .dot = 4 -> grid 2x2 (n0 n1 / n2 n3)
--   .idot.horizontal = 2 -> n0--n1, n2--n3 ; .idot.vertical = 2 -> n0--n2, n1--n3
{ env = ".els"
, root = "@elihu3tz"
, namespace = ".ymlc"
-- idles -> dots (outside the frame; the frame is unchanged). The line א..ת is cut into 4
-- segments placed round the ring n0 -> n1 -> n3 -> n2; a final sits with its letter, main with ל.
, idles =
    { n0 = [ "א", "ב", "ג", "ד", "ה", "ו" ]
    , n1 = [ "ז", "ח", "ט", "י", "כ", "ך" ]
    , n3 = [ "ל", "מ", "ם", "נ", "ן", "ס", "ע", "פ", "ף", "main" ]
    , n2 = [ "צ", "ץ", "ק", "ר", "ש", "ת" ]
    }
, `Frame.tsx` =
    { `Frame.reg` =
        { boundary =
            { `.dot` = 4
            , `.idot` =
                { horizontal = 2
                , vertical = 2
                }
            }
        , format = ".tsx"
        , `Frame.schema.ts` =
            { source =
                ''
                export type Dot = ".dot";
                export type Idot = ".idot";

                export type Axis =
                    | "horizontal"
                    | "vertical"
                    | "diagonal";

                export type Dotfile<APIField extends string> =
                    Exclude<APIField, Dot | Idot>;

                export type Frame = {
                    boundary: {
                        ".dot": 4;
                        ".idot": {
                            horizontal: 2;
                            vertical: 2;
                        };
                    };
                    format: ".ts" | ".tsx";
                };

                export type SingleFrame = Frame & {
                    format: ".tsx";
                };
                ''
            , `Frame.ctx` =
                { source =
                    ''
                    // Frame.tsx

                    import type { SingleFrame } from "./Frame.schema";

                    export const frame = {
                        boundary: {
                            ".dot": 4,
                            ".idot": {
                                horizontal: 2,
                                vertical: 2
                            }
                        },
                        format: ".tsx"
                    } as const satisfies SingleFrame;
                    ''
                }
            }
        }
    }
}
