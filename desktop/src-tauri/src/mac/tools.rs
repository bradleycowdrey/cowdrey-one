//! The Mac app from GitHub (.dmg): finds and opens apps with macOS's command-line tools. The Mac App Store version uses
//! native.rs instead.

use super::{Found, MacApp};
use std::path::{Path, PathBuf};
use std::process::Command;

fn app_dirs() -> Vec<PathBuf> {
    let mut dirs = vec![PathBuf::from("/Applications")];
    if let Some(home) = std::env::var_os("HOME") {
        dirs.push(PathBuf::from(home).join("Applications"));
    }
    dirs
}

pub fn plist(app: &Path, key: &str) -> Option<String> {
    let out = Command::new("/usr/bin/plutil")
        .args(["-extract", key, "raw", "-o", "-"])
        .arg(app.join("Contents/Info.plist"))
        .output()
        .ok()?;
    if !out.status.success() {
        return None;
    }
    let v = String::from_utf8_lossy(&out.stdout).trim().to_string();
    (!v.is_empty()).then_some(v)
}

pub fn found_at(path: &Path) -> Found {
    Found {
        version: plist(path, "CFBundleShortVersionString").unwrap_or_default(),
        app_store: path.join("Contents/_MASReceipt/receipt").exists(),
        path: path.display().to_string(),
    }
}

fn path_of(app: &MacApp) -> Option<PathBuf> {
    app_dirs()
        .into_iter()
        .map(|d| d.join(&app.app_name))
        .find(|p| p.exists() && plist(p, "CFBundleIdentifier").as_deref() == Some(app.bundle_id.as_str()))
}

pub fn find(app: &MacApp) -> Option<Found> {
    path_of(app).map(|p| found_at(&p))
}

pub fn open(bundle_id: &str) -> Result<(), String> {
    run("/usr/bin/open", os!["-b", bundle_id]).map(|_| ())
}

pub fn run(program: &str, args: &[&std::ffi::OsStr]) -> Result<std::process::Output, String> {
    let out = Command::new(program).args(args).output().map_err(|e| format!("{program}: {e}"))?;
    if out.status.success() {
        Ok(out)
    } else {
        let err = String::from_utf8_lossy(&out.stderr).trim().to_string();
        Err(if err.is_empty() { format!("{program} failed") } else { err })
    }
}
