# [jitsi/jitsi-meet] PR #18670: fix(virtual-background): revert previewed background when cancelling settings on fresh session

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18670 — fix(virtual-background): revert previewed background when cancelling settings on fresh session](https://github.com/jitsi/jitsi-meet/pull/18670) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-15T00:06:21Z` |
| **Branches** | `fix/virtual-background-cancel-reset` → `master` |
| **Diff Stats** | `+175` / `-15` across `2` file(s) |
| **Linked Issue(s)** | _None linked_ |

## AI Summary

- **The Problem (Issue):** In a fresh session without saved settings, previewing a virtual background and clicking cancel fails to revert the changes. Consequently, the previewed background remains selected upon reopening settings and incorrectly applies to the video after reloading the page.
- **The Solution (PR):** Updated `submitVirtualBackgroundTab` to correctly trigger a revert on cancel when a thumbnail or background effect is currently active, even if initial options are empty. It now explicitly passes `backgroundEffectEnabled: false` to clear Redux and local storage, and includes new unit tests covering various cancellation scenarios.

## Code Changes

### `react/features/settings/actions.web.test.ts`

#### Hunk 1 of 4 (`@@ -2,9 +2,13 @@`) — `import { beforeEach, describe, expect, it, vi } from 'vitest';`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript"> 2 &#124;   &#10; 3 &#124;   import { silentLogout } from '../authentication/actions.web';&#10; 4 &#124;   import { setJWT } from '../base/jwt/actions';&#10;&#32;&#10;&#32;&#10; 5 &#124;   import { hideNotification, showErrorNotification } from '../notifications/actions';&#10;&#32;&#10;&#32;&#10; 6 &#124;   &#10; 7 &#124; - import { openLogoutDialog } from './actions.web';&#10; 8 &#124;   &#10; 9 &#124;   // Keep the import graph away from the dialogs, the conference and i18n, which need a running app.&#10;10 &#124;   vi.mock('../authentication/actions.web', () =&gt; ({ silentLogout&#58; vi.fn() }));</pre> | <pre lang="typescript"> 2 &#124;   &#10; 3 &#124;   import { silentLogout } from '../authentication/actions.web';&#10; 4 &#124;   import { setJWT } from '../base/jwt/actions';&#10; 5 &#124; + import { updateSettings } from '../base/settings/actions';&#10; 6 &#124; + import { getLocalVideoTrack } from '../base/tracks/functions.web';&#10; 7 &#124;   import { hideNotification, showErrorNotification } from '../notifications/actions';&#10; 8 &#124; + import { toggleBackgroundEffect } from '../virtual-background/actions';&#10; 9 &#124; + import virtualBackgroundLogger from '../virtual-background/logger';&#10;10 &#124;   &#10;11 &#124; + import { openLogoutDialog, submitVirtualBackgroundTab } from './actions.web';&#10;12 &#124;   &#10;13 &#124;   // Keep the import graph away from the dialogs, the conference and i18n, which need a running app.&#10;14 &#124;   vi.mock('../authentication/actions.web', () =&gt; ({ silentLogout&#58; vi.fn() }));</pre> |

> **Why this change was made:** The unit test file `react/features/settings/actions.web.test.ts` was updated to import necessary tracking, settings, and virtual background dependencies alongside `submitVirtualBackgroundTab` to support comprehensive test coverage for the dialog cancellation logic. These imports allow the test suite to properly mock Redux state interactions and verify that `toggleBackgroundEffect` and `updateSettings` are called correctly when settings changes are accepted or discarded.

#### Hunk 2 of 4 (`@@ -18,8 +22,10 @@`) — `vi.mock('../base/i18n/i18next', () => ({ default: {} }));`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">18 &#124;   vi.mock('../base/jwt/actions', () =&gt; ({ setJWT&#58; vi.fn(() =&gt; ({ type&#58; 'SET&#95;JWT' })) }));&#10;19 &#124;   vi.mock('../base/lib-jitsi-meet', () =&gt; ({ browser&#58; { isElectron&#58; () =&gt; false } }));&#10;20 &#124;   vi.mock('../base/participants/functions', () =&gt; ({}));&#10;21 &#124; - vi.mock('../base/settings/actions', () =&gt; ({}));&#10;22 &#124; - vi.mock('../base/tracks/functions.web', () =&gt; ({}));&#10;&#32;&#10;&#32;&#10;23 &#124;   vi.mock('../follow-me/actions', () =&gt; ({}));&#10;24 &#124;   vi.mock('../keyboard-shortcuts/actions', () =&gt; ({}));&#10;25 &#124;   vi.mock('../notifications/actions', () =&gt; {</pre> | <pre lang="typescript">22 &#124;   vi.mock('../base/jwt/actions', () =&gt; ({ setJWT&#58; vi.fn(() =&gt; ({ type&#58; 'SET&#95;JWT' })) }));&#10;23 &#124;   vi.mock('../base/lib-jitsi-meet', () =&gt; ({ browser&#58; { isElectron&#58; () =&gt; false } }));&#10;24 &#124;   vi.mock('../base/participants/functions', () =&gt; ({}));&#10;25 &#124; + vi.mock('../base/settings/actions', () =&gt; ({&#10;26 &#124; +     updateSettings&#58; vi.fn(settings =&gt; ({ settings, type&#58; 'UPDATE&#95;SETTINGS' }))&#10;27 &#124; + }));&#10;28 &#124; + vi.mock('../base/tracks/functions.web', () =&gt; ({ getLocalVideoTrack&#58; vi.fn() }));&#10;29 &#124;   vi.mock('../follow-me/actions', () =&gt; ({}));&#10;30 &#124;   vi.mock('../keyboard-shortcuts/actions', () =&gt; ({}));&#10;31 &#124;   vi.mock('../notifications/actions', () =&gt; {</pre> |

> **Why this change was made:** The test file mocks `updateSettings` and `getLocalVideoTrack` to provide the necessary dependencies for testing virtual background state changes. These mocks allow the unit tests to properly simulate the settings action dispatches and track interactions when verifying the cancel behavior during a fresh session.

#### Hunk 3 of 4 (`@@ -28,8 +34,10 @@`) — `vi.mock('../notifications/actions', () => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">28 &#124;           showErrorNotification&#58; vi.fn(props =&gt; ({ type&#58; 'SHOW&#95;NOTIFICATION', props }))&#10;29 &#124;       };&#10;30 &#124;   });&#10;31 &#124; - vi.mock('../virtual-background/actions', () =&gt; ({}));&#10;32 &#124; - vi.mock('../virtual-background/logger', () =&gt; ({ default&#58; {} }));&#10;&#32;&#10;&#32;&#10;33 &#124;   vi.mock('./components/web/LogoutDialog', () =&gt; ({ default&#58; () =&gt; null }));&#10;34 &#124;   vi.mock('./components/web/SettingsDialog', () =&gt; ({ default&#58; () =&gt; null }));&#10;35 &#124;   vi.mock('./functions.web', () =&gt; ({}));</pre> | <pre lang="typescript">34 &#124;           showErrorNotification&#58; vi.fn(props =&gt; ({ type&#58; 'SHOW&#95;NOTIFICATION', props }))&#10;35 &#124;       };&#10;36 &#124;   });&#10;37 &#124; + vi.mock('../virtual-background/actions', () =&gt; ({&#10;38 &#124; +     toggleBackgroundEffect&#58; vi.fn((options, track) =&gt; ({ options, track, type&#58; 'TOGGLE&#95;BACKGROUND&#95;EFFECT' }))&#10;39 &#124; + }));&#10;40 &#124; + vi.mock('../virtual-background/logger', () =&gt; ({ default&#58; { info&#58; vi.fn() } }));&#10;41 &#124;   vi.mock('./components/web/LogoutDialog', () =&gt; ({ default&#58; () =&gt; null }));&#10;42 &#124;   vi.mock('./components/web/SettingsDialog', () =&gt; ({ default&#58; () =&gt; null }));&#10;43 &#124;   vi.mock('./functions.web', () =&gt; ({}));</pre> |

> **Why this change was made:** The test suite was updated to mock `toggleBackgroundEffect` from `../virtual-background/actions` and provide a logger stub so that unit tests can properly verify virtual background actions dispatched during settings submission and cancellation. This enables comprehensive testing of the newly added cancel logic across fresh sessions and existing states without relying on unmocked external modules.

#### Hunk 4 of 4 (`@@ -132,3 +140,147 @@`) — `describe('openLogoutDialog with inline token authentication', () => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">132 &#124;           expect(hideNotification).toHaveBeenCalledTimes(1);&#10;133 &#124;       });&#10;134 &#124;   });&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="typescript">140 &#124;           expect(hideNotification).toHaveBeenCalledTimes(1);&#10;141 &#124;       });&#10;142 &#124;   });&#10;143 &#124; + &#10;144 &#124; + describe('submitVirtualBackgroundTab', () =&gt; {&#10;145 &#124; +     const mockTrack = { id&#58; 'local-video-track' };&#10;146 &#124; +     const dispatch = vi.fn(action =&gt; Promise.resolve(action));&#10;147 &#124; + &#10;148 &#124; +     beforeEach(() =&gt; {&#10;149 &#124; +         vi.clearAllMocks();&#10;150 &#124; +         vi.mocked(getLocalVideoTrack).mockReturnValue({ jitsiTrack&#58; mockTrack } as any);&#10;151 &#124; +     });&#10;152 &#124; + &#10;153 &#124; +     it('reverts a previewed background when cancelling on a fresh session', async () =&gt; {&#10;154 &#124; +         const getState = vi.fn().mockReturnValue({&#10;155 &#124; +             'features/base/settings'&#58; { localFlipX&#58; true },&#10;156 &#124; +             'features/base/tracks'&#58; &#91;&#93;,&#10;157 &#124; +             'features/virtual-background'&#58; {&#10;158 &#124; +                 backgroundEffectEnabled&#58; true,&#10;159 &#124; +                 backgroundType&#58; 'blur',&#10;160 &#124; +                 blurValue&#58; 25,&#10;161 &#124; +                 selectedThumbnail&#58; 'blur'&#10;162 &#124; +             }&#10;163 &#124; +         });&#10;164 &#124; + &#10;165 &#124; +         await submitVirtualBackgroundTab({ options&#58; {} }, true)(dispatch as any, getState as any);&#10;166 &#124; + &#10;167 &#124; +         expect(toggleBackgroundEffect).toHaveBeenCalledTimes(1);&#10;168 &#124; +         expect(toggleBackgroundEffect).toHaveBeenCalledWith({}, mockTrack);&#10;169 &#124; +         expect(updateSettings).not.toHaveBeenCalled();&#10;170 &#124; +         expect(virtualBackgroundLogger.info).not.toHaveBeenCalled();&#10;171 &#124; +     });&#10;172 &#124; + &#10;173 &#124; +     it('does nothing when cancelling on a fresh session without previewing any background', async () =&gt; {&#10;174 &#124; +         const getState = vi.fn().mockReturnValue({&#10;175 &#124; +             'features/base/settings'&#58; { localFlipX&#58; true },&#10;176 &#124; +             'features/base/tracks'&#58; &#91;&#93;,&#10;177 &#124; +             'features/virtual-background'&#58; {}&#10;178 &#124; +         });&#10;179 &#124; + &#10;180 &#124; +         await submitVirtualBackgroundTab({ options&#58; {} }, true)(dispatch as any, getState as any);&#10;181 &#124; + &#10;182 &#124; +         expect(toggleBackgroundEffect).not.toHaveBeenCalled();&#10;183 &#124; +         expect(updateSettings).not.toHaveBeenCalled();&#10;184 &#124; +     });&#10;185 &#124; + &#10;186 &#124; +     it('does nothing when cancelling without touching the tab and an API-set background is active', async () =&gt; {&#10;187 &#124; +         const apiBackground = {&#10;188 &#124; +             backgroundEffectEnabled&#58; true,&#10;189 &#124; +             backgroundType&#58; 'image',&#10;190 &#124; +             virtualSource&#58; 'https&#58;//example.com/background.jpg'&#10;191 &#124; +         };&#10;192 &#124; +         const getState = vi.fn().mockReturnValue({&#10;193 &#124; +             'features/base/settings'&#58; { localFlipX&#58; true },&#10;194 &#124; +             'features/base/tracks'&#58; &#91;&#93;,&#10;195 &#124; +             'features/virtual-background'&#58; { ...apiBackground }&#10;196 &#124; +         });&#10;197 &#124; + &#10;198 &#124; +         await submitVirtualBackgroundTab({ options&#58; apiBackground }, true)(dispatch as any, getState as any);&#10;199 &#124; + &#10;200 &#124; +         expect(toggleBackgroundEffect).not.toHaveBeenCalled();&#10;201 &#124; +         expect(updateSettings).not.toHaveBeenCalled();&#10;202 &#124; +     });&#10;203 &#124; + &#10;204 &#124; +     it('restores an API-set background when cancelling after previewing another background', async () =&gt; {&#10;205 &#124; +         const apiBackground = {&#10;206 &#124; +             backgroundEffectEnabled&#58; true,&#10;207 &#124; +             backgroundType&#58; 'image',&#10;208 &#124; +             virtualSource&#58; 'https&#58;//example.com/background.jpg'&#10;209 &#124; +         };&#10;210 &#124; +         const getState = vi.fn().mockReturnValue({&#10;211 &#124; +             'features/base/settings'&#58; { localFlipX&#58; true },&#10;212 &#124; +             'features/base/tracks'&#58; &#91;&#93;,&#10;213 &#124; +             'features/virtual-background'&#58; {&#10;214 &#124; +                 backgroundEffectEnabled&#58; true,&#10;215 &#124; +                 backgroundType&#58; 'blur',&#10;216 &#124; +                 blurValue&#58; 25,&#10;217 &#124; +                 selectedThumbnail&#58; 'blur'&#10;218 &#124; +             }&#10;219 &#124; +         });&#10;220 &#124; + &#10;221 &#124; +         await submitVirtualBackgroundTab({ options&#58; apiBackground }, true)(dispatch as any, getState as any);&#10;222 &#124; + &#10;223 &#124; +         expect(toggleBackgroundEffect).toHaveBeenCalledTimes(1);&#10;224 &#124; +         expect(toggleBackgroundEffect).toHaveBeenCalledWith(apiBackground, mockTrack);&#10;225 &#124; +         expect(updateSettings).not.toHaveBeenCalled();&#10;226 &#124; +     });&#10;227 &#124; + &#10;228 &#124; +     it('restores the previously saved background when cancelling after previewing another', async () =&gt; {&#10;229 &#124; +         const previousOptions = {&#10;230 &#124; +             backgroundEffectEnabled&#58; true,&#10;231 &#124; +             backgroundType&#58; 'blur',&#10;232 &#124; +             blurValue&#58; 25,&#10;233 &#124; +             selectedThumbnail&#58; 'blur'&#10;234 &#124; +         };&#10;235 &#124; +         const getState = vi.fn().mockReturnValue({&#10;236 &#124; +             'features/base/settings'&#58; { localFlipX&#58; true },&#10;237 &#124; +             'features/base/tracks'&#58; &#91;&#93;,&#10;238 &#124; +             'features/virtual-background'&#58; {&#10;239 &#124; +                 backgroundEffectEnabled&#58; true,&#10;240 &#124; +                 backgroundType&#58; 'image',&#10;241 &#124; +                 selectedThumbnail&#58; '1',&#10;242 &#124; +                 virtualSource&#58; 'images/virtual-background/background-1.jpg'&#10;243 &#124; +             }&#10;244 &#124; +         });&#10;245 &#124; + &#10;246 &#124; +         await submitVirtualBackgroundTab({ options&#58; previousOptions }, true)(dispatch as any, getState as any);&#10;247 &#124; + &#10;248 &#124; +         expect(toggleBackgroundEffect).toHaveBeenCalledTimes(1);&#10;249 &#124; +         expect(toggleBackgroundEffect).toHaveBeenCalledWith(previousOptions, mockTrack);&#10;250 &#124; +         expect(updateSettings).not.toHaveBeenCalled();&#10;251 &#124; +     });&#10;252 &#124; + &#10;253 &#124; +     it('applies the selected background and updates localFlipX on submit', async () =&gt; {&#10;254 &#124; +         const selectedOptions = {&#10;255 &#124; +             backgroundEffectEnabled&#58; true,&#10;256 &#124; +             backgroundType&#58; 'blur',&#10;257 &#124; +             blurValue&#58; 25,&#10;258 &#124; +             selectedThumbnail&#58; 'blur'&#10;259 &#124; +         };&#10;260 &#124; +         const getState = vi.fn().mockReturnValue({&#10;261 &#124; +             'features/base/settings'&#58; { localFlipX&#58; false },&#10;262 &#124; +             'features/base/tracks'&#58; &#91;&#93;,&#10;263 &#124; +             'features/virtual-background'&#58; selectedOptions&#10;264 &#124; +         });&#10;265 &#124; + &#10;266 &#124; +         await submitVirtualBackgroundTab({ options&#58; selectedOptions })(dispatch as any, getState as any);&#10;267 &#124; + &#10;268 &#124; +         expect(toggleBackgroundEffect).toHaveBeenCalledTimes(1);&#10;269 &#124; +         expect(toggleBackgroundEffect).toHaveBeenCalledWith(selectedOptions, mockTrack);&#10;270 &#124; +         expect(updateSettings).toHaveBeenCalledWith({ localFlipX&#58; false });&#10;271 &#124; +         expect(virtualBackgroundLogger.info).toHaveBeenCalledTimes(1);&#10;272 &#124; +     });&#10;273 &#124; + &#10;274 &#124; +     it('does nothing on submit when no background was selected', async () =&gt; {&#10;275 &#124; +         const getState = vi.fn().mockReturnValue({&#10;276 &#124; +             'features/base/settings'&#58; { localFlipX&#58; true },&#10;277 &#124; +             'features/base/tracks'&#58; &#91;&#93;,&#10;278 &#124; +             'features/virtual-background'&#58; {}&#10;279 &#124; +         });&#10;280 &#124; + &#10;281 &#124; +         await submitVirtualBackgroundTab({ options&#58; {} })(dispatch as any, getState as any);&#10;282 &#124; + &#10;283 &#124; +         expect(toggleBackgroundEffect).not.toHaveBeenCalled();&#10;284 &#124; +         expect(updateSettings).not.toHaveBeenCalled();&#10;285 &#124; +     });&#10;286 &#124; + });</pre> |

> **Why this change was made:** This code hunk adds a comprehensive suite of unit tests for the `submitVirtualBackgroundTab` action using Vitest. The tests mock local video tracks and Redux state to verify that virtual background previews are correctly reverted when a user cancels the settings dialog on a fresh session or after changing selections, while ensuring unchanged tabs or untouched states trigger no unnecessary updates.

<details>
<summary>View Red/Green Color Diff for <code>react/features/settings/actions.web.test.ts</code></summary>

```diff
diff --git a/react/features/settings/actions.web.test.ts b/react/features/settings/actions.web.test.ts
index e113c6f4c02e..fc94f8c7e59d 100644
--- a/react/features/settings/actions.web.test.ts
+++ b/react/features/settings/actions.web.test.ts
@@ -2,9 +2,13 @@ import { beforeEach, describe, expect, it, vi } from 'vitest';
 
 import { silentLogout } from '../authentication/actions.web';
 import { setJWT } from '../base/jwt/actions';
+import { updateSettings } from '../base/settings/actions';
+import { getLocalVideoTrack } from '../base/tracks/functions.web';
 import { hideNotification, showErrorNotification } from '../notifications/actions';
+import { toggleBackgroundEffect } from '../virtual-background/actions';
+import virtualBackgroundLogger from '../virtual-background/logger';
 
-import { openLogoutDialog } from './actions.web';
+import { openLogoutDialog, submitVirtualBackgroundTab } from './actions.web';
 
 // Keep the import graph away from the dialogs, the conference and i18n, which need a running app.
 vi.mock('../authentication/actions.web', () => ({ silentLogout: vi.fn() }));
@@ -18,8 +22,10 @@ vi.mock('../base/i18n/i18next', () => ({ default: {} }));
 vi.mock('../base/jwt/actions', () => ({ setJWT: vi.fn(() => ({ type: 'SET_JWT' })) }));
 vi.mock('../base/lib-jitsi-meet', () => ({ browser: { isElectron: () => false } }));
 vi.mock('../base/participants/functions', () => ({}));
-vi.mock('../base/settings/actions', () => ({}));
-vi.mock('../base/tracks/functions.web', () => ({}));
+vi.mock('../base/settings/actions', () => ({
+    updateSettings: vi.fn(settings => ({ settings, type: 'UPDATE_SETTINGS' }))
+}));
+vi.mock('../base/tracks/functions.web', () => ({ getLocalVideoTrack: vi.fn() }));
 vi.mock('../follow-me/actions', () => ({}));
 vi.mock('../keyboard-shortcuts/actions', () => ({}));
 vi.mock('../notifications/actions', () => {
@@ -28,8 +34,10 @@ vi.mock('../notifications/actions', () => {
         showErrorNotification: vi.fn(props => ({ type: 'SHOW_NOTIFICATION', props }))
     };
 });
-vi.mock('../virtual-background/actions', () => ({}));
-vi.mock('../virtual-background/logger', () => ({ default: {} }));
+vi.mock('../virtual-background/actions', () => ({
+    toggleBackgroundEffect: vi.fn((options, track) => ({ options, track, type: 'TOGGLE_BACKGROUND_EFFECT' }))
+}));
+vi.mock('../virtual-background/logger', () => ({ default: { info: vi.fn() } }));
 vi.mock('./components/web/LogoutDialog', () => ({ default: () => null }));
 vi.mock('./components/web/SettingsDialog', () => ({ default: () => null }));
 vi.mock('./functions.web', () => ({}));
@@ -132,3 +140,147 @@ describe('openLogoutDialog with inline token authentication', () => {
         expect(hideNotification).toHaveBeenCalledTimes(1);
     });
 });
+
+describe('submitVirtualBackgroundTab', () => {
+    const mockTrack = { id: 'local-video-track' };
+    const dispatch = vi.fn(action => Promise.resolve(action));
+
+    beforeEach(() => {
+        vi.clearAllMocks();
+        vi.mocked(getLocalVideoTrack).mockReturnValue({ jitsiTrack: mockTrack } as any);
+    });
+
+    it('reverts a previewed background when cancelling on a fresh session', async () => {
+        const getState = vi.fn().mockReturnValue({
+            'features/base/settings': { localFlipX: true },
+            'features/base/tracks': [],
+            'features/virtual-background': {
+                backgroundEffectEnabled: true,
+                backgroundType: 'blur',
+                blurValue: 25,
+                selectedThumbnail: 'blur'
+            }
+        });
+
+        await submitVirtualBackgroundTab({ options: {} }, true)(dispatch as any, getState as any);
+
+        expect(toggleBackgroundEffect).toHaveBeenCalledTimes(1);
+        expect(toggleBackgroundEffect).toHaveBeenCalledWith({}, mockTrack);
+        expect(updateSettings).not.toHaveBeenCalled();
+        expect(virtualBackgroundLogger.info).not.toHaveBeenCalled();
+    });
+
+    it('does nothing when cancelling on a fresh session without previewing any background', async () => {
+        const getState = vi.fn().mockReturnValue({
+            'features/base/settings': { localFlipX: true },
+            'features/base/tracks': [],
+            'features/virtual-background': {}
+        });
+
+        await submitVirtualBackgroundTab({ options: {} }, true)(dispatch as any, getState as any);
+
+        expect(toggleBackgroundEffect).not.toHaveBeenCalled();
+        expect(updateSettings).not.toHaveBeenCalled();
+    });
+
+    it('does nothing when cancelling without touching the tab and an API-set background is active', async () => {
+        const apiBackground = {
+            backgroundEffectEnabled: true,
+            backgroundType: 'image',
+            virtualSource: 'https://example.com/background.jpg'
+        };
+        const getState = vi.fn().mockReturnValue({
+            'features/base/settings': { localFlipX: true },
+            'features/base/tracks': [],
+            'features/virtual-background': { ...apiBackground }
+        });
+
+        await submitVirtualBackgroundTab({ options: apiBackground }, true)(dispatch as any, getState as any);
+
+        expect(toggleBackgroundEffect).not.toHaveBeenCalled();
+        expect(updateSettings).not.toHaveBeenCalled();
+    });
+
+    it('restores an API-set background when cancelling after previewing another background', async () => {
+        const apiBackground = {
+            backgroundEffectEnabled: true,
+            backgroundType: 'image',
+            virtualSource: 'https://example.com/background.jpg'
+        };
+        const getState = vi.fn().mockReturnValue({
+            'features/base/settings': { localFlipX: true },
+            'features/base/tracks': [],
+            'features/virtual-background': {
+                backgroundEffectEnabled: true,
+                backgroundType: 'blur',
+                blurValue: 25,
+                selectedThumbnail: 'blur'
+            }
+        });
+
+        await submitVirtualBackgroundTab({ options: apiBackground }, true)(dispatch as any, getState as any);
+
+        expect(toggleBackgroundEffect).toHaveBeenCalledTimes(1);
+        expect(toggleBackgroundEffect).toHaveBeenCalledWith(apiBackground, mockTrack);
+        expect(updateSettings).not.toHaveBeenCalled();
+    });
+
+    it('restores the previously saved background when cancelling after previewing another', async () => {
+        const previousOptions = {
+            backgroundEffectEnabled: true,
+            backgroundType: 'blur',
+            blurValue: 25,
+            selectedThumbnail: 'blur'
+        };
+        const getState = vi.fn().mockReturnValue({
+            'features/base/settings': { localFlipX: true },
+            'features/base/tracks': [],
+            'features/virtual-background': {
+                backgroundEffectEnabled: true,
+                backgroundType: 'image',
+                selectedThumbnail: '1',
+                virtualSource: 'images/virtual-background/background-1.jpg'
+            }
+        });
+
+        await submitVirtualBackgroundTab({ options: previousOptions }, true)(dispatch as any, getState as any);
+
+        expect(toggleBackgroundEffect).toHaveBeenCalledTimes(1);
+        expect(toggleBackgroundEffect).toHaveBeenCalledWith(previousOptions, mockTrack);
+        expect(updateSettings).not.toHaveBeenCalled();
+    });
+
+    it('applies the selected background and updates localFlipX on submit', async () => {
+        const selectedOptions = {
+            backgroundEffectEnabled: true,
+            backgroundType: 'blur',
+            blurValue: 25,
+            selectedThumbnail: 'blur'
+        };
+        const getState = vi.fn().mockReturnValue({
+            'features/base/settings': { localFlipX: false },
+            'features/base/tracks': [],
+            'features/virtual-background': selectedOptions
+        });
+
+        await submitVirtualBackgroundTab({ options: selectedOptions })(dispatch as any, getState as any);
+
+        expect(toggleBackgroundEffect).toHaveBeenCalledTimes(1);
+        expect(toggleBackgroundEffect).toHaveBeenCalledWith(selectedOptions, mockTrack);
+        expect(updateSettings).toHaveBeenCalledWith({ localFlipX: false });
+        expect(virtualBackgroundLogger.info).toHaveBeenCalledTimes(1);
+    });
+
+    it('does nothing on submit when no background was selected', async () => {
+        const getState = vi.fn().mockReturnValue({
+            'features/base/settings': { localFlipX: true },
+            'features/base/tracks': [],
+            'features/virtual-background': {}
+        });
+
+        await submitVirtualBackgroundTab({ options: {} })(dispatch as any, getState as any);
+
+        expect(toggleBackgroundEffect).not.toHaveBeenCalled();
+        expect(updateSettings).not.toHaveBeenCalled();
+    });
+});
```

</details>

### `react/features/settings/actions.web.ts`

#### Hunk 1 of 2 (`@@ -1,4 +1,4 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">1 &#124; - import { batch } from 'react-redux';&#10;2 &#124;   &#10;3 &#124;   import { IStore } from '../app/types';&#10;4 &#124;   import { silentLogout } from '../authentication/actions.web';</pre> | <pre lang="typescript">1 &#124; + import { batch, shallowEqual } from 'react-redux';&#10;2 &#124;   &#10;3 &#124;   import { IStore } from '../app/types';&#10;4 &#124;   import { silentLogout } from '../authentication/actions.web';</pre> |

> **Why this change was made:** The module import for `shallowEqual` was added from `react-redux` to support state comparison checks when determining whether virtual background settings need to be reverted. This utility enables precise verification of option changes without unnecessarily triggering store updates during dialog closure.

#### Hunk 2 of 2 (`@@ -440,19 +440,27 @@`) — `export function submitVirtualBackgroundTab(newState: any, isCancel = false) {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">440 &#124;           const track = getLocalVideoTrack(state&#91;'features/base/tracks'&#93;)?.jitsiTrack;&#10;441 &#124;           const { localFlipX } = state&#91;'features/base/settings'&#93;;&#10;442 &#124;   &#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;443 &#124;           if (newState.options?.selectedThumbnail) {&#10;444 &#124;               await dispatch(toggleBackgroundEffect(newState.options, track));&#10;445 &#124;   &#10;446 &#124; -             if (!isCancel) {&#10;447 &#124; -                 // Set x scale to default value.&#10;448 &#124; -                 dispatch(updateSettings({&#10;449 &#124; -                     localFlipX&#10;450 &#124; -                 }));&#10;451 &#124;   &#10;452 &#124; -                 virtualBackgroundLogger.info(&#96;Virtual background type&#58; '${&#10;453 &#124; -                     typeof newState.options.backgroundType === 'undefined'&#10;454 &#124; -                         ? 'none' &#58; newState.options.backgroundType}' applied!&#96;);&#10;455 &#124; -             }&#10;456 &#124;           }&#10;457 &#124;       };&#10;458 &#124;   }</pre> | <pre lang="typescript">440 &#124;           const track = getLocalVideoTrack(state&#91;'features/base/tracks'&#93;)?.jitsiTrack;&#10;441 &#124;           const { localFlipX } = state&#91;'features/base/settings'&#93;;&#10;442 &#124;   &#10;443 &#124; +         if (isCancel) {&#10;444 &#124; +             const initial = newState.options ?? {};&#10;445 &#124; + &#10;446 &#124; +             if (!shallowEqual(initial, state&#91;'features/virtual-background'&#93;)) {&#10;447 &#124; +                 await dispatch(toggleBackgroundEffect(initial, track));&#10;448 &#124; +             }&#10;449 &#124; + &#10;450 &#124; +             return;&#10;451 &#124; +         }&#10;452 &#124; + &#10;453 &#124;           if (newState.options?.selectedThumbnail) {&#10;454 &#124;               await dispatch(toggleBackgroundEffect(newState.options, track));&#10;455 &#124;   &#10;456 &#124; +             // Set x scale to default value.&#10;457 &#124; +             dispatch(updateSettings({&#10;458 &#124; +                 localFlipX&#10;459 &#124; +             }));&#10;&#32;&#10;460 &#124;   &#10;461 &#124; +             virtualBackgroundLogger.info(&#96;Virtual background type&#58; '${&#10;462 &#124; +                 typeof newState.options.backgroundType === 'undefined'&#10;463 &#124; +                     ? 'none' &#58; newState.options.backgroundType}' applied!&#96;);&#10;&#32;&#10;464 &#124;           }&#10;465 &#124;       };&#10;466 &#124;   }</pre> |

> **Why this change was made:** In `submitVirtualBackgroundTab`, an explicit `isCancel` branch was added to compare the initial options against the current `features/virtual-background` Redux state using `shallowEqual`. When a preview diverges from the starting state during cancellation, `toggleBackgroundEffect` is invoked with the initial options to properly clear unintended local storage and video track modifications. This approach avoids prematurely skipping cancellation logic on fresh sessions where `newState.options.selectedThumbnail` would otherwise be undefined.

<details>
<summary>View Red/Green Color Diff for <code>react/features/settings/actions.web.ts</code></summary>

```diff
diff --git a/react/features/settings/actions.web.ts b/react/features/settings/actions.web.ts
index 98281b4652e8..2bba832a5194 100644
--- a/react/features/settings/actions.web.ts
+++ b/react/features/settings/actions.web.ts
@@ -1,4 +1,4 @@
-import { batch } from 'react-redux';
+import { batch, shallowEqual } from 'react-redux';
 
 import { IStore } from '../app/types';
 import { silentLogout } from '../authentication/actions.web';
@@ -440,19 +440,27 @@ export function submitVirtualBackgroundTab(newState: any, isCancel = false) {
         const track = getLocalVideoTrack(state['features/base/tracks'])?.jitsiTrack;
         const { localFlipX } = state['features/base/settings'];
 
+        if (isCancel) {
+            const initial = newState.options ?? {};
+
+            if (!shallowEqual(initial, state['features/virtual-background'])) {
+                await dispatch(toggleBackgroundEffect(initial, track));
+            }
+
+            return;
+        }
+
         if (newState.options?.selectedThumbnail) {
             await dispatch(toggleBackgroundEffect(newState.options, track));
 
-            if (!isCancel) {
-                // Set x scale to default value.
-                dispatch(updateSettings({
-                    localFlipX
-                }));
+            // Set x scale to default value.
+            dispatch(updateSettings({
+                localFlipX
+            }));
 
-                virtualBackgroundLogger.info(`Virtual background type: '${
-                    typeof newState.options.backgroundType === 'undefined'
-                        ? 'none' : newState.options.backgroundType}' applied!`);
-            }
+            virtualBackgroundLogger.info(`Virtual background type: '${
+                typeof newState.options.backgroundType === 'undefined'
+                    ? 'none' : newState.options.backgroundType}' applied!`);
         }
     };
 }
