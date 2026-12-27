import PencilKit
import SwiftUI
import UIKit

/// Shows a saved drawing.
struct DrawingImage: View {
    let data: Data

    var body: some View {
        if let image = Self.render(data) {
            Image(uiImage: image)
                .resizable()
                .scaledToFit()
                .padding(8)
                .background(Color.white)
                .clipShape(RoundedRectangle(cornerRadius: 12))
                .accessibilityLabel("Drawing")
        }
    }

    private static func render(_ data: Data) -> UIImage? {
        guard let drawing = try? PKDrawing(data: data), !drawing.bounds.isEmpty else { return nil }
        var image: UIImage?
        // Always draw as in light mode, because the background is always white.
        UITraitCollection(userInterfaceStyle: .light).performAsCurrent {
            image = drawing.image(from: drawing.bounds, scale: 2)
        }
        return image
    }
}

/// Full-screen sketchpad.
struct DrawingEditor: View {
    @Binding var data: Data?
    @Environment(\.dismiss) private var dismiss
    @State private var drawing: PKDrawing
    @State private var tool: PKTool = PKInkingTool(.pen, color: .black, width: 4)

    init(data: Binding<Data?>) {
        _data = data
        _drawing = State(initialValue: data.wrappedValue.flatMap { try? PKDrawing(data: $0) } ?? PKDrawing())
    }

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                #if targetEnvironment(macCatalyst)
                MacDrawingTools(tool: $tool)
                #endif
                DrawingCanvas(drawing: $drawing, tool: tool)
                    .ignoresSafeArea(edges: .bottom)
            }
                .navigationTitle("Drawing")
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) {
                        Button("Cancel") { dismiss() }
                    }
                    ToolbarItem(placement: .confirmationAction) {
                        Button("Done") {
                            data = drawing.strokes.isEmpty ? nil : drawing.dataRepresentation()
                            dismiss()
                        }
                    }
                }
        }
    }
}

#if targetEnvironment(macCatalyst)
/// Pens and an eraser for the Mac, which doesn't have Apple's floating tool palette.
private struct MacDrawingTools: View {
    @Binding var tool: PKTool
    @State private var selected = "Black"

    private struct Ink: Identifiable {
        let name: String
        let color: UIColor
        var id: String { name }
    }

    private static let inks = [
        Ink(name: "Black", color: .black), Ink(name: "Red", color: .systemRed),
        Ink(name: "Blue", color: .systemBlue), Ink(name: "Green", color: .systemGreen),
    ]

    var body: some View {
        HStack(spacing: 16) {
            ForEach(Self.inks) { ink in
                button(ink.name, tool: PKInkingTool(.pen, color: ink.color, width: 4)) {
                    Circle().fill(Color(uiColor: ink.color)).frame(width: 24, height: 24)
                }
            }
            button("Highlighter", tool: PKInkingTool(.marker, color: .systemYellow, width: 20)) {
                Image(systemName: "highlighter")
            }
            button("Eraser", tool: PKEraserTool(.vector)) {
                Image(systemName: "eraser")
            }
        }
        .padding(8)
    }

    private func button(_ name: String, tool newTool: PKTool, @ViewBuilder label: () -> some View) -> some View {
        Button {
            selected = name
            tool = newTool
        } label: {
            label()
                .padding(6)
                .background(selected == name ? Color.secondary.opacity(0.3) : .clear, in: Circle())
        }
        .buttonStyle(.plain)
        .help(name)
        .accessibilityLabel(name)
        .accessibilityAddTraits(selected == name ? .isSelected : [])
    }
}
#endif

private struct DrawingCanvas: UIViewRepresentable {
    @Binding var drawing: PKDrawing
    /// Only used on the Mac; elsewhere Apple's tool palette sets the tool.
    let tool: PKTool

    /// Brings up the pen and eraser palette once the canvas is on screen.
    final class Canvas: PKCanvasView {
        #if !targetEnvironment(macCatalyst)
        let toolPicker = PKToolPicker()

        override func didMoveToWindow() {
            super.didMoveToWindow()
            guard window != nil else { return }
            toolPicker.addObserver(self)
            toolPicker.setVisible(true, forFirstResponder: self)
            becomeFirstResponder()
        }
        #endif
    }

    final class Coordinator: NSObject, PKCanvasViewDelegate {
        var drawing: Binding<PKDrawing>
        init(drawing: Binding<PKDrawing>) { self.drawing = drawing }

        func canvasViewDrawingDidChange(_ canvasView: PKCanvasView) {
            drawing.wrappedValue = canvasView.drawing
        }
    }

    func makeCoordinator() -> Coordinator { Coordinator(drawing: $drawing) }

    func makeUIView(context: Context) -> Canvas {
        let canvas = Canvas()
        canvas.drawing = drawing
        canvas.drawingPolicy = .anyInput  // Fingers as well as Apple Pencil.
        canvas.overrideUserInterfaceStyle = .light
        canvas.backgroundColor = .white
        canvas.delegate = context.coordinator
        return canvas
    }

    func updateUIView(_ canvas: Canvas, context: Context) {
        #if targetEnvironment(macCatalyst)
        canvas.tool = tool
        #endif
    }
}
