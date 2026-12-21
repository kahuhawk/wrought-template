//! Runs every acceptance case under `tests/acceptance/`. See
//! `tests/acceptance/README.md` for how cases are written.
//!
//! This file is the only Rust in the acceptance suite. To add a case, add a file
//! under `tests/acceptance/cmd/`; this runner does not need to change.

#[test]
fn acceptance() {
    let cases = trycmd::TestCases::new();

    // By default the cases run the binary cargo just built. Setting
    // BIN_UNDER_TEST runs them against another copy instead, such as the exact
    // release artifact (spec section 9, step 3).
    if let Some(path) = std::env::var_os("BIN_UNDER_TEST") {
        let path = std::path::absolute(std::path::PathBuf::from(path))
            .expect("BIN_UNDER_TEST must be a usable path");
        cases.register_bin(env!("CARGO_PKG_NAME"), path);
    }

    // Cases for every platform.
    cases.case("tests/acceptance/cmd/*.toml");

    // Platform-specific cases, run only on the matching OS.
    #[cfg(target_os = "linux")]
    cases.case("tests/acceptance/cmd/linux/*.toml");
    #[cfg(windows)]
    cases.case("tests/acceptance/cmd/windows/*.toml");
}
