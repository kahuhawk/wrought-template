//! Command-line entry point. Parses the arguments and hands over to the library;
//! all logic belongs in `src/lib.rs`.

use clap::Parser;
use wrought_template::{Cli, run};

fn main() {
    let cli = Cli::parse();
    println!("{}", run(&cli));
}

/// Deliberate mistake to prove the Windows check blocks a merge. Never merge this.
#[cfg(windows)]
#[allow(dead_code)]
fn windows_only_mistake() -> bool {
    let answer = true;
    return answer;
}
