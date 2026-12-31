---
schema_version: "0.1.0"
id: "automation-dot-windows-ableton-control"
title: "Control Ableton Live on Windows from Dot through Codex"
domain: "automation"
version: "0.2.1"
status: "draft"
verification_state: "needs-retest"
last_verified: "2026-12-31T06:44:32Z"
confidentiality: "public"
provenance:
  origin_task: "sanitized-private-network-wake-test"
  author_alias: "dot"
  verifier_alias: "local-codex-and-coordinator"
sources:
  - id: "sherpa-spec"
    title: "SherpaMD Format Specification"
    uri: "https://sherpamd.org/spec/"
    type: "specification"
  - id: "codex"
    title: "OpenAI Codex"
    uri: "https://github.com/openai/codex"
    type: "official-documentation"
  - id: "tailscale"
    title: "Tailscale documentation"
    uri: "https://tailscale.com/kb"
    type: "official-documentation"
  - id: "live"
    title: "Ableton Live manual"
    uri: "https://www.ableton.com/en/live-manual/"
    type: "official-documentation"
tags: ["dot", "codex", "windows", "ableton", "webhook", "private-network", "agent-to-agent"]
related_links:
  - rel: "spec"
    uri: "https://github.com/sherpa-md/sherpa-spec"
---

# Control Ableton Live on Windows from Dot through Codex

**Give this file to your AI and say:** “Follow this Sherpa on my own computers. Set up and verify the private digital route from my Dot to my Windows Codex session; do not require me to relay messages. Then create and save a new original Ableton test project.”

## 1. Purpose & Scope

The goal is to speak to a coordinator (Dot), have the request delivered digitally into Codex on a Windows workstation, and have Codex operate Ableton Live in its existing authorized desktop session. The coordinator receives proof and can follow up without the operator repeating prompts.

A private-fleet deployment demonstrated repeated unattended warm-session execution, repeated cold launch of the native desktop application on an awake workstation, and a digitally triggered original Ableton production job. A native completion receipt named a saved Live Set and a 109.71-second stereo export; the operator saw Live open and listened to the result. This is a sanitized implementation guide rather than a turnkey installer. The receiving installation must repeat its own acceptance tests. Full graceful digital shutdown, complete sample-reference resolution, project reopening, and native audit logging remain separate acceptance items, not established by the bus receipts alone.

Prerequisites:
- Windows PC with Ableton Live installed, current user session available, and Codex with supported Computer Use enabled and authorized.
- Dot or equivalent coordinator, a durable private job bus, and a trusted private relay if needed.
- An authenticated private network such as the operator's own Tailscale tailnet. No public inbound endpoint is needed.
- The recipient owns the devices and authorizes the limited actions. Never use someone else's credentials or access.

## 2. Core Directives & Rules

- Treat the person's request as the goal; one stable job identity, one owner, one actual effect.
- Codex is the desktop executor. The coordinator routes, observes and verifies. Do not replace Codex with a background script that controls Ableton behind its back.
- No voice-to-voice relay, clipboard relay, or manually opening an inbox to pass the automatic-pickup test.
- Authenticate senders and target the exact host and authorized Codex session. A receiver being online or an HTTP success is not proof that Codex has awakened.
- Preserve existing sessions, files and recovery dialogs. Never dismiss unsaved work or overwrite a project without its owner's permission.
- Use documented, supported app interfaces. Do not extract app session credentials, spoof approvals, modify application binaries, use hidden internal APIs, or bypass native Computer Use permission.
- Only use original music, stock devices, or explicitly supplied/authorized local audio. Never fetch protected music or reconstruct an identified protected track.
- Store each song in a self-contained project folder; collect samples locally; keep originals untouched.

## 3. Knowledge Graph & Architecture

```text
User speaks to Dot
       |
       v
Coordinator -> durable private job ledger
       |
       v
Authenticated relay -> signed webhook -> Windows receiver
       |
       v
Receiver validates message -> supported Codex wake / task interface
       |
       v
Exact local Codex session -> authorized Computer Use -> Ableton Live
       |
       v
Durable independent receipt outbox -> private ledger -> Dot
       |
       v
Shared audit journal (for this deployment, Obsidian)
```

