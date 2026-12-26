import Foundation
import Vision
import AppKit

// Minimal Vision OCR: prints recognised lines for each image path given on argv.
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("=== \(path)\n[unreadable]")
        continue
    }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["sv-SE", "en-US"]
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    print("=== \(path)")
    do {
        try handler.perform([req])
        for obs in (req.results ?? []) {
            if let c = obs.topCandidates(1).first { print(c.string) }
        }
    } catch {
        print("[error] \(error)")
    }
}
