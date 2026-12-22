/* default-prefs.js: Lodestar's starting preferences. People can change all of these in about:config. */

// Start page and new tabs.
pref("browser.startup.homepage", "about:lodestar"); // Open the built-in start page.
pref("browser.newtabpage.enabled", false); // Keep new tabs blank.
pref("startup.homepage_override_url", ""); // Show no web page after an update.
pref("startup.homepage_welcome_url", ""); // Show no web page on first run.
pref("startup.homepage_welcome_url.additional", ""); // Show no second web page on first run.
pref("browser.aboutwelcome.enabled", false); // Skip Firefox's welcome tour.
pref("browser.preonboarding.enabled", false); // Skip Firefox's terms window, which covers Mozilla's own builds.
pref("termsofuse.bypassNotification", true); // Skip the second form of that notice.
pref("browser.startup.upgradeDialog.enabled", false); // Skip Firefox's upgrade window.

// Window layout.
pref("browser.tabs.inTitlebar", 0); // Use a normal macOS title bar above the toolbars.
pref("browser.toolbars.bookmarks.visibility", "always"); // Show the personal toolbar.
pref("browser.nova.enabled", false); // Keep the interface that the retro theme was made for.
pref("sidebar.revamp", false); // Leave the modern sidebar launcher off.
pref("sidebar.verticalTabs", false); // Keep tabs in a row.
pref("browser.theme.toolbar-theme", 1); // Always use light toolbars.
pref("browser.theme.content-theme", 2); // Let websites follow the macOS setting.

// Data sharing with Mozilla.
pref("datareporting.healthreport.uploadEnabled", false); // Send no usage reports.
pref("datareporting.policy.dataSubmissionEnabled", false); // Turn off data submission completely.
pref("datareporting.usage.uploadEnabled", false); // Send no daily usage ping.
pref("toolkit.telemetry.unified", false); // Turn off the telemetry system.
pref("app.normandy.enabled", false); // Refuse remote setting changes.
pref("app.shield.optoutstudies.enabled", false); // Join no studies.
pref("nimbus.rollouts.enabled", false); // Refuse remote feature rollouts.

// Promotions and AI features.
pref("browser.newtabpage.activity-stream.showSponsored", false); // Show no sponsored stories.
pref("browser.newtabpage.activity-stream.showSponsoredTopSites", false); // Show no sponsored shortcuts.
pref("browser.urlbar.suggest.quicksuggest.sponsored", false); // Show no sponsored address suggestions.
pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.addons", false); // Show no add-on promotions.
pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.features", false); // Show no feature promotions.
pref("browser.ml.enable", false); // Turn off local AI models.
pref("browser.ml.chat.enabled", false); // Turn off the AI chat sidebar.

// Updates and support.
pref("app.update.url.manual", "https://lodestar-navigator.pages.dev/#download"); // Where people get new versions.
pref("app.update.url.details", "https://lodestar-navigator.pages.dev/#download"); // Where people read what changed.
pref("app.releaseNotesURL", "https://lodestar-navigator.pages.dev/#download"); // Release notes link.
pref("app.releaseNotesURL.aboutDialog", "https://lodestar-navigator.pages.dev/#download"); // Release notes link in the About window.
pref("browser.shell.checkDefaultBrowser", false); // Never ask to become the default browser.

// Developer safety.
pref("devtools.selfxss.count", 0); // Keep the warning before pasting code into the console.
