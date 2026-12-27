import SwiftUI
import UIKit

/// Reading one note.
struct NoteDetailView: View {
    let noteID: String
    @EnvironmentObject private var store: NotesStore
    @Environment(\.dismiss) private var dismiss
    @State private var isEditing = false
    @State private var noteToDelete: Note?
    @State private var justCopied = false

    var body: some View {
        if let note = store.library.note(noteID) {
            content(note)
        } else {
            ContentUnavailableView("This note was deleted", systemImage: "trash")
        }
    }

    private func content(_ note: Note) -> some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 12) {
                Text(note.displayTitle)
                    .font(.largeTitle.bold())
                HStack {
                    if !note.folder.isEmpty { Label(note.folder, systemImage: "folder") }
                    Text("Edited \(note.lastModified.formatted(date: .abbreviated, time: .shortened))")
                }
                .font(.caption)
                .foregroundStyle(.secondary)
                Divider()
                if !note.content.isEmpty {
                    Text(note.content).textSelection(.enabled)
                }
                if let drawing = note.drawing { DrawingImage(data: drawing) }
                if !note.content.isEmpty { copyButton(note) }
            }
            .frame(maxWidth: 720, alignment: .leading)
            .padding()
            .frame(maxWidth: .infinity)
        }
        .background(Color(hex: note.colorHex).opacity(0.1))
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItemGroup(placement: .topBarTrailing) {
                Button { store.togglePin(note) } label: {
                    Label(note.isPinned ? "Unpin" : "Pin", systemImage: note.isPinned ? "pin.fill" : "pin")
                }
                Button { noteToDelete = note } label: { Label("Delete", systemImage: "trash") }
                Button("Edit") { isEditing = true }.keyboardShortcut("e")
            }
        }
        .sheet(isPresented: $isEditing) { NoteEditorView(note: note) }
        .confirmsDelete(of: $noteToDelete) { dismiss() }
    }

    private func copyButton(_ note: Note) -> some View {
        Button {
            UIPasteboard.general.string = note.content
            justCopied = true
            Task {
                try? await Task.sleep(for: .seconds(1.5))
                justCopied = false
            }
        } label: {
            Label(justCopied ? "Copied" : note.folder == Starters.folder ? "Copy to Hinge" : "Copy text",
                  systemImage: justCopied ? "checkmark" : "doc.on.doc")
                .frame(maxWidth: .infinity)
        }
        .buttonStyle(.borderedProminent)
        .controlSize(.large)
        .padding(.top)
    }
}

/// Writing a new note or changing an existing one.
struct NoteEditorView: View {
    @EnvironmentObject private var store: NotesStore
    @Environment(\.dismiss) private var dismiss
    @State private var draft: Note
    /// The note as it was when this screen opened.
    @State private var original: Note
    @State private var showingDrawing = false
    @State private var openedDrawing = false
    @State private var confirmingDiscard = false
    private let isNew: Bool
    private let startWithDrawing: Bool

    init(note: Note) {
        _draft = State(initialValue: note)
        _original = State(initialValue: note)
        isNew = false
        startWithDrawing = false
    }

    init(folder: String, startWithDrawing: Bool) {
        let now = Date()
        let note = Note(id: UUID().uuidString, folder: folder, dateCreated: now, lastModified: now)
        _draft = State(initialValue: note)
        _original = State(initialValue: note)
        isNew = true
        self.startWithDrawing = startWithDrawing
    }

    private var hasChanges: Bool { draft != original }

    private var isBlank: Bool {
        (draft.title + draft.content).trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && draft.drawing == nil
    }

    private var colors: [NoteColor] {
        let known = NoteColor.all.contains { $0.hex == original.colorHex }
        return known ? NoteColor.all : [NoteColor(name: "Current", hex: original.colorHex)] + NoteColor.all
    }

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    TextField("Title", text: $draft.title)
                        .font(.headline)
                    TextField("Write something…", text: $draft.content, axis: .vertical)
                        .lineLimit(6...)
                }
                Section("Folder") {
                    HStack {
                        TextField("None", text: $draft.folder)
                        if !store.library.folders.isEmpty {
                            Menu {
                                Button("None") { draft.folder = "" }
                                ForEach(store.library.folders, id: \.self) { name in
                                    Button(name) { draft.folder = name }
                                }
                            } label: {
                                Label("Choose a folder", systemImage: "folder").labelStyle(.iconOnly)
                            }
                        }
                    }
                }
                Section("Drawing") {
                    if let drawing = draft.drawing { DrawingImage(data: drawing) }
                    Button(draft.drawing == nil ? "Add a drawing" : "Edit drawing") { showingDrawing = true }
                    if draft.drawing != nil {
                        Button("Remove drawing", role: .destructive) { draft.drawing = nil }
                    }
                }
                Section("Color") { colorPicker }
                Toggle("Pin to top", isOn: $draft.isPinned)
            }
            .navigationTitle(isNew ? "New Note" : "Edit Note")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") {
                        if hasChanges { confirmingDiscard = true } else { dismiss() }
                    }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save", action: save).keyboardShortcut("s").disabled(isBlank || !hasChanges)
                }
            }
            .alert("Discard your changes?", isPresented: $confirmingDiscard) {
                Button("Discard", role: .destructive) { dismiss() }
                Button("Keep editing", role: .cancel) {}
            }
        }
        .interactiveDismissDisabled(hasChanges)
        .fullScreenCover(isPresented: $showingDrawing) { DrawingEditor(data: $draft.drawing) }
        .onAppear {
            // Only once: this can run again when the drawing screen closes.
            guard startWithDrawing, !openedDrawing else { return }
            openedDrawing = true
            showingDrawing = true
        }
    }

    private var colorPicker: some View {
        HStack {
            ForEach(colors) { color in
                Button { draft.colorHex = color.hex } label: {
                    Circle()
                        .fill(Color(hex: color.hex))
                        .frame(width: 32, height: 32)
                        .overlay {
                            if draft.colorHex == color.hex {
                                Image(systemName: "checkmark")
                                    .font(.caption.bold())
                                    .foregroundStyle(Color(hex: color.hex).readableText)
                            }
                        }
                }
                .buttonStyle(.plain)
                .frame(maxWidth: .infinity)
                .accessibilityLabel(color.name)
                .accessibilityAddTraits(draft.colorHex == color.hex ? .isSelected : [])
            }
        }
    }

    private func save() {
        draft.folder = draft.folder.trimmingCharacters(in: .whitespacesAndNewlines)
        if isNew { store.add(draft) } else { store.save(draft, original: original) }
        dismiss()
    }
}
