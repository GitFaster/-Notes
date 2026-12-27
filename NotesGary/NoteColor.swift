import SwiftUI
import UIKit

struct NoteColor: Identifiable, Hashable {
    let name: String
    let hex: String
    var id: String { hex }

    static let standard = NoteColor(name: "Yellow", hex: "#FFD60A")
    static let pink = NoteColor(name: "Pink", hex: "#FF375F")
    static let all = [
        standard,
        NoteColor(name: "Orange", hex: "#FF9F0A"),
        pink,
        NoteColor(name: "Blue", hex: "#0A84FF"),
        NoteColor(name: "Green", hex: "#30D158"),
        NoteColor(name: "Purple", hex: "#BF5AF2"),
    ]
}

extension Color {
    init(hex: String) {
        let digits = hex.trimmingCharacters(in: CharacterSet(charactersIn: "# \n"))
        guard digits.count == 6, let value = UInt32(digits, radix: 16) else {
            self = .yellow
            return
        }
        self.init(red: Double(value >> 16 & 0xFF) / 255,
                  green: Double(value >> 8 & 0xFF) / 255,
                  blue: Double(value & 0xFF) / 255)
    }

    /// Black or white, whichever is readable on this colour.
    var readableText: Color {
        var r: CGFloat = 0, g: CGFloat = 0, b: CGFloat = 0, a: CGFloat = 0
        UIColor(self).getRed(&r, green: &g, blue: &b, alpha: &a)
        return 0.299 * r + 0.587 * g + 0.114 * b > 0.5 ? .black : .white
    }
}
