// Renders the app icon (ichthys fish, matching the menu bar's `fish.fill`) to a 1024px PNG.
// Usage: swift scripts/build/make_icon.swift <out.png>   (see `make icon`)
import AppKit

let size: CGFloat = 1024
let out = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "AppIcon.png"

let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(size), pixelsHigh: Int(size),
                           bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                           colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)

// macOS icon grid: 824px tile centered in 1024, ~22% corner radius.
let tile = NSRect(x: 100, y: 100, width: 824, height: 824)
let shape = NSBezierPath(roundedRect: tile, xRadius: 185, yRadius: 185)

let drop = NSShadow()
drop.shadowColor = NSColor.black.withAlphaComponent(0.35)
drop.shadowBlurRadius = 24
drop.shadowOffset = NSSize(width: 0, height: -10)
NSGraphicsContext.saveGraphicsState()
drop.set()
NSColor.black.setFill()
shape.fill()
NSGraphicsContext.restoreGraphicsState()

NSGradient(starting: NSColor(srgbRed: 0.05, green: 0.15, blue: 0.40, alpha: 1),   // deep blue
           ending: NSColor(srgbRed: 0.05, green: 0.60, blue: 0.65, alpha: 1))!    // teal
    .draw(in: shape, angle: -90)

let config = NSImage.SymbolConfiguration(pointSize: 420, weight: .regular)
    .applying(.init(paletteColors: [.white]))
let fish = NSImage(systemSymbolName: "fish.fill", accessibilityDescription: nil)!
    .withSymbolConfiguration(config)!
let w: CGFloat = 470, h = w * fish.size.height / fish.size.width
let glow = NSShadow()
glow.shadowColor = NSColor.black.withAlphaComponent(0.3)
glow.shadowBlurRadius = 18
glow.shadowOffset = NSSize(width: 0, height: -8)
glow.set()
fish.draw(in: NSRect(x: (size - w) / 2, y: (size - h) / 2, width: w, height: h))

NSGraphicsContext.current = nil
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out))