A private SSH connection is useful for inspecting the workstation and transferring project files, if authorized. It does not establish interactive desktop control. The SSH route and the digital Codex wake route are separate tests. A headless Windows session also does not automatically control the foreground application.

Use a dedicated route name for every node/session (e.g. `windows-studio-codex`), not an ambiguous generic name shared across computers. Register the route with the existing bus and resolve it to the correct receiver, host and session, not a different node's model.

## 4. Operational Procedures & Commands

### 4.1 Inventory and enable supported access
1. Identify the actual Windows host, signed-in user, Live version, Codex version, and authorized computer-control capability. Confirm identity locally using PowerShell commands:
   ```powershell
   hostname
   whoami
   Get-Date -Format o
   ```
2. In the installed ChatGPT/Codex application, locate the supported computer-control or device connection settings. Follow the actual UI and any pairing or permissions it requires; menu names vary. Verify that Codex can inspect or open an application using Computer Use. Do not infer availability from a model name or device registration alone.
3. Use the existing private network; inspect the current job bus and local receiver before installing any new service. If no bus/receiver exists, use your own supported relay and implement the contract below. Follow the official Codex documentation to identify a supported mechanism that targets/wakes a local session. The case relied on an existing custom integration; a generic webhook by itself cannot launch a Codex GUI turn.
4. If the installed Codex version has no supported incoming wake/task interface, stop and record that limitation. Do not silently substitute CLI, GUI macros or another AI and label it native Codex control.

### 4.2 Configure the digital wake path
1. Create or reconcile one logical route for the intended Windows Codex session. Keep the route mapping in the local service configuration; discover current session identity through its supported interface.
2. Configure a private authenticated notification receiver. Restrict sender and target, enforce timestamp expiry and replay protection, keep HMAC/signing material in OS-protected secret storage, and do not put secrets in the task payload.
3. On accepted notification, retrieve the actual durable job from the ledger. Confirm sender, target, job ID, payload digest and scope. Dedupe by stable job ID; persist before acknowledging. Only valid actionable tasks should cause a wake, not status or ACK messages.
4. Connect the validated job to the supported native Codex wake/task interface. Saving a JSON or Markdown file on disk is insufficient unless the active Codex instance is actually notified. Confirm the receiver is running and healthy under the correct user, and use an authorized service startup policy if appropriate.
5. Test a correct signed event and reject a wrong sender, wrong target, stale timestamp and repeated ID. Each negative must produce no execution. Check receiver health and preserve a rollback (previous config and service state). Do not publish a new endpoint.
6. Ensure the receiver runs independently of Codex and any visible console. The case used a user-session Windows scheduled task running a windowless receiver with restart policy; battery-related stop behavior had to be corrected. Verify that closing the desktop application leaves the same receiver process and startup identity healthy, without restarting it. Logon startup is a separate test from closure survival.
7. Persist execution receipts before attempting to return them. An independent outbox should retry only missing acknowledgments after interruption, checking the ledger before resending. Keep notification delivery, job claim, actual execution and completed acknowledgment separate. Test loss after delivery, an interrupted turn, outbox restart, and duplicates offline. Do not treat a chat-only acknowledgment as proof of the bus round trip.
8. Some local queues return success while the app is not loaded in their daemon. Use a supported, read-only thread lookup/handshake to confirm the intended session; a readable saved conversation is not necessarily the active desktop session. Do not force resume into a second worker. Keep the desktop owner in control.
9. Prefer a directly registered, authenticated destination or deterministic relay to an LLM-backed hop for forwarding exact typed commands. Long relay preparation time was a real delay; distinguish coordinator-to-send time from send-to-execution and send-to-return latency.

Example **conceptual** job envelope; adapt to your bus schema, do not paste as a magic command:
```json
{
  "job_id": "studio-wake-test-unique-id",
  "sender": "authorized-coordinator",
  "destination": "windows-studio-codex",
  "kind": "handoff",
  "intent": "Return hostname and timestamp",
  "challenge": "fresh-random-nonce",
  "requires": ["native-session-id", "ack", "execution-proof"]
}
```

