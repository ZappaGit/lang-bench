// Word frequency: Rust implementation of SPEC.md.
// Build: rustc -C opt-level=3 -o impl/rust/wf impl/rust/wf.rs
use std::cmp::Reverse;
use std::collections::HashMap;
use std::env;
use std::fs;
use std::io::{self, Write};
use std::process::ExitCode;

const DEFAULT_TOP: usize = 20;
const LATIN_FIRST: u32 = 0xC0;
const LATIN_LAST: u32 = 0xFF;
const LATIN_UPPER_LAST: u32 = 0xDE;
const MULTIPLICATION: u32 = 0xD7;
const DIVISION: u32 = 0xF7;
const CASE_OFFSET: u32 = 0x20;

fn is_token_char(cp: u32) -> bool {
    matches!(cp, 0x30..=0x39 | 0x41..=0x5A | 0x61..=0x7A)
        || ((LATIN_FIRST..=LATIN_LAST).contains(&cp) && cp != MULTIPLICATION && cp != DIVISION)
}

fn to_lower(cp: u32) -> u32 {
    if (0x41..=0x5A).contains(&cp)
        || ((LATIN_FIRST..=LATIN_UPPER_LAST).contains(&cp) && cp != MULTIPLICATION)
    {
        cp + CASE_OFFSET
    } else {
        cp
    }
}

fn count_tokens(text: &str) -> HashMap<String, u64> {
    let mut counts: HashMap<String, u64> = HashMap::new();
    let mut current = String::new();
    for ch in text.chars() {
        let cp = ch as u32;
        if is_token_char(cp) {
            // Token characters are at most U+00FF, so char::from_u32 always succeeds.
            if let Some(lower) = char::from_u32(to_lower(cp)) {
                current.push(lower);
            }
        } else if !current.is_empty() {
            *counts.entry(std::mem::take(&mut current)).or_insert(0) += 1;
        }
    }
    if !current.is_empty() {
        *counts.entry(current).or_insert(0) += 1;
    }
    counts
}

fn parse_top(raw: &str) -> Option<usize> {
    if raw.is_empty() || !raw.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    raw.parse().ok()
}

fn usage() -> ExitCode {
    eprintln!("usage: wf FILE [N]");
    ExitCode::from(2)
}

fn main() -> ExitCode {
    let args: Vec<String> = env::args().collect();
    if args.len() != 2 && args.len() != 3 {
        return usage();
    }

    let top = if args.len() == 3 {
        match parse_top(&args[2]) {
            Some(value) => value,
            None => return usage(),
        }
    } else {
        DEFAULT_TOP
    };

    let bytes = match fs::read(&args[1]) {
        Ok(bytes) => bytes,
        Err(_) => {
            eprintln!("error: cannot open {}", args[1]);
            return ExitCode::from(1);
        }
    };
    let text = String::from_utf8_lossy(&bytes);

    let mut rows: Vec<(String, u64)> = count_tokens(&text).into_iter().collect();
    // String comparison in Rust is byte-wise UTF-8, which equals code point order.
    rows.sort_by(|a, b| (Reverse(a.1), &a.0).cmp(&(Reverse(b.1), &b.0)));

    let limit = if top == 0 { rows.len() } else { top.min(rows.len()) };
    let mut out = String::new();
    for (token, count) in rows.iter().take(limit) {
        out.push_str(&format!("{}\t{}\n", count, token));
    }

    let stdout = io::stdout();
    let mut handle = stdout.lock();
    if handle.write_all(out.as_bytes()).and_then(|_| handle.flush()).is_err() {
        return ExitCode::from(1);
    }
    ExitCode::SUCCESS
}
