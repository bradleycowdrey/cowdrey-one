//! The Mac App Store version: finds and opens apps with macOS's own calls, which work in the App Sandbox with no extra
//! entitlement. It runs no command-line tool and reads no home folder.

use super::{Found, MacApp};

#[cfg(target_os = "macos")]
mod mac {
    use super::{Found, MacApp};
    use objc2::rc::{autoreleasepool, Retained};
    use objc2_app_kit::{NSWorkspace, NSWorkspaceOpenConfiguration};
    use objc2_foundation::{ns_string, NSDictionary, NSString, NSURL};

    /// Where macOS (Launch Services) knows the app to be, whichever folder that is.
    fn url_of(bundle_id: &str) -> Option<Retained<NSURL>> {
        NSWorkspace::sharedWorkspace().URLForApplicationWithBundleIdentifier(&NSString::from_str(bundle_id))
    }

    /// The app's version, read from its Info.plist each time: NSBundle would keep the old one after an update.
    fn version_of(app: &NSURL) -> Option<String> {
        let plist = app.URLByAppendingPathComponent(ns_string!("Contents/Info.plist"))?;
        // SAFETY: a plain read of a property list; a file that isn't one gives an error, not a dictionary.
        let info: Retained<NSDictionary<NSString>> = unsafe { NSDictionary::dictionaryWithContentsOfURL_error(&plist) }.ok()?;
        let version = info.objectForKey(ns_string!("CFBundleShortVersionString"))?;
        version.downcast::<NSString>().ok().map(|v| v.to_string())
    }

    pub fn find(app: &MacApp) -> Option<Found> {
        autoreleasepool(|_| {
            let url = url_of(&app.bundle_id)?;
            let path = url.path()?.to_string();
            Some(Found {
                version: version_of(&url).unwrap_or_default(),
                app_store: std::path::Path::new(&path).join("Contents/_MASReceipt/receipt").exists(),
                path,
            })
        })
    }

    pub fn open(bundle_id: &str) -> Result<(), String> {
        autoreleasepool(|_| {
            let url = url_of(bundle_id).ok_or("That app isn't on this Mac any more")?;
            NSWorkspace::sharedWorkspace().openApplicationAtURL_configuration_completionHandler(
                &url,
                &NSWorkspaceOpenConfiguration::configuration(),
                None,
            );
            Ok(())
        })
    }
}

#[cfg(target_os = "macos")]
pub use mac::{find, open};

#[cfg(not(target_os = "macos"))]
pub fn find(_app: &MacApp) -> Option<Found> {
    None
}

#[cfg(not(target_os = "macos"))]
pub fn open(_bundle_id: &str) -> Result<(), String> {
    Err("Only in the Mac app".into())
}

#[cfg(all(test, target_os = "macos"))]
mod tests {
    use super::*;

    fn app(bundle_id: &str) -> MacApp {
        MacApp { id: "test".into(), bundle_id: bundle_id.into(), app_name: String::new() }
    }

    #[test]
    fn finds_an_installed_app_and_its_version() {
        let found = find(&app("com.apple.Safari")).expect("Safari is on every Mac");
        assert!(found.path.ends_with("Safari.app"), "{}", found.path);
        assert!(found.version.starts_with(|c: char| c.is_ascii_digit()), "version: {:?}", found.version);
    }

    #[test]
    fn misses_an_app_that_is_not_there() {
        assert!(find(&app("com.bradcowdrey.not-an-app")).is_none());
        assert!(open("com.bradcowdrey.not-an-app").is_err());
    }
}
