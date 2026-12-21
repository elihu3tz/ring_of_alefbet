// inode.tsx

export type SessionInode = {
    id: string;
    name: string;
    location: string;
    status: string;
    updated_utc: string;
    pending: string;
};

export type LetterInode = {
    letter: string;
    address: string;

    letter_code: {
        hex: string;
        dec: number;
    };

    sessions: readonly SessionInode[];
};

export type Inode = {
    snapshot_utc: string;
    letters: readonly LetterInode[];
};

export const inode: Inode = {
    snapshot_utc: "2026-12-21T00:06:00Z",

    letters: [
        {
            letter: "א",
            address: "tel:///א",

            letter_code: {
                hex: "E0",
                dec: 224,
            },

            sessions: [
                {
                    id: "session_01Hk3Ns13n7UtGfoj6dNFRRL",
                    name: "Aא · reg · seed 01",
                    location: "מחשב (bridge)",
                    status: "ממתין",
                    updated_utc: "2026-12-20T23:56:00Z",
                    pending: "answer the pending request in linked session [n]",
                },
                {
                    id: "session_01Hk3Ns1dfpHpvqHPRZJ6Jt6",
                    name: "Aא·n · derivative mount n",
                    location: "מחשב",
                    status: "ממתין",
                    updated_utc: "2026-12-17T05:03:00Z",
                    pending: "לפתוח את refs/talk/n ולדחוף אליו, או לא עכשיו?",
                },
            ],
        },
    ],
};