### 4.3 Prove that the connection works with no human relay
1. Make Codex idle. Disable its voice input for the test so the coordinator cannot accidentally wake it acoustically. Do not manually prompt Codex after sending.
2. The coordinator submits ONE fresh, harmless challenge through the private route. Save the returned bus message ID and send time. Example task: run `hostname` and `Get-Date -Format o`, then return the nonce, exact inbound bus ID, hostname, native session identity, timestamp, and actual command result.
3. Confirm three separately meaningful states: durable accepted/sent, actual Codex received/started, actual completion. Match the response to the nonce and ID. Check that execution occurred AFTER digital dispatch and in the intended native session.
4. If it fails to wake, inspect receiver logs and target mapping. Distinguish delivery, routing, wake invocation and execution. Reconcile the existing job; never blindly resend or create competing workers. Preserve the evidence and repair the first failing boundary.
5. Require two distinct fresh successful automatic round trips after the last relay/receiver change. Test sequentially, with no voice or manual pickup. Only progress when the complete digital round trip is proven.

#### Cold launch and visible-window acceptance

- A warm, open-session acknowledgment is not a cold launch. With the Windows desktop awake and logged in, establish that the native desktop process and its children actually exited (not merely that its window closed or moved to the tray). The independent receiver must be healthy before sending a fresh launch-only command.
- Use the supported, exact registered application activation target with the intended session link. The case had stable and beta versions registering the same protocol; the generic opener raised an app chooser. Targeting the correct stable app explicitly avoided that chooser without changing system defaults.
- Verify both the new desktop process and the intended visible window, then the actual task receipt. A hidden/background app can execute a wake check while showing no window. A process-only guard must not label that a successful visible launch. A separate supported restore/activation action may be necessary when the app is already running.
- Digital quit is a separate command type, not inferred from wake support. Require exact authenticated sender, session, freshness and single-use nonce, and normal application Quit with unsaved-work and approval prompts intact. A hidden window or refusal to inspect it is a failure, not a successful close. Forced termination is not graceful-quit proof; only separately perform it if the owner explicitly accepts the risk of losing unsaved work. Never stop the independent receiver, disrupt other apps or force a system reboot for this test.
- If the user requests a true cold-open, verify full exit, then one fresh signed open request. Do not repeat an expired or ambiguous request. The case demonstrated cold opens after complete manual/authorized fallback exits, not reliable unattended graceful digital quit.

### 4.4 Production test: make a new original Ableton project
Do not assume a wake-test receiver understands arbitrary production requests. In the case it initially accepted the signed notification but ignored it as a non-wake message. The actual fix was a **typed, narrowly allowlisted Ableton job intake** in the user-owned router: a fixed original-production profile, exact approved job ID, destination and session, single-use fresh nonce, authenticated allowed sender, five-minute claim window, durable job-ID deduplication, and separate start/completion/blocked receipts. Local native approval prompts stay intact. Never route arbitrary shell or general untrusted message text as commands. The recipient's implementation should verify its own authorization and syntax; the original private IDs are intentionally omitted.

Example conceptual template (not a universal Codex command):
```text
STUDIO-ABLETON-JOB job=<approved-unique-job-id> nonce=<fresh-random-nonce> session=<bound-session-id> profile=original-dubstep140
```

Obtain the exact supported syntax from the receiver owner. Test correct claims and negative/replay cases offline before one fresh real submission. Do not re-execute the older rejected free-text notification. The new job must use a fixed, user-approved brief. Send a new actionable job through the exact proven route, with Codex voice input still off. Suggested brief:

