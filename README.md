# Lodestar Navigator

A web browser for macOS with the look of the mid-1990s Web and a modern engine. It is a fork of Mozilla's open source Firefox code (153.9 ESR), with separate native versions for Intel and Apple silicon Macs.

**Website:** https://lodestar-navigator.pages.dev

![Lodestar Navigator window](site/screenshot.png)

## Download

Get the app from the [releases page](../../releases):

| Your Mac | File |
| --- | --- |
| Apple silicon (M1 or later) | `Lodestar-Navigator-<version>-arm64.zip` |
| Intel | `Lodestar-Navigator-<version>-x86_64.zip` |

It needs macOS 10.15 or later. Unzip the file and move **Lodestar Navigator** to Applications.

The app isn't registered with Apple, so macOS blocks it the first time. If you trust this project, open it once, then go to **System Settings > Privacy & Security** and choose **Open Anyway**.

## Known limits

- **No automatic updates.** Browsers need regular security fixes, so check the releases page for new versions.
- **No warnings about dangerous sites.** Google's Safe Browsing list needs an API key that these builds don't have.
- **Some paid video services may not play**, because they only accept approved browsers.

Please don't use this as your only browser for banking or other sensitive sites.

## Privacy

This project has no servers and collects nothing. Firefox's telemetry, studies, sponsored content and AI features are off by default (see [`theme/default-prefs.js`](theme/default-prefs.js)). As in Firefox, the browser still contacts Mozilla for things like add-ons and security lists.

## How it works

This repository holds only what Lodestar adds to Firefox. The build script downloads Mozilla's source, checks it against Mozilla's checksum, applies the changes and compiles it.

| Path | What it does |
| --- | --- |
| `VERSION` | Lodestar's version and the Firefox version it uses |
| `scripts/build.sh` | Downloads, prepares and builds one version |
| `scripts/prepare.py` | Applies names, icons and window changes to the Firefox source |
| `scripts/package.sh` | Signs the finished app and makes the release zip |
| `scripts/check-comments.py` | Fails if any line of code has no comment |
| `mozconfigs/` | Build settings for each kind of Mac |
| `theme/` | Toolbar look, icons, status bar, start page and default settings |
| `branding/` | Product names and logos |
| `tools/draw-icon.swift` | Draws the app icon |
| `site/` | The website |

Every line of code this project adds has a comment. The Firefox source keeps Mozilla's own comments.

## Build it yourself

You need a Mac with Xcode, [Rust](https://rustup.rs) and about 40 GB of free space. Use a work folder whose path has no spaces.

```bash
scripts/build.sh arm64 ~/lodestar-build
```

Use `x86_64` instead of `arm64` for Intel. Either kind of Mac can build both versions. The app and its zip file appear in `dist/`.

## License

Lodestar Navigator is available under the [Mozilla Public License 2.0](LICENSE), the same license as Firefox.

This is an independent project. It is not made or endorsed by Mozilla or Netscape. Firefox is a trademark of the Mozilla Foundation.
