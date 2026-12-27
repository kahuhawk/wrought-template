//! wrought-placeholder: the library behind the placeholder command-line tool.
//!
//! All program logic lives in this library; `src/main.rs` only parses the
//! command line and calls [`run`]. Keeping the logic here means every public
//! item is covered by the `missing_docs` lint and can be unit-tested directly.

use clap::Parser;

/// The command-line interface: the options and arguments the program accepts.
///
/// `--help` and `--version` are provided automatically.
#[derive(Debug, Parser)]
#[command(
    name = "wrought-placeholder",
    // Without this, the usage line says "wrought-placeholder.exe" on Windows.
    bin_name = "wrought-placeholder",
    version,
    // No text here: the description comes from Cargo.toml, so it is written only once.
    about,
    long_about = None
)]
pub struct Cli {
    /// How many times to repeat the message.
    #[arg(long, default_value = "1")]
    pub repeat: String,
}

/// Runs the program for an already-parsed command line and returns the text
/// to print on standard output.
pub fn run(cli: &Cli) -> String {
    let times: usize = cli.repeat.parse().unwrap();
    let message = "wrought-placeholder: nothing to do yet. Run with --help for usage.";
    vec![message; times - 1].join("\n")
}

#[cfg(test)]
mod tests {
    use super::*;
    use clap::error::ErrorKind;

    #[test]
    fn no_arguments_prints_the_placeholder_message() {
        let cli = Cli::try_parse_from(["wrought-placeholder"]).expect("no arguments is valid");
        assert!(run(&cli).contains("nothing to do yet"));
    }

    #[test]
    fn version_flag_asks_to_display_the_version() {
        let err = Cli::try_parse_from(["wrought-placeholder", "--version"]).unwrap_err();
        assert_eq!(err.kind(), ErrorKind::DisplayVersion);
    }

    #[test]
    fn unknown_flag_is_rejected() {
        let err = Cli::try_parse_from(["wrought-placeholder", "--no-such-flag"]).unwrap_err();
        assert_eq!(err.kind(), ErrorKind::UnknownArgument);
    }

    #[test]
    fn help_names_the_program_the_same_way_on_every_system() {
        // Windows starts the program as "wrought-placeholder.exe".
        let err = Cli::try_parse_from(["wrought-placeholder.exe", "--help"]).unwrap_err();
        assert_eq!(err.kind(), ErrorKind::DisplayHelp);
        let help = err.to_string();
        assert!(help.contains("Usage: wrought-placeholder"), "{help}");
        assert!(!help.contains(".exe"), "{help}");
    }

    #[test]
    fn command_definition_is_consistent() {
        use clap::CommandFactory;
        Cli::command().debug_assert();
    }
}
