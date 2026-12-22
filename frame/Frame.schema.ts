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
