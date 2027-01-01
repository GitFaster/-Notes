// Run from the repo root:
//   swiftc NotesGary/NoteLibrary.swift Tests/main.swift -o /tmp/notetests && /tmp/notetests
import Foundation

var failures = 0
func check(_ ok: Bool, _ what: String) {
    print(ok ? "ok    \(what)" : "FAIL  \(what)")
    if !ok { failures += 1 }
}
func t(_ s: Double) -> Date { Date(timeIntervalSince1970: 1_000_000 + s) }
func note(_ id: String, _ title: String, at s: Double = 0, folder: String = "", pinned: Bool = false) -> Note {
    Note(id: id, title: title, folder: folder, isPinned: pinned, dateCreated: t(s), lastModified: t(s))
}

/// Pretend iCloud, driven the same way NotesStore drives the real one.
struct Cloud {
    var notes: [String: Note] = [:]
    var hidden: Set<String> = []   // saved, but not in search results yet
    mutating func sync(_ lib: inout NoteLibrary) {
        for id in lib.pendingDeletes { notes[id] = nil; lib.didDelete(id) }
        for id in lib.pendingSaves {
            let local = lib.note(id)!
            if let remote = notes[id], lib.conflicts(local, with: remote) { lib.resolveConflict(remote: remote) }
            else { notes[id] = local; lib.didUpload(local) }
        }
        let ids = lib.idsToFetch(listing: notes.filter { !hidden.contains($0.key) }.mapValues(\.lastModified))
        lib.apply(fetched: ids.compactMap { notes[$0] }, gone: Set(ids.filter { notes[$0] == nil }))
    }
}
func edit(_ lib: inout NoteLibrary, _ id: String, _ text: String, at s: Double) {
    let old = lib.note(id)!; var new = old; new.content = text
    lib.save(new, original: old, now: t(s))
}

do { // The original bug
    var cloud = Cloud(), lib = NoteLibrary()
    lib.add(note("a", "A")); lib.add(note("b", "B"))
    for _ in 0..<5 {
        cloud.sync(&lib)
        lib = try JSONDecoder().decode(NoteLibrary.self, from: JSONEncoder().encode(lib)) // relaunch
    }
    check(lib.notes.count == 2 && cloud.notes.count == 2, "repeated syncs and relaunches don't duplicate")
    check(lib.waitingCount == 0, "nothing left waiting")
}
do {
    let old = ["A", "A", "A", "Only here"].map {
        LegacyNote(title: $0, content: "", dateCreated: t(0), lastModified: t(0), colorHex: "#FF0000", isPinned: false)
    }
    var cloud = Cloud(notes: ["a": note("a", "A"), "b": note("b", "B")]), lib = NoteLibrary(legacy: old)
    check(lib.notes.count == 2, "old duplicates collapse on upgrade")
    cloud.sync(&lib); cloud.sync(&lib)
    check(lib.notes.map(\.title).sorted() == ["A", "B", "Only here"], "upgrade matches old notes to iCloud")
    check(cloud.notes.count == 3, "note missing from iCloud is uploaded")
}
do {
    var cloud = Cloud(), one = NoteLibrary(), two = NoteLibrary()
    one.add(note("a", "A")); one.add(note("b", "B")); cloud.sync(&one); cloud.sync(&two)
    edit(&one, "a", "hello", at: 10); cloud.sync(&one); cloud.sync(&two)
    check(two.note("a")?.content == "hello", "edits reach the other device")
    one.delete("b"); cloud.sync(&one); cloud.sync(&two)
    check(two.note("b") == nil, "deletes reach the other device")
    edit(&two, "a", "slow clock", at: -500); cloud.sync(&two); cloud.sync(&one)
    check(one.note("a")?.content == "slow clock", "edits sync from a device with a slow clock")
    edit(&one, "a", "from one", at: 20); edit(&two, "a", "from two", at: 30)
    cloud.sync(&one); cloud.sync(&two); cloud.sync(&two); cloud.sync(&one)
    check(Set(one.notes.map(\.content)) == ["from one", "from two"], "clashing edits keep both versions")
    check(Set(one.notes) == Set(two.notes), "devices end up identical")
}
do {
    var cloud = Cloud(), lib = NoteLibrary()
    lib.add(note("a", "A")); lib.add(note("b", "B")); cloud.hidden = ["a"]
    cloud.sync(&lib); cloud.sync(&lib)
    check(lib.note("a") != nil, "just-saved note survives iCloud not listing it yet")
    let stale = lib.note("b")!
    lib.delete("b"); cloud.sync(&lib); cloud.notes["b"] = stale; cloud.sync(&lib)
    check(lib.note("b") == nil, "stale result can't bring back a deleted note")
}
do {
    var cloud = Cloud(), lib = NoteLibrary()
    for i in 0..<4 { lib.add(note("\(i)", "\(i)")) }
    cloud.sync(&lib); cloud = Cloud(); cloud.sync(&lib); cloud.sync(&lib)
    check(lib.notes.count == 4 && cloud.notes.count == 4, "empty iCloud doesn't wipe the device")
    lib.useAccount("me"); lib.add(note("new", "unsent")); lib.useAccount("someone else")
    check(lib.notes.map(\.id) == ["new"], "switching account keeps only unsent notes")
}
do {
    var cloud = Cloud(), lib = NoteLibrary()
    lib.add(note("a", "A")); cloud.sync(&lib)
    let sent = lib.note("a")!; edit(&lib, "a", "x", at: 5); lib.didUpload(sent)
    check(lib.pendingSaves == ["a"], "edit made during an upload still gets sent")
    let opened = lib.note("a")!; var draft = opened; draft.content = "draft"
    lib.delete("a"); lib.save(draft, original: opened)
    check(lib.notes.map(\.content) == ["draft"], "editing a note deleted elsewhere keeps the text")
}
do {
    var lib = NoteLibrary()
    lib.add(note("1", "Zebra", at: 1, folder: "Work")); lib.add(note("2", "apple", at: 2))
    lib.add(note("3", "Café list", at: 0, folder: "home", pinned: true))
    check(lib.visible(folder: nil, search: "", sort: .edited).map(\.id) == ["3", "2", "1"], "pinned first, then newest")
    check(lib.visible(folder: nil, search: "", sort: .title).map(\.id) == ["3", "2", "1"], "sort by title")
    check(lib.visible(folder: "Work", search: "", sort: .edited).map(\.id) == ["1"], "filter by folder")
    check(lib.visible(folder: nil, search: "list cafe", sort: .edited).map(\.id) == ["3"], "search any order, ignoring accents")
    check(lib.folders == ["home", "Work"], "folder list")
}
print(failures == 0 ? "All passed" : "\(failures) failed")
exit(failures == 0 ? 0 : 1)
