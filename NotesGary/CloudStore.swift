import CloudKit
import Foundation

/// Reads and writes notes in the user's private iCloud database.
final class CloudStore {
    enum UploadResult {
        case saved
        /// Another device changed this note first; this is its version.
        case conflict(Note)
    }

    struct NoAccount: Error {}

    private static let recordType = "Note"
    private let container = CKContainer(identifier: "iCloud.ravelight.NotesGary")
    private var database: CKDatabase { container.privateCloudDatabase }

    func accountID() async throws -> String {
        guard try await container.accountStatus() == .available else { throw NoAccount() }
        return try await container.userRecordID().recordName
    }

    /// The ID and last-modified date of every note in iCloud.
    func listing() async throws -> [String: Date] {
        var dates: [String: Date] = [:]
        func collect(_ results: [(CKRecord.ID, Result<CKRecord, any Error>)]) {
            for (id, result) in results {
                dates[id.recordName] = (try? result.get()).map(Self.modifiedDate) ?? .distantPast
            }
        }
        let query = CKQuery(recordType: Self.recordType, predicate: NSPredicate(value: true))
        let keys = ["lastModified", "dateCreated"]
        do {
            var page = try await database.records(matching: query, desiredKeys: keys)
            collect(page.matchResults)
            while let cursor = page.queryCursor {
                page = try await database.records(continuingMatchFrom: cursor, desiredKeys: keys)
                collect(page.matchResults)
            }
        } catch let error as CKError where error.code == .unknownItem {
            return [:]  // Nothing has ever been saved, so the "Note" type doesn't exist yet.
        }
        return dates
    }

    /// Downloads notes in full. `gone` holds the ones that no longer exist.
    func fetch(_ ids: [String]) async throws -> (notes: [Note], gone: Set<String>) {
        var notes: [Note] = []
        var gone: Set<String> = []
        for start in stride(from: 0, to: ids.count, by: 100) {
            let batch = ids[start..<min(start + 100, ids.count)].map { CKRecord.ID(recordName: $0) }
            for (id, result) in try await database.records(for: batch) {
                switch result {
                case .success(let record):
                    notes.append(try Self.note(from: record))
                case .failure(let error as CKError) where error.code == .unknownItem:
                    gone.insert(id.recordName)
                case .failure(let error):
                    throw error
                }
            }
        }
        return (notes, gone)
    }

    /// Saves a note, first asking `isConflict` about the version already in iCloud, if any.
    func upload(_ note: Note, isConflict: (Note) -> Bool) async throws -> UploadResult {
        let id = CKRecord.ID(recordName: note.id)
        let record: CKRecord
        do {
            record = try await database.record(for: id)
            let remote = try Self.note(from: record)
            if isConflict(remote) { return .conflict(remote) }
        } catch let error as CKError where error.code == .unknownItem {
            record = CKRecord(recordType: Self.recordType, recordID: id)
        }

        record["title"] = note.title
        record["content"] = note.content
        record["colorHex"] = note.colorHex
        record["isPinned"] = note.isPinned
        record["dateCreated"] = note.dateCreated
        record["lastModified"] = note.lastModified
        // Only touch the newer fields when used, so plain notes save even if the live
        // iCloud database hasn't been given these fields yet.
        if !note.folder.isEmpty || record["folder"] != nil {
            record["folder"] = note.folder
        }

        var file: URL?
        defer { if let file { try? FileManager.default.removeItem(at: file) } }
        if let drawing = note.drawing {
            let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
            try drawing.write(to: url)
            file = url
            record["drawing"] = CKAsset(fileURL: url)
        } else if record["drawing"] != nil {
            record["drawing"] = nil
        }

        _ = try await database.save(record)
        return .saved
    }

    func delete(_ id: String) async throws {
        do {
            _ = try await database.deleteRecord(withID: CKRecord.ID(recordName: id))
        } catch let error as CKError where error.code == .unknownItem {
            // Already gone.
        }
    }

    private static func modifiedDate(_ record: CKRecord) -> Date {
        record["lastModified"] as? Date ?? record["dateCreated"] as? Date ?? record.creationDate ?? .distantPast
    }

    private static func note(from record: CKRecord) throws -> Note {
        // A drawing that didn't download must be an error, or it would look like it was removed.
        var drawing: Data?
        if let asset = record["drawing"] as? CKAsset {
            guard let url = asset.fileURL else { throw CKError(.assetFileNotFound) }
            drawing = try Data(contentsOf: url)
        }
        let modified = modifiedDate(record)
        return Note(
            id: record.recordID.recordName,
            title: record["title"] as? String ?? "",
            content: record["content"] as? String ?? "",
            folder: record["folder"] as? String ?? "",
            colorHex: record["colorHex"] as? String ?? NoteColor.standard.hex,
            isPinned: record["isPinned"] as? Bool ?? false,
            dateCreated: record["dateCreated"] as? Date ?? record.creationDate ?? modified,
            lastModified: modified,
            drawing: drawing
        )
    }
}
