import SwiftUI

/// The home screen: every note, with folders, search and sorting.
struct ContentView: View {
    @EnvironmentObject private var store: NotesStore
    @Environment(\.scenePhase) private var scenePhase
    @AppStorage("noteSort") private var sort: NoteSort = .edited
    @Environment(\.horizontalSizeClass) private var sizeClass
    @State private var folder: String?
    @State private var path: [String] = []
    @State private var compactColumn: NavigationSplitViewColumn = .detail
    @State private var search = ""
    @State private var newNote: NewNote?
    @State private var noteToDelete: Note?

    /// Falls back to all notes if the chosen folder no longer exists.
    private var currentFolder: String? {
        folder.flatMap { store.library.folders.contains($0) ? $0 : nil }
    }

    private var notes: [Note] {
        store.library.visible(folder: currentFolder, search: search, sort: sort)
    }

    var body: some View {
        NavigationSplitView(preferredCompactColumn: $compactColumn) {
            sidebar
        } detail: {
            NavigationStack(path: $path) {
                noteGrid
                    .navigationDestination(for: String.self) { NoteDetailView(noteID: $0) }
            }
        }
        .focusedSceneValue(\.createNote) { newNote = $0 }
        .sheet(item: $newNote) { kind in
            NoteEditorView(folder: currentFolder ?? "", startWithDrawing: kind == .drawing)
        }
        .confirmsDelete(of: $noteToDelete)
        .alert("Storage problem", isPresented: Binding(
            get: { store.storageProblem != nil },
            set: { if !$0 { store.storageProblem = nil } }
        )) {
            Button("OK") {}
        } message: {
            Text(store.storageProblem ?? "")
        }
        .task(id: scenePhase) {
            // Sync on opening, then regularly: a Mac window can stay open for days.
            guard scenePhase == .active else { return }
            while !Task.isCancelled {
                await syncNow()
                try? await Task.sleep(for: .seconds(120))
            }
        }
    }

    /// Runs separately from the calling view, so a redraw can't cancel a sync halfway.
    private func syncNow() async {
        await Task { await store.sync() }.value
    }

    // MARK: Folder list (always visible on Mac and iPad, one step back on iPhone)

    private var sidebar: some View {
        List {
            sidebarRow("All Notes", icon: "note.text", value: nil, count: store.library.notes.count)
            if !store.library.folders.isEmpty {
                Section("Folders") {
                    ForEach(store.library.folders, id: \.self) { name in
                        sidebarRow(name, icon: "folder", value: name,
                                   count: store.library.notes.filter { $0.folder == name }.count)
                    }
                }
            }
        }
        .listStyle(.sidebar)
        .navigationTitle("Folders")
    }

    private func sidebarRow(_ name: String, icon: String, value: String?, count: Int) -> some View {
        let isSelected = currentFolder == value
        return Button {
            folder = value
            path = []
            compactColumn = .detail
        } label: {
            HStack {
                Label(name, systemImage: icon)
                Spacer()
                Text("\(count)").foregroundStyle(.secondary)
            }
            .fontWeight(isSelected ? .semibold : .regular)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(isSelected ? .isSelected : [])
    }

    // MARK: Notes

    private var noteGrid: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                SyncStatus()
                if sizeClass == .compact && !store.library.folders.isEmpty { folderBar }
                LazyVGrid(columns: [GridItem(.adaptive(minimum: 160), spacing: 16)], spacing: 16) {
                    ForEach(notes) { card($0) }
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding()
        }
        .overlay { if notes.isEmpty { emptyMessage } }
        .refreshable { await syncNow() }
        .searchable(text: $search, prompt: "Search notes")
        .navigationTitle(currentFolder ?? "All Notes")
        .toolbar {
            ToolbarItemGroup(placement: .topBarTrailing) {
                Menu {
                    Picker("Sort by", selection: $sort) {
                        ForEach(NoteSort.allCases) { Text($0.rawValue).tag($0) }
                    }
                } label: {
                    Label("Sort", systemImage: "arrow.up.arrow.down")
                }
                Button { newNote = .drawing } label: { Label("New drawing", systemImage: "scribble") }
                Button { newNote = .text } label: { Label("New note", systemImage: "square.and.pencil") }
            }
        }
    }

