// draw-icon.swift: draws the Lodestar Navigator icon with CoreGraphics, so the artwork has no outside source.
// Usage: swift draw-icon.swift <output.png> <pixel size> [flat]
// The optional word "flat" fills the whole square; without it the icon gets macOS margins and round corners.

import AppKit // AppKit supplies NSBitmapImageRep, which writes PNG files, and re-exports CoreGraphics.

let args = CommandLine.arguments // Read the command line: program name, output path, size, optional mode.
guard args.count >= 3, let px = Int(args[2]) else { // Stop unless a path and a whole-number size were given.
  print("usage: draw-icon.swift <output.png> <size> [flat]") // Explain the expected arguments.
  exit(1) // Exit with an error code so build scripts notice.
} // End of the argument check.
let flat = args.count > 3 && args[3] == "flat" // True when the caller wants a full-bleed square.

let rgb = CGColorSpaceCreateDeviceRGB() // Use one RGB colour space for every colour and gradient.
let ctx = CGContext(data: nil, width: px, height: px, bitsPerComponent: 8, bytesPerRow: 0, space: rgb, // Make a square canvas.
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)! // Keep an alpha channel for the transparent margin.
ctx.scaleBy(x: CGFloat(px) / 1024, y: CGFloat(px) / 1024) // Draw in a fixed 1024-unit space whatever the real size is.

/// Builds a colour from a 0xRRGGBB number and an optional opacity.
func color(_ hex: Int, _ alpha: CGFloat = 1) -> CGColor {
  let r = CGFloat((hex >> 16) & 255) / 255 // Take the red byte and scale it to 0...1.
  let g = CGFloat((hex >> 8) & 255) / 255 // Take the green byte and scale it to 0...1.
  let b = CGFloat(hex & 255) / 255 // Take the blue byte and scale it to 0...1.
  return CGColor(colorSpace: rgb, components: [r, g, b, alpha])! // Combine the parts into a colour.
} // End of color.

/// Fills the current clip area with a top-to-bottom gradient between two heights.
func verticalGradient(_ colors: [CGColor], from top: CGFloat, to bottom: CGFloat) {
  let gradient = CGGradient(colorsSpace: rgb, colors: colors as CFArray, locations: nil)! // Space the colours evenly.
  ctx.drawLinearGradient(gradient, start: CGPoint(x: 0, y: top), end: CGPoint(x: 0, y: bottom), // Run it straight down.
                         options: [.drawsBeforeStartLocation, .drawsAfterEndLocation]) // Extend the end colours past both ends.
} // End of verticalGradient.

/// Returns a star path with alternating long and short points.
func star(center c: CGPoint, points: Int, outer: CGFloat, inner: CGFloat, turn: CGFloat = 0) -> CGPath {
  let path = CGMutablePath() // Start with an empty outline.
  for i in 0..<(points * 2) { // Visit every tip and every notch in turn.
    let radius = i % 2 == 0 ? outer : inner // Even steps are tips and odd steps are notches.
    let angle = CGFloat.pi / 2 + turn + CGFloat(i) * .pi / CGFloat(points) // Start at the top and step around the circle.
    let p = CGPoint(x: c.x + cos(angle) * radius, y: c.y + sin(angle) * radius) // Turn the angle and radius into a position.
    if i == 0 { path.move(to: p) } else { path.addLine(to: p) } // Begin at the first point, then connect the rest.
  } // End of the loop over tips and notches.
  path.closeSubpath() // Join the last point to the first.
  return path // Hand the finished outline back.
} // End of star.

let box = flat ? CGRect(x: 0, y: 0, width: 1024, height: 1024) : CGRect(x: 100, y: 100, width: 824, height: 824) // Choose full bleed or the macOS icon grid.
let corner: CGFloat = flat ? 0 : 185 // macOS icons use a corner radius of about 185 units on this grid.
let plate = CGPath(roundedRect: box, cornerWidth: corner, cornerHeight: corner, transform: nil) // Outline of the icon plate.

ctx.saveGState() // Remember the unclipped state for the border drawn at the end.
ctx.addPath(plate) // Select the plate outline.
ctx.clip() // Keep all scenery inside the plate.
verticalGradient([color(0x07122E), color(0x0D3A5C), color(0x1F8A8C)], from: 924, to: 400) // Paint a navy-to-teal night sky.

let specks: [(CGFloat, CGFloat, CGFloat)] = [(210, 800, 7), (300, 690, 5), (770, 830, 6), (840, 700, 8), (180, 610, 5), (700, 860, 4), (330, 860, 5), (850, 560, 5)] // Small stars: x, y, radius.
ctx.setFillColor(color(0xFFFFFF, 0.85)) // Draw the small stars in soft white.
for (x, y, r) in specks { ctx.fillEllipse(in: CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2)) } // Place each small star.

let hub = CGPoint(x: 512, y: 610) // Centre of the guiding star.
let glow = CGGradient(colorsSpace: rgb, colors: [color(0xFFF3C4, 0.75), color(0xFFF3C4, 0)] as CFArray, locations: nil)! // Fade warm light to nothing.
ctx.drawRadialGradient(glow, startCenter: hub, startRadius: 0, endCenter: hub, endRadius: 330, options: []) // Put a halo behind the star.

ctx.saveGState() // Remember the state before clipping to the sea.
ctx.addEllipse(in: CGRect(x: -500, y: -1590, width: 2024, height: 2000)) // A huge circle makes a gently curved horizon.
ctx.clip() // Restrict the next strokes to the sea.
verticalGradient([color(0x0E5A6B), color(0x04142B)], from: 410, to: 100) // Paint the water, darker toward the bottom.
ctx.setFillColor(color(0xFFE9A8, 0.8)) // Use the star's colour for its reflection.
for i in 0..<6 { // Draw six reflection bars.
  let w = 250 - CGFloat(i) * 34 // Make each lower bar narrower.
  let y = 366 - CGFloat(i) * 42 // Step each bar further down the water.
  ctx.fill(CGRect(x: 512 - w / 2, y: y, width: w, height: 13)) // Draw the bar centred under the star.
} // End of the reflection loop.
ctx.restoreGState() // Leave the sea clip.

ctx.setFillColor(color(0x9FD8D4)) // Give the diagonal points a cool tint.
ctx.addPath(star(center: hub, points: 4, outer: 165, inner: 42, turn: .pi / 4)) // Outline the short diagonal points.
ctx.fillPath() // Fill them.
ctx.setFillColor(color(0xFFFFFF)) // Use pure white for the main points.
ctx.addPath(star(center: hub, points: 4, outer: 290, inner: 52)) // Outline the long compass points.
ctx.fillPath() // Fill them.
ctx.setFillColor(color(0xFFD35C)) // Use gold for the centre.
ctx.fillEllipse(in: CGRect(x: hub.x - 30, y: hub.y - 30, width: 60, height: 60)) // Draw the gold centre.
ctx.restoreGState() // Leave the plate clip.

if !flat { // Only the app icon has an edge highlight.
  ctx.addPath(plate) // Select the plate outline again.
  ctx.setStrokeColor(color(0xFFFFFF, 0.22)) // Use faint white.
  ctx.setLineWidth(6) // Keep the line thin.
  ctx.strokePath() // Draw the highlight.
} // End of the edge highlight.

let png = NSBitmapImageRep(cgImage: ctx.makeImage()!).representation(using: .png, properties: [:])! // Encode the canvas as PNG.
try! png.write(to: URL(fileURLWithPath: args[1])) // Save it to the requested path.
