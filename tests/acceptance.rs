//! Runs the acceptance suite in `tests/acceptance/`. Its `README.md` holds the
//! criteria and explains how to add a test.
//!
//! This runner does not need to change when a test is added: case files go in
//! `tests/acceptance/cmd/`, and tests that need Rust code are registered in
//! `tests/acceptance/integration/mod.rs`.

use std::path::{Path, PathBuf};
use std::process::Command;

#[path = "acceptance/integration/mod.rs"]
mod integration;

/// Where the case files live, relative to the project folder.
const CASES: &str = "tests/acceptance/cmd";

/// Every operating system name Rust knows. A folder inside `CASES` with one of these
/// names holds cases for that system only. The one for the system the tests are running
/// on is `std::env::consts::OS`, so a new system needs no change here.
///
/// Rust offers no such list to programs, so this one comes from its compiler:
/// `rustc --print cfg --target <target>` for every target in `rustc --print target-list`.
const OS_NAMES: [&str; 49] = [
    "aix",
    "amdhsa",
    "android",
    "cuda",
    "cygwin",
    "dragonfly",
    "emscripten",
    "espidf",
    "freebsd",
    "fuchsia",
    "haiku",
    "helenos",
    "hermit",
    "horizon",
    "hurd",
    "illumos",
    "ios",
    "l4re",
    "linux",
    "lynxos178",
    "macos",
    "managarm",
    "motor",
    "netbsd",
    "nto",
    "nuttx",
    "openbsd",
    "ps3",
    "psp",
    "psx",
    "qnx",
    "qurt",
    "redox",
    "rtems",
    "solaris",
    "solid_asp3",
    "teeos",
    "trusty",
    "tvos",
    "uefi",
    "vexos",
    "visionos",
    "vita",
    "vxworks",
    "wasi",
    "watchos",
    "windows",
    "xous",
    "zkvm",
];

/// The program every acceptance test must run.
///
/// Normally this is the binary cargo just built. Setting `BIN_UNDER_TEST` selects
/// another copy instead, such as the exact release artifact (spec section 9, step 3).
pub(crate) fn program_under_test() -> PathBuf {
    match std::env::var_os("BIN_UNDER_TEST") {
        Some(path) => std::path::absolute(path).expect("BIN_UNDER_TEST must be a usable path"),
        None => PathBuf::from(env!(concat!("CARGO_BIN_EXE_", env!("CARGO_PKG_NAME")))),
    }
}

/// Runs every case file.
#[test]
fn acceptance() {
    let cases = trycmd::TestCases::new();
    cases.register_bin(env!("CARGO_PKG_NAME"), program_under_test());

    // Cases for every platform.
    cases.case("tests/acceptance/cmd/*.toml");

    // Cases for the system this is running on.
    cases.case(format!("{CASES}/{}/*.toml", std::env::consts::OS));
}

/// Fails if `cmd/` holds anything the runner would otherwise skip without a word,
/// such as a case with the wrong file type or in the wrong folder.
#[test]
fn every_file_in_cmd_is_used() {
    let cases = Path::new(CASES);
    let mut unused = unused_entries(cases, &OS_NAMES);
    for os in OS_NAMES {
        let folder = cases.join(os);
        if folder.is_dir() {
            unused.extend(unused_entries(&folder, &[]));
        }
    }
    unused.sort();
    assert!(
        unused.is_empty(),
        "the acceptance runner would ignore these: {unused:#?}\n\
         See \"Case files\" in tests/acceptance/README.md for what belongs in cmd/."
    );
}

/// Fails if a Rust test file would never run, because it is not registered in
/// `integration/mod.rs` or is in the wrong folder.
#[test]
fn every_integration_test_is_registered() {
    let integration = Path::new("tests/acceptance/integration");
    let register = integration.join("mod.rs");
    let registered: Vec<PathBuf> = std::fs::read_to_string(&register)
        .expect("cannot read integration/mod.rs")
        .lines()
        .filter_map(|line| line.trim().strip_prefix("mod ")?.strip_suffix(';'))
        .map(|name| integration.join(name).with_extension("rs"))
        .collect();

    let mut never_run = rust_files(Path::new("tests/acceptance"));
    never_run.retain(|file| *file != register && !registered.contains(file));
    never_run.sort();
    assert!(
        never_run.is_empty(),
        "these test files would never run: {never_run:#?}\n\
         Each must be directly in tests/acceptance/integration/ and have its own line in \
         mod.rs there. See \"Integration tests\" in tests/acceptance/README.md."
    );
}

