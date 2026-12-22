#!/usr/bin/env python3
"""prepare.py: turns an unpacked Firefox source folder into Lodestar Navigator source.

Usage: python3 scripts/prepare.py <firefox source folder>
It is safe to run again: edits that are already in place are left alone.
"""

import pathlib  # Handles file paths.
import re  # Finds text by pattern.
import shutil  # Copies files and folders.
import subprocess  # Runs Apple's image tools.
import sys  # Reads the command line and reports errors.
import tempfile  # Makes scratch folders that clean themselves up.

ROOT = pathlib.Path(__file__).resolve().parent.parent  # Top folder of this project.
NAME = "Lodestar Navigator"  # Full product name.
SITE = "https://lodestar-navigator.pages.dev"  # Project website, used for links inside the browser.


def run(*command):
    """Runs a command quietly and stops if it fails."""
    subprocess.run([str(part) for part in command], check=True, stdout=subprocess.DEVNULL)  # Hide normal output, keep errors.


def edit(path, old, new):
    """Replaces one exact piece of text, and stops if the source is not what we expect."""
    text = path.read_text(encoding="utf-8")  # Load the file.
    done = text.count(new) == 1 and (old in new or old not in text)  # True if an earlier run made this edit.
    if done:  # Nothing is left to change.
        return  # Leave the file alone.
    if text.count(old) != 1:  # The text is missing or appears more than once.
        sys.exit(f"error: expected one match in {path} for: {old[:80]!r}")  # Stop rather than guess.
    path.write_text(text.replace(old, new), encoding="utf-8")  # Save the changed file.


def make_icons(brand):
    """Draws every icon that the Mac build uses."""
    with tempfile.TemporaryDirectory() as folder:  # Work in a scratch folder.
        tmp = pathlib.Path(folder)  # Use a path object for joining names.
        tool = tmp / "draw-icon"  # Where the compiled drawing tool goes.
        run("swiftc", "-O", ROOT / "tools/draw-icon.swift", "-o", tool)  # Compile the tool once, then reuse it.

        iconset = tmp / "icon.iconset"  # Folder layout that iconutil expects.
        iconset.mkdir()  # Create that folder.
        catalog = tmp / "Assets.xcassets/AppIcon.appiconset"  # Folder layout that actool expects.
        catalog.mkdir(parents=True)  # Create that folder too.
        entries = []  # Collects the asset catalog's list of pictures.
        for size in (16, 32, 128, 256, 512):  # Point sizes that macOS asks for.
            for scale in (1, 2):  # Normal and Retina versions.
                file = f"icon_{size}x{size}{'@2x' if scale == 2 else ''}.png"  # Name set by Apple's convention.
                run(tool, iconset / file, size * scale)  # Draw the picture.
                shutil.copy(iconset / file, catalog / file)  # Reuse it in the asset catalog.
                entries.append(f'{{"idiom":"mac","size":"{size}x{size}","scale":"{scale}x","filename":"{file}"}}')  # Describe it.
        (catalog / "Contents.json").write_text('{"images":[' + ",".join(entries) + '],"info":{"version":1,"author":"xcode"}}')  # Write the list.
        for target in ("firefox.icns", "document.icns", "disk.icns"):  # File names are fixed by Mozilla's build system.
            run("iconutil", "-c", "icns", iconset, "-o", brand / target)  # Pack the pictures into one icon file.
        run("xcrun", "actool", tmp / "Assets.xcassets", "--compile", brand, "--platform", "macosx",  # Build Assets.car, used by newer macOS.
            "--minimum-deployment-target", "10.15", "--app-icon", "AppIcon",  # Match Firefox's oldest supported macOS.
            "--output-partial-info-plist", tmp / "partial.plist")  # Required by actool but not needed afterwards.
        (brand / "AppIcon.icns").unlink(missing_ok=True)  # Remove the duplicate icon that actool leaves behind.

        for size in (16, 22, 24, 32, 48, 64, 128, 256):  # Sizes used inside the browser.
            run(tool, brand / f"default{size}.png", size)  # Draw each one.
        for file, size in (("about-logo.png", 192), ("about-logo@2x.png", 384), ("about-logo-private.png", 192),  # Logos on built-in pages.
                           ("about-logo-private@2x.png", 384), ("about.png", 300)):  # Private browsing and older dialogs.
            run(tool, brand / "content" / file, size)  # Draw each one.
        run("sips", "-s", "format", "ico", brand / "default256.png", "--out", brand / "document.ico")  # Page icon for documents.


