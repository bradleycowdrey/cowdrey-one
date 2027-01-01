//! Cowdrey One's Mac side: finds which of Bradley Cowdrey's apps are installed, and opens one.
//!
//! The Mac app from GitHub (.dmg) also installs or updates an app with a single click (mac/install.rs). The Mac App
//! Store version is built with the `appstore` feature, which leaves that out entirely: an app from the Mac App Store
//! may not download or install other apps (App Review guidelines 2.4.5 and 2.5.2), so it sends people to each
//! app's Mac App Store page, or its web version, instead. That version runs in the App Sandbox, so it finds and opens
//! apps with macOS's own calls (mac/native.rs), not command-line tools.
//!
//! It compiles on every desktop system (so it can be checked anywhere) but only does anything on macOS.

use serde::{Deserialize, Serialize};
use std::collections::HashMap;

/// Arguments for a command-line tool (tools.rs, install.rs).
#[cfg(not(feature = "appstore"))]
macro_rules! os {
    ($($a:expr),* $(,)?) => { &[$(std::ffi::OsStr::new($a)),*] };
}

#[cfg(not(feature = "appstore"))]
mod tools;
#[cfg(not(feature = "appstore"))]
use tools as system;

#[cfg(feature = "appstore")]
mod native;
#[cfg(feature = "appstore")]
use native as system;

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct MacApp {
    id: String,
    bundle_id: String,
    /// Its name in Applications. The Mac App Store version looks apps up by bundle ID alone.
    #[cfg_attr(feature = "appstore", allow(dead_code))]
    app_name: String,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Found {
    version: String,
    /// Installed from the Mac App Store, which keeps it up to date.
    app_store: bool,
    path: String,
}

/// Which of these apps are installed, with their versions.
#[tauri::command]
pub async fn installed_apps(apps: Vec<MacApp>) -> Result<HashMap<String, Found>, String> {
    if !cfg!(target_os = "macos") {
        return Ok(HashMap::new());
    }
    tauri::async_runtime::spawn_blocking(move || {
        apps.iter().filter_map(|a| system::find(a).map(|found| (a.id.clone(), found))).collect()
    })
    .await
    .map_err(|e| e.to_string())
}

// Installing from a .dmg: only in the Mac app from GitHub, never in the Mac App Store version.
#[cfg(not(feature = "appstore"))]
pub mod install;

/// Opens an app that's installed.
#[tauri::command]
pub async fn open_app(bundle_id: String) -> Result<(), String> {
    if !cfg!(target_os = "macos") {
        return Err("Only in the Mac app".into());
    }
    if !bundle_id.starts_with("com.bradcowdrey.") {
        return Err("That isn't one of Bradley Cowdrey's apps".into());
    }
    system::open(&bundle_id)
}
