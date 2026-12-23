//! Command-line entry point. Parses the arguments and hands over to the library;
//! all logic belongs in `src/lib.rs`.

use clap::Parser;
use wrought_placeholder::{Cli, run};

fn main() {
    let cli = Cli::parse();
    println!("{}", run(&cli));
}
