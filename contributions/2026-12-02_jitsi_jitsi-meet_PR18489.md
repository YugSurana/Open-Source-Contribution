# [jitsi/jitsi-meet] PR #18489: fix(chat): prevent Escape in chat search from closing chat panel

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18489 — fix(chat): prevent Escape in chat search from closing chat panel](https://github.com/jitsi/jitsi-meet/pull/18489) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-02T15:55:22Z` |
| **Branches** | `fix/chat-search-escape` → `master` |
| **Diff Stats** | `+2` / `-0` across `1` file(s) |
| **Linked Issue(s)** | [#18488 — \[Bug\] Pressing Escape in chat search input closes the entire chat panel](https://github.com/jitsi/jitsi-meet/issues/18488) |

## AI Summary

- **The Problem (Issue):** Pressing the Escape key while focused on the chat search input incorrectly closes the entire chat panel instead of only dismissing the search bar. This occurs because the Escape keydown event bubbles up to the parent container and triggers the panel toggle action.
- **The Solution (PR):** The pull request updates `onSearchKeyDown` in `ChatHeader.tsx` to call both `e.preventDefault()` and `e.stopPropagation()` when the Escape key is pressed. This stops the event from propagating upward, ensuring that only the search bar is closed when requested.

## Code Changes

### `react/features/chat/components/web/ChatHeader.tsx`

#### Hunk 1 of 1 (`@@ -198,6 +198,8 @@`) — `function ChatHeader({ className, isCCTabEnabled, isPollsEnabled, onCancel: onCan`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">198 &#124;               e.preventDefault();&#10;199 &#124;               e.shiftKey ? onPrev() &#58; onNext();&#10;200 &#124;           } else if (e.key === 'Escape') {&#10;&#32;&#10;&#32;&#10;201 &#124;               onSearchClose();&#10;202 &#124;           }&#10;203 &#124;       }, &#91; onNext, onPrev, onSearchClose &#93;);</pre> | <pre lang="tsx">198 &#124;               e.preventDefault();&#10;199 &#124;               e.shiftKey ? onPrev() &#58; onNext();&#10;200 &#124;           } else if (e.key === 'Escape') {&#10;201 &#124; +             e.preventDefault();&#10;202 &#124; +             e.stopPropagation();&#10;203 &#124;               onSearchClose();&#10;204 &#124;           }&#10;205 &#124;       }, &#91; onNext, onPrev, onSearchClose &#93;);</pre> |

> **Why this change was made:** In `ChatHeader.tsx`, the `onSearchKeyDown` handler for the `'Escape'` key now invokes `e.preventDefault()` and `e.stopPropagation()` prior to executing `onSearchClose()`. This explicitly halts event bubbling upward to container-level listeners like `#sideToolbarContainer`. Consequently, pressing escape within the search input dismisses only the search bar instead of inadvertently triggering `onToggleChat()` to close the entire chat panel.

<details>
<summary>View Red/Green Color Diff for <code>react/features/chat/components/web/ChatHeader.tsx</code></summary>

```diff
diff --git a/react/features/chat/components/web/ChatHeader.tsx b/react/features/chat/components/web/ChatHeader.tsx
index 7773328181cd..ed35e0070a32 100644
--- a/react/features/chat/components/web/ChatHeader.tsx
+++ b/react/features/chat/components/web/ChatHeader.tsx
@@ -198,6 +198,8 @@ function ChatHeader({ className, isCCTabEnabled, isPollsEnabled, onCancel: onCan
             e.preventDefault();
             e.shiftKey ? onPrev() : onNext();
         } else if (e.key === 'Escape') {
+            e.preventDefault();
+            e.stopPropagation();
             onSearchClose();
         }
     }, [ onNext, onPrev, onSearchClose ]);
```

</details>

## Verbatim Discussion Thread

**[Issue #18488] @YugSurana:** *(2026-11-27T09:33:14Z)*

Hi maintainers! I've implemented the fix for this issue. Could someone please review PR https://github.com/jitsi/jitsi-meet/pull/18489 when available? Thanks for your time!

---

**[Review - APPROVED] @damencho:** *(2026-12-02T00:09:41Z)*

---

**[PR Comment] @damencho:** *(2026-12-02T00:10:01Z)*

ok to test
