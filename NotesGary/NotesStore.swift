import CloudKit
import Combine
import Foundation

/// Owns the notes: saves them on the device first, then keeps iCloud in step.
final class NotesStore: ObservableObject {
    @Published private(set) var library: NoteLibrary
    @Published private(set) var isSyncing = false
    @Published private(set) var lastSynced: Date?
    /// Why the last sync didn't finish, in plain words.
    @Published private(set) var syncProblem: String?
    /// Set if notes can't be written to this device.
    @Published var storageProblem: String?

    private let cloud = CloudStore()
    private var syncAgain = false
    private let fileURL: URL
    private static let legacyKey = "LocalNotesBackup"
    private static let startersKey = "DidAddStarters_v2"

    init() {
        let fileURL = URL.applicationSupportDirectory.appendingPathComponent("notes.json")
        self.fileURL = fileURL
        var loaded = NoteLibrary()
        var problem: String?
        if FileManager.default.fileExists(atPath: fileURL.path) {
            do {
                loaded = try JSONDecoder().decode(NoteLibrary.self, from: Data(contentsOf: fileURL))
            } catch {
                // Set the unreadable file aside rather than overwrite it; iCloud refills the notes.
                let aside = fileURL.deletingLastPathComponent()
                    .appendingPathComponent("notes-unreadable-\(Int(Date().timeIntervalSince1970)).json")
                try? FileManager.default.moveItem(at: fileURL, to: aside)
                problem = "The notes saved on this device couldn't be read. Notes in iCloud will be downloaded again."
            }
        } else if let data = UserDefaults.standard.data(forKey: Self.legacyKey),
                  let legacy = try? JSONDecoder().decode([LegacyNote].self, from: data) {
            loaded = NoteLibrary(legacy: legacy)
        }
        library = loaded
        storageProblem = problem
    }

    // MARK: Changing notes

    func add(_ note: Note) { change { $0.add(note) } }

    func save(_ edited: Note, original: Note) { change { $0.save(edited, original: original) } }

    func delete(_ note: Note) { change { $0.delete(note.id) } }

    func togglePin(_ note: Note) {
        guard let current = library.note(note.id) else { return }
        var updated = current
        updated.isPinned.toggle()
        save(updated, original: current)
    }

    private func change(_ edit: (inout NoteLibrary) -> Void) {
        edit(&library)
        persist()
        Task { await sync() }
    }

    private func persist() {
        do {
            try FileManager.default.createDirectory(at: fileURL.deletingLastPathComponent(), withIntermediateDirectories: true)
            try JSONEncoder().encode(library).write(to: fileURL, options: .atomic)
        } catch {
            storageProblem = "Your latest change couldn't be saved on this device: \(error.localizedDescription)"
        }
    }

    // MARK: Syncing

    func sync() async {
        guard !isSyncing else {
            syncAgain = true
            return
        }
        isSyncing = true
        defer { isSyncing = false }
        repeat {
            syncAgain = false
            do {
                try await syncOnce()
                lastSynced = Date()
                syncProblem = nil
            } catch {
                syncProblem = Self.describe(error)
                return
            }
        } while syncAgain
    }

    private func syncOnce() async throws {
        let account = try await cloud.accountID()
        library.useAccount(account)
        persist()

        for id in library.pendingDeletes {
            try await cloud.delete(id)
            library.didDelete(id)
            persist()
        }

        // One note failing to upload shouldn't stop the others, or the download.
        var uploadError: Error?
        for id in library.pendingSaves {
            guard let note = library.note(id), library.pendingSaves.contains(id) else { continue }
            do {
                switch try await cloud.upload(note, isConflict: { self.library.conflicts(note, with: $0) }) {
                case .saved:
                    library.didUpload(note)
                case .conflict(let remote):
                    library.resolveConflict(remote: remote)
                    syncAgain = true
                }
                persist()
            } catch {
                if Self.affectsEverything(error) { throw error }
                uploadError = error
            }
        }

        let listing = try await cloud.listing()
        let result = try await cloud.fetch(library.idsToFetch(listing: listing))
        let waiting = library.pendingSaves
        library.apply(fetched: result.notes, gone: result.gone)
        addStartersIfNeeded()
        persist()
        if !library.pendingSaves.isSubset(of: waiting) { syncAgain = true }

        if let uploadError { throw uploadError }
    }

    /// Conversation openers for a brand-new user. Waits for the first sync, so a second
    /// device doesn't add them again.
    private func addStartersIfNeeded() {
        guard !UserDefaults.standard.bool(forKey: Self.startersKey) else { return }
        if library.notes.isEmpty {
            let now = Date()
            for (index, starter) in Starters.all.enumerated() {
                let date = now.addingTimeInterval(-Double(index))
                library.add(Note(id: "starter-\(index)", title: starter.0, content: starter.1,
                                 folder: Starters.folder, colorHex: NoteColor.pink.hex,
                                 dateCreated: date, lastModified: date))
            }
        }
        UserDefaults.standard.set(true, forKey: Self.startersKey)
    }

    private static func affectsEverything(_ error: Error) -> Bool {
        guard let code = (error as? CKError)?.code else { return false }
        return [.networkUnavailable, .networkFailure, .notAuthenticated, .quotaExceeded,
                .requestRateLimited, .serviceUnavailable, .zoneBusy,
                .accountTemporarilyUnavailable].contains(code)
    }

    private static func describe(_ error: Error) -> String {
        if error is CloudStore.NoAccount { return "Sign in to iCloud in Settings to sync your notes." }
        switch (error as? CKError)?.code {
        case .networkUnavailable, .networkFailure: return "You're offline. Notes will sync when you're back."
        case .notAuthenticated: return "Sign in to iCloud in Settings to sync your notes."
        case .quotaExceeded: return "Your iCloud storage is full."
        case .requestRateLimited, .serviceUnavailable, .zoneBusy, .accountTemporarilyUnavailable:
            return "iCloud is busy. Try again in a few minutes."
        default: return "iCloud error: \(error.localizedDescription)"
        }
    }
}
