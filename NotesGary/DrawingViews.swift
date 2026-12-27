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

    init(data: Binding<Data?>) {
        _data = data
        _drawing = State(initialValue: data.wrappedValue.flatMap { try? PKDrawing(data: $0) } ?? PKDrawing())
    }

    var body: some View {
        NavigationStack {
            DrawingCanvas(drawing: $drawing)
                .ignoresSafeArea(edges: .bottom)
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

private struct DrawingCanvas: UIViewRepresentable {
    @Binding var drawing: PKDrawing

    /// Brings up the pen and eraser palette once the canvas is on screen.
    final class Canvas: PKCanvasView {
        let toolPicker = PKToolPicker()

        override func didMoveToWindow() {
            super.didMoveToWindow()
            guard window != nil else { return }
            toolPicker.addObserver(self)
            toolPicker.setVisible(true, forFirstResponder: self)
            becomeFirstResponder()
        }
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

    func updateUIView(_ canvas: Canvas, context: Context) {}
}