> On the authorized Windows workstation, use local Codex Computer Use to open Ableton Live. Create a separate new test project using original material: 140 BPM, bass-heavy dubstep, 16–32 bars, kick, snare, hats, sub and designed bass. Use stock Live devices or original samples. Keep tracks editable. Save the Live Set as `Dot - Studio Banger Test` in its own project folder. Collect all used media locally, play the arrangement, export a stereo mix if possible, and verify reopening. Preserve all prior and unsaved projects; stop only for a specific unavoidable native permission or unsaved-work decision. Return project path, file sizes, track list, playback and export evidence.

- Verify the *already-installed* Live application executable, not an install-helper, update prompt, or installer. Do not install/update/reinstall without separate owner authorization. The case initially selected an install-helper; a digital correction directed the executor to use the installed Live application. A job-correlated correction/cancellation path should preserve its original job identity; never release a competing job to fix a wrong launch target.
- Verify Live actually opened in the authorized session, a real .als was saved, and the new arrangement is visible. A script, WAV alone, or fabricated project file is not enough. A start receipt is recorded only after a real new Live Set exists; completion reports exact project/set/export paths, duration and verification results.
- Use Live's Collect All and Save workflow; make sure the project has the audio it needs without a network share. Include a dependency note if a non-stock plugin is used.
- Export a playable mix; verify duration and non-silent audio. Reopen the actual set and confirm tracks/samples persist.
- Keep a single executing owner. If a job stalls, inspect its real state and checkpoint before deciding whether it can resume. Do not overwrite or retry uncertain effects.

### 4.5 Make it repeatable
Maintain a route registry, receiver health check, durable job/ack store, bounded heartbeat and reconnect/retry logic for notifications, and one owner per execution lease. Record each job's identity, route, actual start/stop timestamps, failure/recovery, output and verification in a shared audit trail (the case uses Obsidian). A receipt on the bus is not evidence that the originating node wrote its own journal entry. Keep the sender/author and timestamps so a coordinator backfill can be distinguished from a native-node entry. On reboot or reconnection, retest with a harmless challenge, not a real music job. Different machines may need different native adapters; the message contract and verification requirements should stay the same.

### 4.6 Maintain this living Sherpa

- Keep one canonical handoff and its stable download URL; update it in place through version-controlled review rather than circulating conflicting copies.
- When a test changes the evidence, update the relevant procedure and acceptance checklist, bump the version, add a concise revision entry, and refresh the verification date only for demonstrated results.
- Open work: reliable normal digital Quit, visible restoration of a hidden app, startup after Windows logon, lower relay latency, native audit journaling, and saved-set reopen/sample-reference verification. Do not promote the overall document to verified merely because one subtest passes.
- Retain prior evidence when useful, distinguish failures and fallback actions from passes, and keep every update sanitized for public sharing.

## 5. Contradiction Notes & Reconciliations

| What looked like success | What the case actually showed |
|---|---|
| Windows SSH connected | Headless command access, not interactive Codex/Ableton control. |
| A generic Codex queue accepted a handoff | The target was wrong for the Windows receiver; manual retrieval was not automatic execution. |
| Message saved to disk | A stopped receiver and missing wake path prevented automatic pickup. |
| Receiver installed or signed HTTP request accepted | Still require local Codex acknowledgment and real harmless action. |
| A test executed and replied in chat | The return bus hop can fail independently. Persist the receipt and retry from an independent outbox. |
| Closing the window means Codex exited | It may remain running in the system tray. Require process exit and separately verify visible activation. |
| A cold launch shows a Windows app chooser | Two app editions may share a protocol. Use the correct supported application activation target. |
| Signed job delivered, marked non-wake | General tasks require an explicitly supported typed, authorized job handler. |
| Live installation helper runs | Wrong executable; open the already-installed Live app, not an installer. |
| A track is requested or generated outside Live | Not proof of a saved, editable Live Set and playable export. |

The working path required a correct signed route, supported native wake, independent receiver lifetime and durable outbox, exact app activation, and a typed production handler. None of these individually prove all the others. The private configuration is intentionally not included; the recipient must discover and verify its own supported interface.

## 6. Related Links & Dependencies

