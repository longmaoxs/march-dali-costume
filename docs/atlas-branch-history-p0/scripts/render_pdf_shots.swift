import Foundation
import PDFKit
import AppKit

// capture_shots.sh 会替换 __OUT_DIR__ 及 PDF 路径（默认为 /tmp/zhoucheng.pdf, /tmp/wase.pdf）
func renderPage(_ path: String, _ keyword: String, _ outPath: String) {
    guard let doc = PDFDocument(url: URL(fileURLWithPath: path)) else { print("ERR open", path); return }
    var target = 0
    for i in 0..<doc.pageCount {
        if let s = doc.page(at: i)?.string, s.contains(keyword) { target = i; break }
    }
    guard let page = doc.page(at: target) else { print("ERR page"); return }
    let bounds = page.bounds(for: .mediaBox)
    let scale: CGFloat = 2.0
    let w = Int(bounds.width * scale), h = Int(bounds.height * scale)
    guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0) else { return }
    guard let ctx = NSGraphicsContext(bitmapImageRep: rep) else { return }
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = ctx
    ctx.cgContext.setFillColor(NSColor.white.cgColor)
    ctx.cgContext.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.cgContext.scaleBy(x: scale, y: scale)
    page.draw(with: .mediaBox, to: ctx.cgContext)
    NSGraphicsContext.restoreGraphicsState()
    if let data = rep.representation(using: .png, properties: [:]) {
        try? data.write(to: URL(fileURLWithPath: outPath))
        print("OK", outPath, "page", target + 1, "of", doc.pageCount, w, h)
    }
}
let out = "__OUT_DIR__"
renderPage("/tmp/zhoucheng.pdf", "德信和", out + "/shot_jin_zhoucheng_pdf.png")
renderPage("/tmp/wase.pdf", "不同年龄有不同的装束", out + "/shot_jin_wase_pdf.png")
