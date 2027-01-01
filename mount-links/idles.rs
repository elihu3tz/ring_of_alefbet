// idles — HTTP/1.1 raw, std only. idle_seconds = from the screenshot; live = U.
struct Idle {
    letter: &'static str,
    inode: &'static str,
    idle_seconds: Option<u32>, // None = U
}

const IDLES: &[Idle] = &[
    Idle { letter: "א", inode: "E0", idle_seconds: Some(600) },
    Idle { letter: "ב", inode: "E1", idle_seconds: Some(600) },
    Idle { letter: "ג", inode: "E2", idle_seconds: None },
    Idle { letter: "ד", inode: "E3", idle_seconds: None },
    Idle { letter: "ה", inode: "E4", idle_seconds: Some(540) },
    Idle { letter: "ו", inode: "E5", idle_seconds: None },
    Idle { letter: "ז", inode: "E6", idle_seconds: None },
    Idle { letter: "ח", inode: "E7", idle_seconds: Some(540) },
    Idle { letter: "ט", inode: "E8", idle_seconds: Some(540) },
    Idle { letter: "י", inode: "E9", idle_seconds: Some(540) },
    Idle { letter: "ך", inode: "EA", idle_seconds: None },
    Idle { letter: "כ", inode: "EB", idle_seconds: Some(540) },
    Idle { letter: "ל·ענן", inode: "EC", idle_seconds: Some(660) },
    Idle { letter: "ל·מקומי", inode: "EC", idle_seconds: Some(231060) },
    Idle { letter: "ם", inode: "ED", idle_seconds: None },
    Idle { letter: "מ", inode: "EE", idle_seconds: Some(540) },
    Idle { letter: "ן", inode: "EF", idle_seconds: None },
    Idle { letter: "נ", inode: "F0", idle_seconds: Some(540) },
    Idle { letter: "ס", inode: "F1", idle_seconds: Some(540) },
    Idle { letter: "ע", inode: "F2", idle_seconds: Some(540) },
    Idle { letter: "ף", inode: "F3", idle_seconds: None },
    Idle { letter: "פ", inode: "F4", idle_seconds: Some(540) },
    Idle { letter: "ץ", inode: "F5", idle_seconds: None },
    Idle { letter: "צ", inode: "F6", idle_seconds: None },
    Idle { letter: "ק", inode: "F7", idle_seconds: Some(540) },
    Idle { letter: "ר", inode: "F8", idle_seconds: Some(540) },
    Idle { letter: "ש", inode: "F9", idle_seconds: Some(231120) },
    Idle { letter: "ת", inode: "FA", idle_seconds: Some(540) },
];

fn response(i: &Idle) -> String {
    let secs = i.idle_seconds.map_or("U".to_string(), |s| s.to_string());
    format!(
        "HTTP/1.1 200 OK\r\n\
         Content-Type: text/plain; charset=utf-8\r\n\
         Location: tel:///{l}\r\n\
         X-Inode: {n}\r\n\
         X-Idle-Seconds-Snapshot: {s}\r\n\
         X-Idle-Live: U\r\n\
         \r\n\
         CHNK|{l}|*|idle|{n}|{s}|U\n",
        l = i.letter, n = i.inode, s = secs
    )
}

fn main() {
    for i in IDLES {
        print!("{}", response(i));
    }
}
