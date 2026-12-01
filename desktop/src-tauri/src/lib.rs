//! Cowdrey One's app shell. The interface is the web app in ../web, bundled into the app. The shell adds what a
//! browser can't do:
//! - Mac (src/mac.rs): install or update every app with one click, and see which are installed.
//! - Android and iPhone (plugins/installer): install APKs through Android's installer, see which apps are
//!   installed, and show App Store pages inside the app.
//! Links (App Store pages, downloads, web apps) open with the system.

mod mac;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let builder = tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_installer::init());
    #[cfg(target_os = "ios")]
    let builder = match store_capture() {
        Some(plugin) => builder.plugin(plugin),
        None => builder,
    };
    builder
        .invoke_handler(tauri::generate_handler![mac::installed_apps, mac::install_app, mac::open_app])
        .run(tauri::generate_context!())
        .expect("Cowdrey One could not start");
}

/// App Store screenshots only. The App Store screenshots workflow (.github/workflows/app-store-screens.yml) launches
/// the app in the iOS Simulator with COWDREY_STORE_SCREEN set to the screen it photographs (discover, app, library,
/// get or share), and the web app opens that screen (web/app.js, "App Store captures"). Nothing sets it when a
/// person opens the app, so then this does nothing.
#[cfg(target_os = "ios")]
fn store_capture<R: tauri::Runtime>() -> Option<tauri::plugin::TauriPlugin<R>> {
    let screen = std::env::var("COWDREY_STORE_SCREEN").ok()?;
    if screen.is_empty() || !screen.chars().all(|c| c.is_ascii_lowercase()) {
        return None;
    }
    Some(
        tauri::plugin::Builder::new("store-capture")
            .js_init_script(format!("window.COWDREY_STORE_SCREEN = '{screen}';"))
            .build(),
    )
}
