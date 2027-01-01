import SwiftUI

@main
struct NotesGaryApp: App {
    @StateObject private var store = NotesStore()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(store)
        }
        .commands { NoteCommands(store: store) }
    }
}

enum NewNote: String, Identifiable {
    case text, drawing
    var id: String { rawValue }
}

/// Mac menu items, which are also iPad keyboard shortcuts.
private struct NoteCommands: Commands {
    let store: NotesStore
    @FocusedValue(\.createNote) private var createNote

    var body: some Commands {
        CommandGroup(replacing: .newItem) {
            Button("New Note") { createNote?(.text) }
                .keyboardShortcut("n")
                .disabled(createNote == nil)
            Button("New Drawing") { createNote?(.drawing) }
                .keyboardShortcut("n", modifiers: [.command, .shift])
                .disabled(createNote == nil)
            Divider()
            Button("Sync Now") { Task { await store.sync() } }
                .keyboardShortcut("r")
        }
    }
}

/// Lets the menu open a new note in whichever window is in front.
private struct CreateNoteKey: FocusedValueKey {
    typealias Value = (NewNote) -> Void
}

extension FocusedValues {
    var createNote: ((NewNote) -> Void)? {
        get { self[CreateNoteKey.self] }
        set { self[CreateNoteKey.self] = newValue }
    }
}