def make_branding(source):
    """Creates the Lodestar branding folder from Mozilla's unbranded template."""
    brand = source / "browser/branding/lodestar"  # New branding folder.
    if brand.exists():  # Left over from an earlier run.
        shutil.rmtree(brand)  # Remove it, since it is always generated.
    shutil.copytree(source / "browser/branding/unofficial", brand)  # Start from the build files Mozilla provides.
    for file in ("configure.sh", "locales/en-US/brand.ftl", "locales/en-US/brand.properties"):  # Files that hold names.
        shutil.copy(ROOT / "branding" / file, brand / file)  # Replace them with ours.
    for file in ("about-logo.svg", "about-wordmark.svg", "firefox-wordmark.svg", "document_pdf.svg", "aboutDialog.css"):  # Artwork and About window style.
        shutil.copy(ROOT / "branding/content" / file, brand / "content" / file)  # Replace them with ours.
    shutil.copy(ROOT / "theme/default-prefs.js", brand / "pref/firefox-branding.js")  # Install our default preferences.
    make_icons(brand)  # Replace every picture.


def install_theme(source):
    """Copies the theme into Firefox and lists its files for packaging."""
    skin = source / "browser/themes/shared/lodestar"  # Folder for styles and pictures.
    skin.mkdir(exist_ok=True)  # Create it if needed.
    files = [ROOT / "theme/lodestar.css", ROOT / "theme/start.css", *sorted((ROOT / "theme/icons").glob("*.svg"))]  # Everything the theme needs.
    for file in files:  # Go through them one by one.
        shutil.copy(file, skin / file.name)  # Copy the file.
    for file in ("lodestar.js", "start.html"):  # Files that count as content rather than style.
        shutil.copy(ROOT / "theme" / file, source / "browser/base/content" / ("lodestar-" + file if file == "start.html" else file))  # Copy them beside Firefox's own.

    marker = "  skin/classic/browser/aboutFrameCrashed.css                   (../shared/aboutFrameCrashed.css)\n"  # First entry in the style list.
    lines = "".join(f"  skin/classic/browser/lodestar/{f.name} (../shared/lodestar/{f.name})\n" for f in files)  # One entry for each file.
    edit(source / "browser/themes/shared/jar.inc.mn", marker, lines + marker)  # Add our entries above it.
    marker = "        content/browser/aboutDialog.js                (content/aboutDialog.js)\n"  # An entry in the content list.
    lines = ("        content/browser/lodestar.js                   (content/lodestar.js)\n"  # The window script.
             "        content/browser/lodestar-start.html           (content/lodestar-start.html)\n")  # The start page.
    edit(source / "browser/base/jar.mn", marker, lines + marker)  # Add our entries above it.


def patch_window(source):
    """Adds the retro parts to the browser window."""
    base = source / "browser/base/content"  # Folder with the window's markup.
    edit(base / "browser.xhtml", '  <link rel="localization" href="branding/brand.ftl"/>\n',  # First translation link, just after the styles.
         '  <link rel="stylesheet" href="chrome://browser/skin/lodestar/lodestar.css" />\n\n  <link rel="localization" href="branding/brand.ftl"/>\n')  # Load our styles last.
    edit(base / "browser.xhtml", '  <script src="chrome://browser/content/browser-main.js"></script>\n',  # Firefox's main script.
         '  <script src="chrome://browser/content/browser-main.js"></script>\n  <script src="chrome://browser/content/lodestar.js"></script>\n')  # Load ours after it.
    edit(base / "browser.xhtml", "#include browser-box.inc.xhtml\n",  # The page area.
         "#include browser-box.inc.xhtml\n\n" + (ROOT / "theme/status-bar.inc.xhtml").read_text())  # Put the status bar below it.

    toolbox = base / "navigator-toolbox.inc.xhtml"  # Toolbar markup.
    parts = (ROOT / "theme/toolbar-parts.inc.xhtml").read_text().split("<!-- SPLIT -->\n")  # Our three pieces of toolbar markup.
    anchor = '      <toolbaritem id="urlbar-container"\n'  # Start of the address box.
    edit(toolbox, anchor, parts[0] + anchor)  # Put the row break and label before it.
    anchor = '    <toolbarbutton id="home-button" class="toolbarbutton-1 chromeclass-toolbar-additional"\n'  # First optional button.
    edit(toolbox, anchor, parts[1] + anchor)  # Offer the Search and Security buttons beside it.
    view = """        <toolbarbutton id="firefox-view-button"
                       class="toolbarbutton-1 chromeclass-toolbar-additional"
                       data-l10n-id="toolbar-button-firefox-view-2"
                       role="button"
                       aria-pressed="false"
                       cui-areatype="toolbar"
                       removable="true"/>
"""  # Firefox View button, exactly as it appears in the tab strip.
    text = toolbox.read_text(encoding="utf-8")  # Load the toolbar markup.
    if text.count(view) != 1:  # It must appear exactly once, wherever it is.
        sys.exit("error: the Firefox View button was not found")  # Stop rather than guess.
    text = text.replace(view, "").replace(anchor, view + anchor)  # Move it beside the other optional buttons.
    toolbox.write_text(text, encoding="utf-8")  # Save before the next step.
    if 'id="lodestar-throbber"' not in text:  # The star has not been added yet.
        start = text.index('<toolbar id="nav-bar"')  # Find the main toolbar.
        end = text.index("  </toolbar>", start)  # Find where it ends.
        toolbox.write_text(text[:end] + parts[2] + text[end:], encoding="utf-8")  # Add the star as its last item.

    widgets = source / "browser/components/customizableui/CustomizableUI.sys.mjs"  # Default button order.
    edit(widgets, '''      Services.policies.isAllowed("removeHomeButtonByDefault")
        ? null
        : "home-button",
      "spring",
      "vertical-spacer",
      "urlbar-container",
      "spring",
      "downloads-button",
''', '''      "home-button",
      "lodestar-search-button",
      "print-button",
      "lodestar-security-button",
      "bookmarks-menu-button",
      "downloads-button",
      "vertical-spacer",
      "urlbar-container",
''')  # Use the classic order: Home, Search, Print, Security, then Bookmarks and Downloads.
    edit(widgets, '      lazy.ippEnabled ? "ipprotection-button" : null,\n      "fxa-toolbar-menu-button",\n',  # Last buttons in Firefox's order.
         '      lazy.ippEnabled ? "ipprotection-button" : null,\n')  # Leave the account button out by default.
    edit(widgets, '        defaultPlacements: [\n          "firefox-view-button",\n          "tabbrowser-tabs",',  # Start of the tab strip.
         '        defaultPlacements: [\n          "tabbrowser-tabs",')  # Leave the Firefox View button out by default.
    edit(widgets, '          style.display == "none" ||\n          win.XULPopupElement.isInstance(child) ||',  # Items Firefox leaves out when measuring.
         '          style.display == "none" ||\n          parseInt(style.order) >= 10 ||\n          win.XULPopupElement.isInstance(child) ||')  # Items ordered 10 or later sit on the second row, so they take no width from the buttons.


