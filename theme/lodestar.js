/* lodestar.js: runs in each browser window and powers the animated star, status bar and extra buttons. */
/* It is a plain window script, so it can use Firefox's window globals such as gBrowser. */

"use strict"; // Turn silent mistakes into errors.

var LodestarWindow = { // One object keeps all of our names out of the shared window scope.
  _loading: false, // True while the tab in front is loading.
  _observer: null, // Watches Firefox's own status text for changes.

  /** Connects everything once Firefox has finished building the window. */
  init() {
    this.throbber = document.getElementById("lodestar-throbber"); // Animated star button.
    this.label = document.getElementById("lodestar-status-label"); // Message in the status bar.
    this.fill = document.getElementById("lodestar-progress-fill"); // Moving part of the loading meter.
    this.lock = document.getElementById("lodestar-lock"); // Padlock button.
    this.panel = document.getElementById("statuspanel"); // Firefox's hidden status bubble.
    this.source = document.getElementById("statuspanel-label"); // Text inside that bubble.
    if (!this.throbber || !this.label) { // Some special windows leave these parts out.
      return; // There is nothing to connect in that case.
    } // End of the missing parts check.

    this.throbber.addEventListener("command", () => BrowserCommands.home()); // Clicking the star opens the home page.
    this.lock.addEventListener("command", () => this.showSecurity()); // Clicking the lock explains the connection.
    document.addEventListener("command", this); // Extra buttons can move, so listen on the whole window.

    gBrowser.addProgressListener(this); // Hear about loading in the tab in front.
    gBrowser.tabContainer.addEventListener("TabSelect", this); // Hear about tab changes.
    this._observer = new MutationObserver(() => this.updateText()); // Copy Firefox's status text when it changes.
    this._observer.observe(this.source, { attributes: true, attributeFilter: ["value"] }); // Watch the text itself.
    this._observer.observe(this.panel, { attributes: true, attributeFilter: ["inactive", "hidden"] }); // Watch whether it is showing.
    window.addEventListener("unload", () => this.uninit(), { once: true }); // Clean up with the window.
    this.refresh(); // Show the right state at once.
  }, // End of init.

  /** Disconnects from Firefox so a closed window can be freed. */
  uninit() {
    this._observer.disconnect(); // Stop watching the status text.
    gBrowser?.removeProgressListener(this); // Stop hearing about page loads.
  }, // End of uninit.

  /** Handles tab changes and clicks on the extra toolbar buttons. */
  handleEvent(event) {
    if (event.type == "TabSelect") { // Another tab came to the front.
      this.refresh(); // Show that tab's state.
      return; // Nothing else applies to a tab change.
    } // End of the tab change.
    switch (event.target.id) { // Find out which button was used.
      case "lodestar-search-button": // The Search button.
        document.getElementById("Tools:Search").doCommand(); // Start a search in the address box.
        break; // Done with Search.
      case "lodestar-security-button": // The Security button.
        this.showSecurity(); // Open the security details.
        break; // Done with Security.
    } // End of the button list.
  }, // End of handleEvent.

  /** Opens Firefox's Page Info window on its Security tab. */
  showSecurity() {
    BrowserCommands.pageInfo(null, "securityTab"); // Reuse the real certificate details.
  }, // End of showSecurity.

  /** Reads the state of the tab in front and shows it. */
  refresh() {
    this.setLoading(gBrowser.selectedTab.hasAttribute("busy")); // Firefox marks loading tabs as busy.
    this.updateLock(); // Show the right padlock.
  }, // End of refresh.

  /** Starts or stops the star and resets the meter. */
  setLoading(loading) {
    this._loading = loading; // Remember the state for the status text.
    this.throbber.toggleAttribute("busy", loading); // The stylesheet swaps the picture.
    this.fill.style.width = loading ? "8%" : "0"; // Show a little progress at once, or empty the meter.
    this.updateText(); // Change the message to match.
  }, // End of setLoading.

  /** Shows a link address, Firefox's message, or a default message. */
  updateText() {
    const live = !this.panel.hidden && !this.panel.hasAttribute("inactive"); // True while Firefox has something to say.
    const text = live ? this.source.getAttribute("value") : ""; // Use Firefox's message only while it is current.
    this.label.setAttribute("value", text || (this._loading ? "Contacting host..." : "Document: Done")); // Fall back to the classic wording.
  }, // End of updateText.

  /** Closes the padlock on securely encrypted pages. */
  updateLock() {
    const state = gBrowser.securityUI?.state ?? 0; // Security flags for the page in front.
    const secure = !!(state & Ci.nsIWebProgressListener.STATE_IS_SECURE); // Test the flag for a fully secure page.
    this.lock.toggleAttribute("secure", secure); // The stylesheet swaps the picture.
    this.lock.setAttribute("tooltiptext", secure ? "This connection is encrypted" : "This connection is not encrypted"); // Explain it in words.
  }, // End of updateLock.

  /** Called by Firefox when loading starts or stops. */
  onStateChange(webProgress, request, flags) {
    const wpl = Ci.nsIWebProgressListener; // Short name for the flag constants.
    if (!webProgress.isTopLevel || !(flags & wpl.STATE_IS_NETWORK)) { // Ignore frames and single files.
      return; // Only whole-page loads move the star.
    } // End of the filter.
    if (flags & wpl.STATE_START) { // A page started loading.
      this.setLoading(true); // Start the star.
    } else if (flags & wpl.STATE_STOP) { // The page finished or was stopped.
      this.setLoading(false); // Stop the star.
    } // End of the start and stop cases.
  }, // End of onStateChange.

  /** Called by Firefox as data arrives. */
  onProgressChange(webProgress, request, curSelf, maxSelf, current, total) {
    if (this._loading && total > 0) { // Skip loads of unknown size.
      this.fill.style.width = `${Math.min(100, Math.max(8, (current / total) * 100))}%`; // Keep the meter between 8% and 100%.
    } // End of the size check.
  }, // End of onProgressChange.

  /** Called by Firefox when the connection's security changes. */
  onSecurityChange() {
    this.updateLock(); // Show the right padlock.
  }, // End of onSecurityChange.

  /** Called by Firefox when the address changes. */
  onLocationChange() {
    this.updateLock(); // A new page can have a different padlock.
  }, // End of onLocationChange.

  QueryInterface: ChromeUtils.generateQI(["nsIWebProgressListener", "nsISupportsWeakReference"]), // Declare the interfaces Firefox asks for.
}; // End of LodestarWindow.

window.addEventListener("load", () => delayedStartupPromise.then(() => LodestarWindow.init()), { once: true }); // Wait until Firefox's own startup is finished.