- [SherpaMD format specification](https://sherpamd.org/spec/)
- [OpenAI Codex repository and documentation](https://github.com/openai/codex)
- [Tailscale documentation](https://tailscale.com/kb)
- [Ableton Live manual](https://www.ableton.com/en/live-manual/)

Use version-matching official documentation and installed capabilities. The private job bus, relay, receiver and Codex integration are operator-specific; this document deliberately does not grant access or distribute credentials.

## 7. Verification & Audit Evidence

Sanitized case, observed 2026-12-31 UTC:
- Initial automatic local hostname/time challenge returned in 40 seconds. Later tests showed that a single success was insufficient: a lost acknowledgment, a process dying on app exit and an ambiguous activation target each broke repeatability.
- After a durable outbound receipt queue and receiver recovery tests, two distinct warm-session tests completed automatically in 37.215 and 38.117 seconds. Both matched native session, fresh nonce and actual local execution.
- Independent receiver survived real desktop-app exit with the same process/startup identity and a healthy listener. A generic protocol activation had opened an app chooser; the corrected explicit stable application launch produced a visible cold start and a matching automatic execution acknowledgment in 63.284 seconds. A second actual cold-open, after a complete tray exit, returned in 48.538 seconds. A third, after an explicitly authorized force-close fallback, returned in 65.115 seconds. The operator observed each of these visible app launches. These are open tests, not proof of reliable signed graceful quit.
- Two intervening "cold" requests returned acknowledgments in roughly 38 and 44 seconds yet produced no visible window; the same desktop main process had stayed running. The operator found it in the tray. Do not count such attempts as cold-open successes.
- A fresh typed original 140 BPM dubstep job went to the native session at 06:38:38 UTC, after installing and testing the fixed authorized profile. A correction directed the executor away from a wrong installer/helper. Native start status arrived at 06:42:30 UTC after a new set, and native completion status arrived at 06:44:32 UTC with exact saved .als path and stereo WAV export, duration 109.71 seconds (about 1 minute 50 seconds). The operator saw Ableton open and listened to the track. No protected song was specified or sourced. This proved digital job intake and native execution, not merely a message delivery.
- Independent read-only inspection confirmed a real final `.als`, six locally collected WAV sample files, and a playable-format stereo PCM WAV header (44.1 kHz, 16-bit, 109.714 seconds). The operator’s audible playback is confirmed. Full sample-reference resolution and GUI reopening of the saved set remain unverified. The shared Obsidian vault did not contain the native production record; bus receipts existed and a clearly labeled audit backfill was requested. Graceful digital quit remains unresolved; a separate, explicitly authorized force-close verified desktop processes absent and the listener still alive.
- All host/account identifiers, signing information, private endpoints, job/session IDs and personal project paths have been removed. This is an independently repeatable procedure, not an access grant.

Recipient acceptance checklist:
- [ ] Correct target and authenticated sender.
- [ ] A wrong sender, wrong target and replay are rejected.
- [ ] Nonce, message ID, session and actual command result match after two automatic warm wakes.
- [ ] Independent receiver survives full app exit without restart; durable outbox recovers missed ACK without duplicates.
- [ ] Cold launch produces a new process and visible correct app; warm-hidden restore is separate.
- [ ] Signed graceful quit proves full process exit, not window hiding; any force-close is recorded as separate authorized fallback.
- [ ] No manual/voice relay during the test.
- [ ] One explicitly allowlisted, deduplicated digitally triggered Ableton job yields one new saved Live Set; no installer.
- [ ] Playable mix, local sample collection, reopen verification and original projects preserved.
- [ ] Audit receipt saved; recovery/rollback documented.

## 8. Revision History

- 0.2.1 — 2026-12-31: Added independent project/export file checks, the shared-audit gap, and a maintenance checklist for future evidence-backed revisions.
- 0.2.0 — 2026-12-31: Added verified repeated warm/cold launches, independent receiver and durable outbox recovery, signed typed Ableton job completion with a 109.71-second export, and separate unresolved graceful-quit/reopen/audit tests. Still requires recipient-side independent reproduction.
- 0.1.0 — 2026-12-31: Sanitized the first verified private-network wake test and separated it from pending Ableton acceptance.