/// Fails if any acceptance test is marked `#[ignore]`, which would turn it off while
/// the suite still passed.
///
/// It asks this compiled test program which of its tests are ignored, instead of
/// searching the source, so it also sees a test ignored on this platform only.
#[test]
fn no_acceptance_test_is_ignored() {
    let output = Command::new(this_test_program())
        .args(["--list", "--ignored", "--format", "terse"])
        .output()
        .expect("cannot start the test program to list its ignored tests");
    assert!(
        output.status.success(),
        "listing the ignored tests failed: {}",
        String::from_utf8_lossy(&output.stderr)
    );

    let listing = String::from_utf8_lossy(&output.stdout);
    let ignored: Vec<&str> = listing
        .lines()
        .filter_map(|line| line.trim().strip_suffix(": test"))
        .collect();
    assert!(
        ignored.is_empty(),
        "these acceptance tests are marked #[ignore], so they would never run: {ignored:#?}\n\
         Remove #[ignore]. An unfinished test must fail; see \"Integration tests\" in \
         tests/acceptance/README.md."
    );
}

/// Fails if any case file is skipped, which trycmd counts as a pass. That happens with
/// `status = "skipped"`, with `bin = "ignore"`, and when `bin.name` is misspelt.
///
/// Instead of searching the files for each of these, it runs the cases again with the
/// program missing, so the program is never started, and reads trycmd's report. A case
/// that really tries to run its program gets a result; a skipped one doesn't.
#[test]
fn no_case_is_skipped() {
    let this_program = this_test_program();
    let output = Command::new(&this_program)
        .args(["--exact", "acceptance", "--nocapture"])
        // Nothing can exist "inside" a file, so this program is always missing.
        .env("BIN_UNDER_TEST", this_program.join("missing"))
        // These would change the case files, or add colour codes to the report.
        .env_remove("TRYCMD")
        .env_remove("CLICOLOR_FORCE")
        .output()
        .expect("cannot start the test program to check for skipped cases");

    // Each line of the report reads "Testing <case file> ... <result>".
    let report = String::from_utf8_lossy(&output.stderr);
    let attempted: Vec<&Path> = report
        .lines()
        .filter_map(|line| line.strip_prefix("Testing ")?.rsplit_once(" ... "))
        .filter(|(_, result)| result.starts_with("ok") || result.starts_with("failed"))
        .map(|(case, _)| Path::new(case))
        .collect();

    let mut skipped = case_files_for_this_platform();
    skipped.retain(|case| !attempted.contains(&case.as_path()));
    skipped.sort();
    assert!(
        skipped.is_empty(),
        "these acceptance cases are skipped, so they check nothing: {skipped:#?}\n\
         Look for status = \"skipped\", bin = \"ignore\" or a misspelt bin.name. See \
         \"Case files\" in tests/acceptance/README.md.\n\
         (If this names every case, trycmd's report may have changed its wording instead.)"
    );
}

/// The compiled program these tests are part of, for running it again with other options.
fn this_test_program() -> PathBuf {
    std::env::current_exe().expect("cannot find the running test program")
}

/// Lists every case file that must run on this platform.
fn case_files_for_this_platform() -> Vec<PathBuf> {
    let cases = Path::new(CASES);
    [cases.to_path_buf(), cases.join(std::env::consts::OS)]
        .iter()
        .filter(|folder| folder.is_dir())
        .flat_map(|folder| {
            std::fs::read_dir(folder)
                .unwrap_or_else(|error| panic!("cannot list {}: {error}", folder.display()))
        })
        .map(|entry| entry.expect("cannot read a folder entry").path())
        .filter(|path| path.extension().is_some_and(|found| found == "toml"))
        .collect()
}

/// Lists every Rust file in `folder` and the folders inside it, except `cmd/`, which
/// `every_file_in_cmd_is_used` checks and where a case may have Rust files as input.
fn rust_files(folder: &Path) -> Vec<PathBuf> {
    let mut found = Vec::new();
    for entry in std::fs::read_dir(folder)
        .unwrap_or_else(|error| panic!("cannot list {}: {error}", folder.display()))
    {
        let path = entry.expect("cannot read a folder entry").path();
        if path.is_dir() {
            if path != Path::new(CASES) {
                found.extend(rust_files(&path));
            }
        } else if path
            .extension()
            .is_some_and(|extension| extension.eq_ignore_ascii_case("rs"))
        {
            found.push(path);
        }
    }
    found
}

/// Lists what is in `folder` that is not a case, a file or folder belonging to a
/// case, or one of the `allowed_folders`.
fn unused_entries(folder: &Path, allowed_folders: &[&str]) -> Vec<PathBuf> {
    let has_extension = |path: &Path, allowed: &[&str]| {
        path.extension()
            .is_some_and(|found| allowed.iter().any(|wanted| found == *wanted))
    };
    let is_used = |path: &Path| {
        if path.is_dir() {
            let is_allowed = path
                .file_name()
                .is_some_and(|name| allowed_folders.iter().any(|allowed| name == *allowed));
            is_allowed
                || (has_extension(path, &["in", "out"]) && path.with_extension("toml").is_file())
        } else {
            has_extension(path, &["toml"])
                || (has_extension(path, &["stdin", "stdout", "stderr"])
                    && path.with_extension("toml").is_file())
        }
    };
    std::fs::read_dir(folder)
        .unwrap_or_else(|error| panic!("cannot list {}: {error}", folder.display()))
        .map(|entry| entry.expect("cannot read a folder entry").path())
        .filter(|path| !is_used(path))
        .collect()
}
