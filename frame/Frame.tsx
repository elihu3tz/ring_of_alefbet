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
