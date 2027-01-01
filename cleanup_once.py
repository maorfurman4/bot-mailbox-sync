"""One-time cleanup (27.12, Maor's OK). Runs only from the test/one-time-cleanup branch, never on main.
Thread ids come from the CLEANUP_THREADS input (the repo is public). Logs carry counts only."""
import base64
import os

import sync_script as m

DRY = m.DRY_RUN

def restore(gmail):
    """1.1.27: untrash threads (they keep their labels, stay out of the inbox)."""
    ids = [t.strip() for t in os.environ.get("RESTORE_THREADS", "").split(",") if t.strip()]
    for t in ids:
        if not DRY:
            gmail.users().threads().untrash(userId="me", id=t).execute()
    print(f"restored {len(ids)} threads" + (" (dry)" if DRY else ""))

def main():
    gmail, _ = m.get_google_services()
    if os.environ.get("RESTORE_THREADS"):
        return restore(gmail)
    read_id = m.hidden_label(gmail, m.READ_LABEL)
    threads = [t.strip() for t in os.environ.get("CLEANUP_THREADS", "").split(",") if t.strip()]
    for t in threads:  # 1) archive + read
        if not DRY:
            gmail.users().threads().modify(userId="me", id=t, body={"removeLabelIds": ["INBOX", "UNREAD"]}).execute()
    print(f"archived {len(threads)} threads" + (" (dry)" if DRY else ""))

    ids = [x["id"] for x in m.fetch(gmail, "is:unread -in:inbox -in:trash -in:spam -in:drafts", 5000)]
    for i in range(0, len(ids), 1000):  # 2) unread outside the inbox → read (Mail_Bot_Read: not "opened" for habits)
        if not DRY:
            gmail.users().messages().batchModify(userId="me", body={
                "ids": ids[i:i + 1000], "removeLabelIds": ["UNREAD"],
                "addLabelIds": [] if read_id.startswith("<") else [read_id]}).execute()
    print(f"marked read {len(ids)}" + (" (dry)" if DRY else ""))

    drafts = gmail.users().drafts().list(userId="me", maxResults=500).execute().get("drafts", [])
    empty = []
    for d in drafts:  # 3) only fully empty drafts: no recipient, no subject, no text
        msg = gmail.users().drafts().get(userId="me", id=d["id"], format="full").execute()["message"]
        h = {x["name"].lower(): x["value"].strip() for x in msg.get("payload", {}).get("headers", [])}
        body = m.extract_body(gmail, msg["id"], msg.get("payload", {}), msg.get("snippet", "")).strip()
        if not (h.get("to") or h.get("cc") or h.get("bcc") or h.get("subject") or body or msg.get("payload", {}).get("parts", [])[1:]):
            empty.append(d["id"])
    for d in empty:
        if not DRY:
            gmail.users().drafts().delete(userId="me", id=d).execute()
    print(f"drafts: {len(drafts)} total, deleted {len(empty)} empty" + (" (dry)" if DRY else ""))

if __name__ == "__main__":
    main()