    private var folderBar: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack {
                folderChip("All", value: nil)
                ForEach(store.library.folders, id: \.self) { folderChip($0, value: $0) }
            }
        }
    }

    private func folderChip(_ name: String, value: String?) -> some View {
        let isSelected = currentFolder == value
        return Button(name) { folder = value }
            .font(.subheadline.weight(.medium))
            .padding(.horizontal, 14)
            .padding(.vertical, 8)
            .background(isSelected ? Color.accentColor : Color.secondary.opacity(0.15), in: Capsule())
            .foregroundStyle(isSelected ? Color.white : Color.primary)
            .buttonStyle(.plain)
            .accessibilityAddTraits(isSelected ? .isSelected : [])
    }

    private func card(_ note: Note) -> some View {
        NavigationLink(value: note.id) { NoteCard(note: note) }
            .buttonStyle(.plain)
            .overlay(alignment: .topTrailing) {
                Button { store.togglePin(note) } label: {
                    Image(systemName: note.isPinned ? "pin.fill" : "pin")
                        .foregroundStyle(Color(hex: note.colorHex).readableText)
                        .frame(width: 44, height: 44)
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel(note.isPinned ? "Unpin" : "Pin")
            }
            .contextMenu {
                Button { store.togglePin(note) } label: {
                    Label(note.isPinned ? "Unpin" : "Pin", systemImage: note.isPinned ? "pin.slash" : "pin")
                }
                Button(role: .destructive) { noteToDelete = note } label: {
                    Label("Delete", systemImage: "trash")
                }
            }
    }

    @ViewBuilder private var emptyMessage: some View {
        if !search.isEmpty {
            ContentUnavailableView.search(text: search)
        } else {
            ContentUnavailableView {
                Label("No notes yet", systemImage: "note.text")
            } description: {
                Text("Write things down, sort them into folders, pin the important ones. They sync to your other devices through iCloud.")
            } actions: {
                Button("Write a note") { newNote = .text }
                    .buttonStyle(.borderedProminent)
            }
        }
    }
}

private struct NoteCard: View {
    let note: Note

    var body: some View {
        let color = Color(hex: note.colorHex)
        VStack(alignment: .leading, spacing: 6) {
            Text(note.displayTitle)
                .font(.headline)
                .lineLimit(2)
                .padding(.trailing, 28)
            Text(note.content)
                .font(.subheadline)
                .lineLimit(3)
                .opacity(0.85)
            Spacer(minLength: 0)
            HStack(spacing: 4) {
                if note.drawing != nil { Image(systemName: "scribble").accessibilityLabel("Has a drawing") }
                Text(note.folder.isEmpty ? note.lastModified.formatted(date: .abbreviated, time: .omitted) : note.folder)
                    .lineLimit(1)
            }
            .font(.caption)
            .opacity(0.75)
        }
        .foregroundStyle(color.readableText)
        .padding()
        .frame(maxWidth: .infinity, alignment: .leading)
        .frame(height: 160)
        .background(color, in: RoundedRectangle(cornerRadius: 16))
        .contentShape(RoundedRectangle(cornerRadius: 16))
    }
}

/// One line saying whether notes are safely in iCloud.
private struct SyncStatus: View {
    @EnvironmentObject private var store: NotesStore

    var body: some View {
        let waiting = store.library.waitingCount
        Group {
            if store.isSyncing {
                Label("Syncing…", systemImage: "arrow.triangle.2.circlepath")
            } else if let problem = store.syncProblem {
                Label(waiting == 0 ? problem : "\(problem) Changes waiting to sync: \(waiting).",
                      systemImage: "exclamationmark.icloud")
                    .foregroundStyle(.orange)
            } else if let date = store.lastSynced {
                Label("Synced at \(date.formatted(date: .omitted, time: .shortened))", systemImage: "checkmark.icloud")
            }
        }
        .font(.caption)
        .foregroundStyle(.secondary)
    }
}

extension View {
    /// Asks before deleting, since a deleted note is removed from every device.
    func confirmsDelete(of note: Binding<Note?>, then done: @escaping () -> Void = {}) -> some View {
        modifier(DeleteConfirmation(note: note, done: done))
    }
}

private struct DeleteConfirmation: ViewModifier {
    @EnvironmentObject private var store: NotesStore
    @Binding var note: Note?
    let done: () -> Void

    func body(content: Content) -> some View {
        content.alert("Delete this note?",
                      isPresented: Binding(get: { note != nil }, set: { if !$0 { note = nil } }),
                      presenting: note) { note in
            Button("Delete", role: .destructive) {
                store.delete(note)
                done()
            }
            Button("Cancel", role: .cancel) {}
        } message: { note in
            Text("“\(note.displayTitle)” will be deleted from all your devices.")
        }
    }
}
