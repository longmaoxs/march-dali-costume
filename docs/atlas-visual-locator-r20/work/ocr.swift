import Foundation
import Vision
import AppKit

let args = CommandLine.arguments
guard args.count > 1 else { print("usage: ocr <image>"); exit(1) }
let url = URL(fileURLWithPath: args[1])
guard let img = NSImage(contentsOf: url), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    FileHandle.standardError.write("cannot load\n".data(using: .utf8)!); exit(2)
}
let w = cg.width, h = cg.height
let req = VNRecognizeTextRequest()
req.recognitionLevel = .accurate
req.recognitionLanguages = ["zh-Hans","en-US"]
req.usesLanguageCorrection = true
req.minimumTextHeight = 0.008
let handler = VNImageRequestHandler(cgImage: cg, options: [:])
try? handler.perform([req])
print("IMAGE\t\(w)\t\(h)")
if let obs = req.results {
  for o in obs {
    guard let c = o.topCandidates(1).first else { continue }
    let b = o.boundingBox
    let x = Int(b.minX * CGFloat(w)), y = Int((1 - b.maxY) * CGFloat(h))
    let bw = Int(b.width * CGFloat(w)), bh = Int(b.height * CGFloat(h))
    let conf = String(format:"%.2f", c.confidence)
    print("BOX\t\(x)\t\(y)\t\(bw)\t\(bh)\t\(conf)\t\(c.string)")
  }
}
