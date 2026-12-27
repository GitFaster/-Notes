import Foundation

// The app's data and sync rules. No UI or CloudKit in here, so it can be
// tested anywhere: see Tests/main.swift.

struct Note: Identifiable, Hashable, Codable {
    let id: String
    var title: String = ""
    var content: String = ""
    var folder: String = ""
    var colorHex: String = "#FFD60A"
    var isPinned: Bool = false
    var dateCreated: Date
    var lastModified: Date
    /// PencilKit drawing data, if the note has a sketch.
    var drawing: Data? = nil

    var displayTitle: String { title.isEmpty ? "Untitled" : title }

    func hasSameBody(as other: Note) -> Bool {
        title == other.title && content == other.content && drawing == other.drawing
    }

    func copy(id: String, titleSuffix: String = "") -> Note {
        Note(id: id, title: title + titleSuffix, content: content, folder: folder,
             colorHex: colorHex, isPinned: isPinned, dateCreated: dateCreated,
             lastModified: lastModified, drawing: drawing)
    }
}

enum NoteSort: String, CaseIterable, Identifiable {
    case edited = "Last edited"
    case created = "Date created"
    case title = "Title"
    var id: String { rawValue }
}

/// How older versions of the app backed notes up. It had no IDs, which is what
/// made notes duplicate on every sync.
struct LegacyNote: Codable {
    let title: String
    let content: String
    let dateCreated: Date
    let lastModified: Date
    let colorHex: String
    let isPinned: Bool
}

struct NoteLibrary: Codable {
    private(set) var notes: [Note] = []
    /// For notes known to be in iCloud: the `lastModified` iCloud had when we last matched it.
    private(set) var synced: [String: Date] = [:]
    /// Notes with changes that still need uploading.
    private(set) var pendingSaves: Set<String> = []
    /// Deletions that still need sending to iCloud.
    private(set) var pendingDeletes: Set<String> = []
    /// Everything ever deleted here, so a stale iCloud result can't bring it back.
    private(set) var deleted: Set<String> = []
    private(set) var accountID: String?

    /// iCloud rounds dates, so equal dates can differ very slightly.
    private static let tolerance: TimeInterval = 0.01

    init() {}

    // MARK: Reading

    var folders: [String] {
        Set(notes.map(\.folder)).subtracting([""])
            .sorted { $0.localizedCaseInsensitiveCompare($1) == .orderedAscending }
    }

    var waitingCount: Int { pendingSaves.count + pendingDeletes.count }

    func note(_ id: String) -> Note? { notes.first { $0.id == id } }

    /// Notes to show, pinned first.
    func visible(folder: String?, search: String, sort: NoteSort) -> [Note] {
        let words = search.split(whereSeparator: \.isWhitespace)
        return notes.filter { note in
            (folder == nil || note.folder == folder) && words.allSatisfy { word in
                [note.title, note.content, note.folder].contains {
                    $0.range(of: word, options: [.caseInsensitive, .diacriticInsensitive]) != nil
                }
            }
        }.sorted { a, b in
            if a.isPinned != b.isPinned { return a.isPinned }
            switch sort {
            case .edited where a.lastModified != b.lastModified: return a.lastModified > b.lastModified
            case .created where a.dateCreated != b.dateCreated: return a.dateCreated > b.dateCreated
            case .title:
                let order = a.displayTitle.localizedCaseInsensitiveCompare(b.displayTitle)
                if order != .orderedSame { return order == .orderedAscending }
            default: break
            }
            return a.id < b.id
        }
    }

    // MARK: Local changes

    mutating func add(_ note: Note) {
        guard self.note(note.id) == nil, !deleted.contains(note.id) else { return }
        notes.append(note)
        pendingSaves.insert(note.id)
    }

    /// Saves an edited note. `original` is the note as it was when editing began.
    mutating func save(_ edited: Note, original: Note, now: Date = Date()) {
        guard let index = notes.firstIndex(where: { $0.id == edited.id }) else {
            // It was deleted on another device while being edited here: keep the text.
            var rescued = edited.copy(id: UUID().uuidString)
            rescued.lastModified = now
            add(rescued)
            return
        }
        let current = notes[index]
        if !current.hasSameBody(as: original) && !current.hasSameBody(as: edited) {
            // Another device changed it while it was being edited here: keep both.
            var mine = edited.copy(id: UUID().uuidString, titleSuffix: " (my copy)")
            mine.lastModified = now
            add(mine)
            return
        }
        var updated = edited
        // Always move forward, even if this device's clock is behind another's.
        updated.lastModified = max(now, current.lastModified.addingTimeInterval(1))
        notes[index] = updated
        pendingSaves.insert(updated.id)
    }