```

</details>

## Verbatim Discussion Thread

**[PR Comment] @YugSurana:** *(2026-12-10T16:28:03Z)*

hi @damencho , just checking in on this PR whenever you have a moment to take a look. Let me know if you'd like me to tweak anything!

---

**[Review - COMMENTED] @damencho:** *(2026-12-11T23:31:05Z)*

Thanks for this. It fixes the fresh-session case, but it changes behaviour for a background set through the external API.

**Cancelling Settings now removes a background set with `setVirtualBackground`**

The new check asks whether the current state has *something* set. It does not ask whether the state changed since the dialog opened:

```ts
const shouldRevertOnCancel = isCancel
    && Boolean(currentOptions?.selectedThumbnail || currentOptions?.backgroundEffectEnabled);
```

The `set-virtual-background` command (`modules/API/API.js`) sets `{ backgroundEffectEnabled: enabled, backgroundType: IMAGE, virtualSource }` with no `selectedThumbnail`. `DialogWithTabs` runs every tab's `cancel` on Cancel, X or Escape, even for tabs the user never opened. So:

1. The embedder calls `api.setVirtualBackground(true, url)`.
2. The user opens Settings for something else (for example the audio device) and closes it without saving.
3. `shouldRevertOnCancel` is true, so `toggleBackgroundEffect({ backgroundEffectEnabled: false }, track)` removes the background from the camera and from `localStorage`.

On master this does nothing. A test with the same captured and current state (`backgroundEffectEnabled: true`, `backgroundType: 'image'`, a `virtualSource`, no `selectedThumbnail`) and `isCancel = true` gets one `toggleBackgroundEffect` call on this branch.

**Suggestion:** revert when the state differs from the options captured when the dialog opened:

```ts
if (isCancel) {
    const initial = newState.options ?? {};

    if (!shallowEqual(initial, currentOptions)) { // or compare the IVirtualBackground fields
        await dispatch(toggleBackgroundEffect(initial, track));
    }

    return;
}
```

- `toggleBackgroundEffect({})` already clears the effect (its `else` branch calls `setEffect(undefined)` and `backgroundEnabled(false)`), so the `{ backgroundEffectEnabled: false }` substitute is not needed.
- It also restores an API-set image when the user previews Blur and then cancels. Today that ends with Blur (master) or no background (this branch).
- When nothing changed, the camera track is not touched.

Please also add a test for "cancel without touching the tab, `backgroundEffectEnabled: true` and no `selectedThumbnail`", which would cover this case.


---

**[PR Comment] @YugSurana:** *(2026-12-12T11:15:55Z)*

Thanks for the catch @damencho ! I hadn't considered backgrounds set via setVirtualBackground without selectedThumbnail.

I've rebased onto master to resolve the conflict in actions.web.test.ts, updated submitVirtualBackgroundTab to compare newState.options ?? {} against the current state using shallowEqual on cancel, and added the unit tests for cancelling with an API-set background (both untouched and after previewing another background). Ready for another look!

---

**[Review - APPROVED] @damencho:** *(2026-12-14T18:59:39Z)*

---

**[PR Comment] @damencho:** *(2026-12-14T18:59:53Z)*

ok to test