def patch_about(source):
    """Registers about:lodestar, the built-in start page."""
    folder = source / "browser/components/about"  # Code that serves about: pages.
    entry = '''    {"lodestar", "chrome://browser/content/lodestar-start.html",
     nsIAboutModule::URI_SAFE_FOR_UNTRUSTED_CONTENT |
         nsIAboutModule::URI_MUST_LOAD_IN_CHILD},
'''  # Run it as an ordinary web page with no scripts and no special rights.
    anchor = '    {"logins", "chrome://browser/content/aboutlogins/aboutLogins.html",\n'  # Neighbouring entry.
    edit(folder / "AboutRedirector.cpp", anchor, entry + anchor)  # Add the address.
    edit(folder / "components.conf", "    'logins',\n", "    'lodestar',\n    'logins',\n")  # Add the name to the list of pages.


def patch_identity(source):
    """Makes the build identify itself as Lodestar while staying compatible with websites."""
    edit(source / "browser/moz.configure", 'imply_option("MOZ_APP_VENDOR", "Mozilla")\n',  # Who makes the browser.
         'imply_option("MOZ_APP_VENDOR", "Lodestar")\nimply_option("MOZ_APP_UA_NAME", "Firefox")\n')  # Websites still see Firefox, whose engine this is.
    about = source / "browser/base/content/aboutDialog.xhtml"  # The About window.
    for item in ('id="communityDesc"', 'id="contributeDesc"'):  # Lines that say Mozilla makes this browser.
        edit(about, f'<description class="text-blurb" {item}', f'<description hidden="true" class="text-blurb" {item}')  # Hide them.
    text = about.read_text(encoding="utf-8")  # Load the About window.
    text = re.sub(r'href="https://www\.mozilla\.org/about/legal/terms/firefox/"', f'href="{SITE}/#terms"', text)  # Mozilla's terms cover only its own builds.
    text = re.sub(r'href="https://www\.mozilla\.org/privacy/firefox/[^"]*"', f'href="{SITE}/#privacy"', text)  # Link to our privacy notes.
    about.write_text(text, encoding="utf-8")  # Save the About window.
    shutil.copy(ROOT / "theme/default-bookmarks.html", source / "browser/base/content/default-bookmarks.html")  # Replace Mozilla's starting bookmarks.
    entry = "       content/browser/default-bookmarks.html        (content/default-bookmarks.html)"  # Its line in the packing list.
    edit(source / "browser/base/jar.mn", "*" + entry, " " + entry)  # Drop the star, since our file is plain HTML with no build directives.


def main():
    """Checks the arguments and runs every step."""
    if len(sys.argv) != 2:  # One argument is needed.
        sys.exit(__doc__)  # Show the instructions.
    source = pathlib.Path(sys.argv[1]).resolve()  # Firefox source folder.
    if not (source / "browser/branding/unofficial").is_dir():  # Check that it really is Firefox source.
        sys.exit(f"error: {source} is not a Firefox source folder")  # Stop before changing anything.
    make_branding(source)  # Names, icons and preferences.
    install_theme(source)  # Styles, pictures and scripts.
    patch_window(source)  # Toolbar, star and status bar.
    patch_about(source)  # Start page address.
    patch_identity(source)  # Vendor, bundle ID and links.
    print(f"{NAME} source is ready in {source}")  # Report success.


if __name__ == "__main__":  # Run only when started as a program.
    main()  # Begin.