    mutating func delete(_ id: String) {
        remove(id)
        deleted.insert(id)
        pendingDeletes.insert(id)
    }

    private mutating func remove(_ id: String) {
        notes.removeAll { $0.id == id }
        synced[id] = nil
        pendingSaves.remove(id)
    }

    // MARK: Sync

    /// Call with the signed-in iCloud account before syncing. If the account changed, notes
    /// already stored in the old account are dropped here; unsent ones are kept.
    mutating func useAccount(_ id: String) {
        if let old = accountID, old != id {
            let stored = Set(synced.keys).subtracting(pendingSaves)
            notes.removeAll { stored.contains($0.id) }
            synced = [:]
            pendingDeletes = []
            deleted = []
        }
        accountID = id
    }

    mutating func didDelete(_ id: String) { pendingDeletes.remove(id) }

    /// True if iCloud's copy changed since we last saw it and its text differs from ours.
    func conflicts(_ local: Note, with remote: Note) -> Bool {
        let base = synced[local.id] ?? .distantPast
        return remote.lastModified > base.addingTimeInterval(Self.tolerance) && !local.hasSameBody(as: remote)
    }

    mutating func didUpload(_ uploaded: Note) {
        guard let current = note(uploaded.id) else { return }
        synced[uploaded.id] = uploaded.lastModified
        // If it was edited again during the upload, it still needs sending.
        if current == uploaded { pendingSaves.remove(uploaded.id) }
    }

    /// Both devices changed the note: iCloud's version keeps its place, ours becomes a copy.
    mutating func resolveConflict(remote: Note) {
        guard let index = notes.firstIndex(where: { $0.id == remote.id }) else { return }
        let mine = notes[index].copy(id: UUID().uuidString, titleSuffix: " (my copy)")
        notes[index] = remote
        synced[remote.id] = remote.lastModified
        pendingSaves.remove(remote.id)
        add(mine)
    }

    /// Which notes to fetch, given everything iCloud lists: ones that are new or newer there,
    /// and ones it left out, to check whether they are really gone.
    func idsToFetch(listing: [String: Date]) -> [String] {
        let changed = listing.filter { id, date in
            guard !deleted.contains(id), !pendingSaves.contains(id) else { return false }
            guard let base = synced[id] else { return true }
            return date > base.addingTimeInterval(Self.tolerance)
        }.map(\.key)
        let unlisted = synced.keys.filter { listing[$0] == nil && !pendingSaves.contains($0) }
        return changed + unlisted
    }

    mutating func apply(fetched: [Note], gone: Set<String>) {
        for remote in fetched where !deleted.contains(remote.id) && !pendingSaves.contains(remote.id) {
            if let base = synced[remote.id], remote.lastModified < base.addingTimeInterval(-Self.tolerance) { continue }
            if let index = notes.firstIndex(where: { $0.id == remote.id }) {
                notes[index] = remote
            } else {
                notes.append(remote)
            }
            synced[remote.id] = remote.lastModified
        }

        let removed = gone.filter { synced[$0] != nil && !pendingSaves.contains($0) }
        if removed.count >= 3 && removed.count == synced.count {
            // Every single note vanished. That's a reset or different database, not someone
            // deleting notes one by one, so put them back instead of wiping this device.
            for id in removed { synced[id] = nil }
            pendingSaves.formUnion(removed)
        } else {
            removed.forEach { remove($0) }
        }

        // Notes from the old backup: drop those iCloud already has, upload the rest.
        let inCloud = notes.filter { synced[$0.id] != nil }
        for old in notes where synced[old.id] == nil && !pendingSaves.contains(old.id) {
            if inCloud.contains(where: { $0.title == old.title && $0.content == old.content }) {
                remove(old.id)
            } else {
                pendingSaves.insert(old.id)
            }
        }
    }

    // MARK: Upgrading from older versions

    /// Imports the old backup, collapsing the duplicates it had built up.
    init(legacy: [LegacyNote]) {
        var seen: Set<[String]> = []
        for old in legacy where seen.insert([old.title, old.content]).inserted {
            notes.append(Note(id: UUID().uuidString, title: old.title, content: old.content,
                              colorHex: old.colorHex, isPinned: old.isPinned,
                              dateCreated: old.dateCreated, lastModified: old.lastModified))
        }
    }
}
