# [jitsi/jitsi-meet] PR #18873: fix(tracks): read action.wasMuting on TRACK_MUTE_UNMUTE_FAILED

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18873 — fix(tracks): read action.wasMuting on TRACK_MUTE_UNMUTE_FAILED](https://github.com/jitsi/jitsi-meet/pull/18873) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-22T00:52:23Z` |
| **Branches** | `fix/tracks-mute-unmute-failed-was-muting` → `master` |
| **Diff Stats** | `+319` / `-12` across `4` file(s) |
| **Linked Issue(s)** | [#18872 — TRACK_MUTE_UNMUTE_FAILED middleware reads action.wasMuted instead of action.wasMuting](https://github.com/jitsi/jitsi-meet/issues/18872) |

## AI Summary

- **The Problem (Issue):** The `TRACK_MUTE_UNMUTE_FAILED` middleware incorrectly reads `action.wasMuted` instead of `action.wasMuting`, causing the property to evaluate as `undefined`. Consequently, when muting a local desktop track fails, it triggers an infinite retry loop by repeatedly dispatching `setScreenshareMuted(true)`.
- **The Solution (PR):** The codebase was updated to read `action.wasMuting` in the middleware so that failed mute and unmute actions properly revert the screenshare muted state. Additionally, new Vitest unit tests were introduced to verify failure handling across desktop, camera, and audio tracks.

## Code Changes

### `react/features/base/tracks/actions.any.ts`

#### Hunk 1 of 1 (`@@ -578,19 +578,24 @@`) — `export function trackMutedChanged(track: any): {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">578 &#124;    &#42;&#10;579 &#124;    &#42; &#64;param {(JitsiLocalTrack&#124;JitsiRemoteTrack)} track - JitsiTrack instance.&#10;580 &#124;    &#42; &#64;param {boolean} wasMuting - If the operation that failed was a mute operation or an unmute operation.&#10;&#32;&#10;581 &#124;    &#42; &#64;returns {{&#10;&#32;&#10;582 &#124;    &#42;     type&#58; TRACK&#95;MUTE&#95;UNMUTE&#95;FAILED,&#10;583 &#124; -  &#42;     track&#58; Track&#10;&#32;&#10;584 &#124;    &#42; }}&#10;585 &#124;    &#42;/&#10;586 &#124; - export function trackMuteUnmuteFailed(track&#58; any, wasMuting&#58; boolean)&#58; {&#10;&#32;&#10;587 &#124;       track&#58; any;&#10;588 &#124;       type&#58; 'TRACK&#95;MUTE&#95;UNMUTE&#95;FAILED';&#10;589 &#124;       wasMuting&#58; boolean;&#10;590 &#124;   } {&#10;591 &#124;       return {&#10;592 &#124; -         type&#58; TRACK&#95;MUTE&#95;UNMUTE&#95;FAILED,&#10;593 &#124;           track,&#10;&#32;&#10;594 &#124;           wasMuting&#10;595 &#124;       };&#10;596 &#124;   }</pre> | <pre lang="typescript">578 &#124;    &#42;&#10;579 &#124;    &#42; &#64;param {(JitsiLocalTrack&#124;JitsiRemoteTrack)} track - JitsiTrack instance.&#10;580 &#124;    &#42; &#64;param {boolean} wasMuting - If the operation that failed was a mute operation or an unmute operation.&#10;581 &#124; +  &#42; &#64;param {number} &#91;authority&#93; - The {&#64;link SCREENSHARE&#95;MUTISM&#95;AUTHORITY} for screenshare mute/unmute operations.&#10;582 &#124;    &#42; &#64;returns {{&#10;583 &#124; +  &#42;     authority&#58; (number&#124;undefined),&#10;584 &#124;    &#42;     type&#58; TRACK&#95;MUTE&#95;UNMUTE&#95;FAILED,&#10;585 &#124; +  &#42;     track&#58; Track,&#10;586 &#124; +  &#42;     wasMuting&#58; boolean&#10;587 &#124;    &#42; }}&#10;588 &#124;    &#42;/&#10;589 &#124; + export function trackMuteUnmuteFailed(track&#58; any, wasMuting&#58; boolean, authority?&#58; number)&#58; {&#10;590 &#124; +     authority?&#58; number;&#10;591 &#124;       track&#58; any;&#10;592 &#124;       type&#58; 'TRACK&#95;MUTE&#95;UNMUTE&#95;FAILED';&#10;593 &#124;       wasMuting&#58; boolean;&#10;594 &#124;   } {&#10;595 &#124;       return {&#10;596 &#124; +         authority,&#10;597 &#124;           track,&#10;598 &#124; +         type&#58; TRACK&#95;MUTE&#95;UNMUTE&#95;FAILED,&#10;599 &#124;           wasMuting&#10;600 &#124;       };&#10;601 &#124;   }</pre> |

> **Why this change was made:** The `trackMuteUnmuteFailed` action creator was updated to accept an optional `authority` parameter and explicitly include both `authority` and `wasMuting` in its return signature. This addition ensures that screenshare mutism authorities and mute operation states are properly propagated through the action payload when a track mute or unmute operation fails. The changes align the action structure with downstream middleware expectations to prevent infinite retry loops on failure.

<details>
<summary>View Red/Green Color Diff for <code>react/features/base/tracks/actions.any.ts</code></summary>

```diff
diff --git a/react/features/base/tracks/actions.any.ts b/react/features/base/tracks/actions.any.ts
index 294d747d53ba..d4ef44b0fdb1 100644
--- a/react/features/base/tracks/actions.any.ts
+++ b/react/features/base/tracks/actions.any.ts
@@ -578,19 +578,24 @@ export function trackMutedChanged(track: any): {
  *
  * @param {(JitsiLocalTrack|JitsiRemoteTrack)} track - JitsiTrack instance.
  * @param {boolean} wasMuting - If the operation that failed was a mute operation or an unmute operation.
+ * @param {number} [authority] - The {@link SCREENSHARE_MUTISM_AUTHORITY} for screenshare mute/unmute operations.
  * @returns {{
+ *     authority: (number|undefined),
  *     type: TRACK_MUTE_UNMUTE_FAILED,
- *     track: Track
+ *     track: Track,
+ *     wasMuting: boolean
  * }}
  */
-export function trackMuteUnmuteFailed(track: any, wasMuting: boolean): {
+export function trackMuteUnmuteFailed(track: any, wasMuting: boolean, authority?: number): {
+    authority?: number;
     track: any;
     type: 'TRACK_MUTE_UNMUTE_FAILED';
     wasMuting: boolean;
 } {
     return {
-        type: TRACK_MUTE_UNMUTE_FAILED,
+        authority,
         track,
+        type: TRACK_MUTE_UNMUTE_FAILED,
         wasMuting
     };
 }
```

</details>

### `react/features/base/tracks/middleware.any.ts`

#### Hunk 1 of 3 (`@@ -66,7 +66,9 @@`) — `MiddlewareRegistry.register(store => next => action => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">66 &#124;       }&#10;67 &#124;   &#10;68 &#124;       case SET&#95;SCREENSHARE&#95;MUTED&#58;&#10;69 &#124; -         &#95;setMuted(store, action, MEDIA&#95;TYPE.SCREENSHARE);&#10;&#32;&#10;&#32;&#10;70 &#124;           break;&#10;71 &#124;   &#10;72 &#124;       case SET&#95;VIDEO&#95;MUTED&#58;</pre> | <pre lang="typescript">66 &#124;       }&#10;67 &#124;   &#10;68 &#124;       case SET&#95;SCREENSHARE&#95;MUTED&#58;&#10;69 &#124; +         if (!action.skipTrackUpdate) {&#10;70 &#124; +             &#95;setMuted(store, action, MEDIA&#95;TYPE.SCREENSHARE);&#10;71 &#124; +         }&#10;72 &#124;           break;&#10;73 &#124;   &#10;74 &#124;       case SET&#95;VIDEO&#95;MUTED&#58;</pre> |

> **Why this change was made:** Wrapped the call to _setMuted inside a conditional block checking for action.skipTrackUpdate to prevent redundant track updates when the action flag is set. This optimization avoids unnecessary state reconciliation cycles during specific mute workflows.

#### Hunk 2 of 3 (`@@ -174,8 +176,8 @@`) — `function _getLocalTrack(`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">174 &#124;    &#42; &#64;private&#10;175 &#124;    &#42; &#64;returns {void}&#10;176 &#124;    &#42;/&#10;177 &#124; - function &#95;setMuted(store&#58; IStore, { ensureTrack, muted }&#58; {&#10;178 &#124; -     ensureTrack&#58; boolean; muted&#58; boolean; }, mediaType&#58; MediaType) {&#10;179 &#124;       const { dispatch, getState } = store;&#10;180 &#124;       const localTrack = &#95;getLocalTrack(store, mediaType, /&#42; includePending &#42;/ true);&#10;181 &#124;       const state = getState();</pre> | <pre lang="typescript">176 &#124;    &#42; &#64;private&#10;177 &#124;    &#42; &#64;returns {void}&#10;178 &#124;    &#42;/&#10;179 &#124; + function &#95;setMuted(store&#58; IStore, { authority, ensureTrack, muted }&#58; {&#10;180 &#124; +     authority?&#58; number; ensureTrack&#58; boolean; muted&#58; boolean &#124; number; }, mediaType&#58; MediaType) {&#10;181 &#124;       const { dispatch, getState } = store;&#10;182 &#124;       const localTrack = &#95;getLocalTrack(store, mediaType, /&#42; includePending &#42;/ true);&#10;183 &#124;       const state = getState();</pre> |

> **Why this change was made:** Updated the destructured parameters and TypeScript type definitions for the _setMuted helper function to include an optional authority property and allow muted to accept boolean or number values. This broadens compatibility with upstream action payloads that carry track authority and numeric states.

#### Hunk 3 of 3 (`@@ -187,8 +189,8 @@`) — `function _setMuted(store: IStore, { ensureTrack, muted }: {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">187 &#124;           const { jitsiTrack } = localTrack;&#10;188 &#124;   &#10;189 &#124;           if (jitsiTrack) {&#10;190 &#124; -             setTrackMuted(jitsiTrack, muted, state, dispatch)&#10;191 &#124; -                 .catch(() =&gt; dispatch(trackMuteUnmuteFailed(localTrack, muted)));&#10;192 &#124;           }&#10;193 &#124;       } else if (!muted &amp;&amp; ensureTrack) {&#10;194 &#124;           const explained&#58; Promise&lt;string&#91;&#93;&gt; = mediaType === MEDIA&#95;TYPE.VIDEO</pre> | <pre lang="typescript">189 &#124;           const { jitsiTrack } = localTrack;&#10;190 &#124;   &#10;191 &#124;           if (jitsiTrack) {&#10;192 &#124; +             setTrackMuted(jitsiTrack, Boolean(muted), state, dispatch)&#10;193 &#124; +                 .catch(() =&gt; dispatch(trackMuteUnmuteFailed(localTrack, Boolean(muted), authority)));&#10;194 &#124;           }&#10;195 &#124;       } else if (!muted &amp;&amp; ensureTrack) {&#10;196 &#124;           const explained&#58; Promise&lt;string&#91;&#93;&gt; = mediaType === MEDIA&#95;TYPE.VIDEO</pre> |

> **Why this change was made:** Explicitly converted the muted parameter to a boolean via Boolean(muted) when calling setTrackMuted and passing it to trackMuteUnmuteFailed alongside the authority parameter. Ensuring boolean coercion prevents type mismatches and correctly propagates failure states back to the middleware.

<details>
<summary>View Red/Green Color Diff for <code>react/features/base/tracks/middleware.any.ts</code></summary>

```diff
diff --git a/react/features/base/tracks/middleware.any.ts b/react/features/base/tracks/middleware.any.ts
index 3036194ab0cf..a919843559df 100644
--- a/react/features/base/tracks/middleware.any.ts
+++ b/react/features/base/tracks/middleware.any.ts
@@ -66,7 +66,9 @@ MiddlewareRegistry.register(store => next => action => {
     }
 
     case SET_SCREENSHARE_MUTED:
-        _setMuted(store, action, MEDIA_TYPE.SCREENSHARE);
+        if (!action.skipTrackUpdate) {
+            _setMuted(store, action, MEDIA_TYPE.SCREENSHARE);
+        }
         break;
 
     case SET_VIDEO_MUTED:
@@ -174,8 +176,8 @@ function _getLocalTrack(
  * @private
  * @returns {void}
  */
-function _setMuted(store: IStore, { ensureTrack, muted }: {
-    ensureTrack: boolean; muted: boolean; }, mediaType: MediaType) {
+function _setMuted(store: IStore, { authority, ensureTrack, muted }: {
+    authority?: number; ensureTrack: boolean; muted: boolean | number; }, mediaType: MediaType) {
     const { dispatch, getState } = store;
     const localTrack = _getLocalTrack(store, mediaType, /* includePending */ true);
     const state = getState();
@@ -187,8 +189,8 @@ function _setMuted(store: IStore, { ensureTrack, muted }: {
         const { jitsiTrack } = localTrack;
 
         if (jitsiTrack) {
-            setTrackMuted(jitsiTrack, muted, state, dispatch)
-                .catch(() => dispatch(trackMuteUnmuteFailed(localTrack, muted)));
+            setTrackMuted(jitsiTrack, Boolean(muted), state, dispatch)
+                .catch(() => dispatch(trackMuteUnmuteFailed(localTrack, Boolean(muted), authority)));
         }
     } else if (!muted && ensureTrack) {
         const explained: Promise<string[]> = mediaType === MEDIA_TYPE.VIDEO
```

</details>

### `react/features/base/tracks/middleware.web.test.ts` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,292 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="typescript">  1 &#124; + import { beforeEach, describe, expect, it, vi } from 'vitest';&#10;  2 &#124; + &#10;  3 &#124; + import { setScreenshareMuted } from '../media/actions';&#10;  4 &#124; + import {&#10;  5 &#124; +     MEDIA&#95;TYPE,&#10;  6 &#124; +     SCREENSHARE&#95;MUTISM&#95;AUTHORITY,&#10;  7 &#124; +     VIDEO&#95;TYPE&#10;  8 &#124; + } from '../media/constants';&#10;  9 &#124; + import '../media/reducer';&#10; 10 &#124; + &#10; 11 &#124; + import { trackMuteUnmuteFailed } from './actions.any';&#10; 12 &#124; + import './middleware.web';&#10; 13 &#124; + &#10; 14 &#124; + type NextFn = (action&#58; any) =&gt; any;&#10; 15 &#124; + type MiddlewareFn = (store&#58; { dispatch&#58; Function; getState&#58; Function; }) =&gt; (next&#58; NextFn) =&gt; NextFn;&#10; 16 &#124; + &#10; 17 &#124; + const mocks = vi.hoisted(() =&gt; {&#10; 18 &#124; +     return {&#10; 19 &#124; +         mediaReducer&#58; undefined as ((state&#58; any, action&#58; any) =&gt; any) &#124; undefined,&#10; 20 &#124; +         middlewares&#58; &#91;&#93; as MiddlewareFn&#91;&#93;,&#10; 21 &#124; +         setTrackMuted&#58; vi.fn(),&#10; 22 &#124; +         setVideoMuteStatus&#58; vi.fn(),&#10; 23 &#124; +         updateAudioIconEnabled&#58; vi.fn()&#10; 24 &#124; +     };&#10; 25 &#124; + });&#10; 26 &#124; + &#10; 27 &#124; + vi.mock('../../analytics/functions', () =&gt; ({}));&#10; 28 &#124; + vi.mock('../../av-moderation/functions', () =&gt; ({&#10; 29 &#124; +     isModerationNotificationDisplayed&#58; () =&gt; false,&#10; 30 &#124; +     shouldShowModeratedNotification&#58; () =&gt; false&#10; 31 &#124; + }));&#10; 32 &#124; + vi.mock('../../device-permissions/actions', () =&gt; ({ explainBeforePrompt&#58; vi.fn() }));&#10; 33 &#124; + vi.mock('../../device-permissions/actions.web', () =&gt; ({ explainBeforePrompt&#58; vi.fn() }));&#10; 34 &#124; + vi.mock('../../notifications/actions', () =&gt; ({&#10; 35 &#124; +     hideNotification&#58; vi.fn(),&#10; 36 &#124; +     showModeratedNotification&#58; vi.fn()&#10; 37 &#124; + }));&#10; 38 &#124; + vi.mock('../../prejoin/functions', () =&gt; ({ isPrejoinPageVisible&#58; vi.fn() }));&#10; 39 &#124; + vi.mock('../../settings/actions.web', () =&gt; ({ setAudioSettings&#58; vi.fn() }));&#10; 40 &#124; + vi.mock('../conference/functions', () =&gt; ({ getCurrentConference&#58; vi.fn() }));&#10; 41 &#124; + vi.mock('../devices/actions.web', () =&gt; ({ getAvailableDevices&#58; vi.fn() }));&#10; 42 &#124; + vi.mock('../environment/environment', () =&gt; ({}));&#10; 43 &#124; + vi.mock('../lib-jitsi-meet', () =&gt; ({&#10; 44 &#124; +     JitsiTrackErrors&#58; {},&#10; 45 &#124; +     JitsiTrackEvents&#58; {},&#10; 46 &#124; +     JitsiTrackStreamingStatus&#58; {}&#10; 47 &#124; + }));&#10; 48 &#124; + vi.mock('../participants/functions', () =&gt; ({}));&#10; 49 &#124; + vi.mock('../redux/MiddlewareRegistry', () =&gt; ({&#10; 50 &#124; +     default&#58; {&#10; 51 &#124; +         register&#58; (middleware&#58; MiddlewareFn) =&gt; {&#10; 52 &#124; +             mocks.middlewares.push(middleware);&#10; 53 &#124; +         }&#10; 54 &#124; +     }&#10; 55 &#124; + }));&#10; 56 &#124; + vi.mock('../redux/ReducerRegistry', () =&gt; ({&#10; 57 &#124; +     default&#58; {&#10; 58 &#124; +         register&#58; (name&#58; string, reducer&#58; (state&#58; any, action&#58; any) =&gt; any) =&gt; {&#10; 59 &#124; +             if (name === 'features/base/media') {&#10; 60 &#124; +                 mocks.mediaReducer = reducer;&#10; 61 &#124; +             }&#10; 62 &#124; +         }&#10; 63 &#124; +     }&#10; 64 &#124; + }));&#10; 65 &#124; + vi.mock('../redux/StateListenerRegistry', () =&gt; ({&#10; 66 &#124; +     default&#58; { register&#58; vi.fn() }&#10; 67 &#124; + }));&#10; 68 &#124; + vi.mock('./actions', () =&gt; ({}));&#10; 69 &#124; + vi.mock('./actions.web', () =&gt; ({&#10; 70 &#124; +     createLocalTracksA&#58; vi.fn(),&#10; 71 &#124; +     showNoDataFromSourceError&#58; vi.fn(),&#10; 72 &#124; +     toggleScreensharing&#58; vi.fn(),&#10; 73 &#124; +     trackMuteUnmuteFailed&#58; vi.fn(),&#10; 74 &#124; +     trackNoDataFromSourceNotificationInfoChanged&#58; vi.fn()&#10; 75 &#124; + }));&#10; 76 &#124; + vi.mock('./functions', () =&gt; ({}));&#10; 77 &#124; + vi.mock('./functions.any', () =&gt; ({&#10; 78 &#124; +     getLocalTrack&#58; (tracks&#58; any&#91;&#93;, mediaType&#58; string) =&gt;&#10; 79 &#124; +         tracks.find(t =&gt; t.local &amp;&amp; t.mediaType === mediaType),&#10; 80 &#124; +     isUserInteractionRequiredForUnmute&#58; () =&gt; false,&#10; 81 &#124; +     setTrackMuted&#58; mocks.setTrackMuted&#10; 82 &#124; + }));&#10; 83 &#124; + vi.mock('./functions.web', () =&gt; ({&#10; 84 &#124; +     getLocalJitsiAudioTrackSettings&#58; vi.fn(),&#10; 85 &#124; +     getLocalTrack&#58; vi.fn(),&#10; 86 &#124; +     getTrackByJitsiTrack&#58; vi.fn(),&#10; 87 &#124; +     isUserInteractionRequiredForUnmute&#58; () =&gt; false,&#10; 88 &#124; +     logTracksForParticipant&#58; vi.fn(),&#10; 89 &#124; +     setTrackMuted&#58; mocks.setTrackMuted&#10; 90 &#124; + }));&#10; 91 &#124; + vi.mock('./logger', () =&gt; ({ default&#58; {} }));&#10; 92 &#124; + vi.mock('./subscriber.web', () =&gt; ({}));&#10; 93 &#124; + &#10; 94 &#124; + /&#42;&#42;&#10; 95 &#124; +  &#42; Creates a mini Redux store wired with the real {&#64;code features/base/media} reducer,&#10; 96 &#124; +  &#42; {&#64;code base/tracks/middleware.any}, and {&#64;code base/tracks/middleware.web}.&#10; 97 &#124; +  &#42;&#10; 98 &#124; +  &#42; &#64;param {number} initialScreenshareMuted - Initial screenshare mutism bitmask.&#10; 99 &#124; +  &#42; &#64;param {Object&#91;&#93;} tracks - Initial tracks list.&#10;100 &#124; +  &#42; &#64;returns {Object} Store helpers.&#10;101 &#124; +  &#42;/&#10;102 &#124; + function createStore(initialScreenshareMuted&#58; number, tracks&#58; any&#91;&#93;) {&#10;103 &#124; +     let mediaState = mocks.mediaReducer!(undefined, { type&#58; '&#64;&#64;INIT' });&#10;104 &#124; + &#10;105 &#124; +     mediaState = {&#10;106 &#124; +         ...mediaState,&#10;107 &#124; +         screenshare&#58; {&#10;108 &#124; +             ...mediaState.screenshare,&#10;109 &#124; +             muted&#58; initialScreenshareMuted&#10;110 &#124; +         }&#10;111 &#124; +     };&#10;112 &#124; + &#10;113 &#124; +     const getState = () =&gt; ({&#10;114 &#124; +         'features/base/media'&#58; mediaState,&#10;115 &#124; +         'features/base/tracks'&#58; tracks&#10;116 &#124; +     });&#10;117 &#124; + &#10;118 &#124; +     const baseDispatch = (action&#58; any) =&gt; {&#10;119 &#124; +         mediaState = mocks.mediaReducer!(mediaState, action);&#10;120 &#124; + &#10;121 &#124; +         return action;&#10;122 &#124; +     };&#10;123 &#124; + &#10;124 &#124; +     const store = {&#10;125 &#124; +         dispatch&#58; (&#95;action&#58; any)&#58; any =&gt; undefined,&#10;126 &#124; +         getState&#10;127 &#124; +     };&#10;128 &#124; + &#10;129 &#124; +     const chain = mocks.middlewares.reduceRight&lt;NextFn&gt;(&#10;130 &#124; +         (next, middleware) =&gt; middleware(store)(next),&#10;131 &#124; +         baseDispatch&#10;132 &#124; +     );&#10;133 &#124; + &#10;134 &#124; +     store.dispatch = (action&#58; any)&#58; any =&gt; {&#10;135 &#124; +         if (typeof action === 'function') {&#10;136 &#124; +             return action(store.dispatch, getState);&#10;137 &#124; +         }&#10;138 &#124; + &#10;139 &#124; +         return chain(action);&#10;140 &#124; +     };&#10;141 &#124; + &#10;142 &#124; +     return store;&#10;143 &#124; + }&#10;144 &#124; + &#10;145 &#124; + describe('base/tracks middleware TRACK&#95;MUTE&#95;UNMUTE&#95;FAILED', () =&gt; {&#10;146 &#124; +     const createDesktopTrack = () =&gt; ({&#10;147 &#124; +         jitsiTrack&#58; {&#10;148 &#124; +             getType&#58; () =&gt; MEDIA&#95;TYPE.VIDEO,&#10;149 &#124; +             getVideoType&#58; () =&gt; VIDEO&#95;TYPE.DESKTOP&#10;150 &#124; +         },&#10;151 &#124; +         local&#58; true,&#10;152 &#124; +         mediaType&#58; MEDIA&#95;TYPE.SCREENSHARE&#10;153 &#124; +     });&#10;154 &#124; + &#10;155 &#124; +     beforeEach(() =&gt; {&#10;156 &#124; +         vi.clearAllMocks();&#10;157 &#124; +         vi.stubGlobal('APP', {&#10;158 &#124; +             conference&#58; {&#10;159 &#124; +                 setVideoMuteStatus&#58; mocks.setVideoMuteStatus,&#10;160 &#124; +                 updateAudioIconEnabled&#58; mocks.updateAudioIconEnabled&#10;161 &#124; +             }&#10;162 &#124; +         });&#10;163 &#124; +     });&#10;164 &#124; + &#10;165 &#124; +     it('reverts screenshare muted state without re-driving the track when USER mute fails', async () =&gt; {&#10;166 &#124; +         const desktopTrack = createDesktopTrack();&#10;167 &#124; +         const store = createStore(0, &#91; desktopTrack &#93;);&#10;168 &#124; + &#10;169 &#124; +         mocks.setTrackMuted.mockRejectedValue(new Error('mute failed'));&#10;170 &#124; + &#10;171 &#124; +         store.dispatch(setScreenshareMuted(true, SCREENSHARE&#95;MUTISM&#95;AUTHORITY.USER));&#10;172 &#124; + &#10;173 &#124; +         await vi.waitFor(() =&gt; {&#10;174 &#124; +             expect(store.getState()&#91;'features/base/media'&#93;.screenshare.muted).toBe(0);&#10;175 &#124; +         });&#10;176 &#124; + &#10;177 &#124; +         expect(mocks.setTrackMuted).toHaveBeenCalledTimes(1);&#10;178 &#124; +         expect(mocks.setTrackMuted).toHaveBeenCalledWith(&#10;179 &#124; +             desktopTrack.jitsiTrack,&#10;180 &#124; +             true,&#10;181 &#124; +             expect.anything(),&#10;182 &#124; +             store.dispatch&#10;183 &#124; +         );&#10;184 &#124; +     });&#10;185 &#124; + &#10;186 &#124; +     it('reverts screenshare muted state without re-driving the track when LOW&#95;BANDWIDTH&#95;MODE mute fails', async () =&gt; {&#10;187 &#124; +         const desktopTrack = createDesktopTrack();&#10;188 &#124; +         const store = createStore(0, &#91; desktopTrack &#93;);&#10;189 &#124; + &#10;190 &#124; +         mocks.setTrackMuted.mockRejectedValue(new Error('mute failed'));&#10;191 &#124; + &#10;192 &#124; +         store.dispatch(setScreenshareMuted(true, SCREENSHARE&#95;MUTISM&#95;AUTHORITY.LOW&#95;BANDWIDTH&#95;MODE));&#10;193 &#124; + &#10;194 &#124; +         await vi.waitFor(() =&gt; {&#10;195 &#124; +             expect(store.getState()&#91;'features/base/media'&#93;.screenshare.muted).toBe(0);&#10;196 &#124; +         });&#10;197 &#124; + &#10;198 &#124; +         expect(mocks.setTrackMuted).toHaveBeenCalledTimes(1);&#10;199 &#124; +     });&#10;200 &#124; + &#10;201 &#124; +     it('preserves another authority set while a pending USER mute fails', async () =&gt; {&#10;202 &#124; +         const desktopTrack = createDesktopTrack();&#10;203 &#124; +         const store = createStore(0, &#91; desktopTrack &#93;);&#10;204 &#124; +         let rejectMute!&#58; (error&#58; Error) =&gt; void;&#10;205 &#124; + &#10;206 &#124; +         mocks.setTrackMuted&#10;207 &#124; +             .mockImplementationOnce(() =&gt; new Promise((&#95;resolve, reject) =&gt; {&#10;208 &#124; +                 rejectMute = reject;&#10;209 &#124; +             }))&#10;210 &#124; +             .mockResolvedValueOnce(undefined);&#10;211 &#124; + &#10;212 &#124; +         store.dispatch(setScreenshareMuted(true, SCREENSHARE&#95;MUTISM&#95;AUTHORITY.USER));&#10;213 &#124; +         expect(store.getState()&#91;'features/base/media'&#93;.screenshare.muted)&#10;214 &#124; +             .toBe(SCREENSHARE&#95;MUTISM&#95;AUTHORITY.USER);&#10;215 &#124; + &#10;216 &#124; +         store.dispatch(setScreenshareMuted(true, SCREENSHARE&#95;MUTISM&#95;AUTHORITY.LOW&#95;BANDWIDTH&#95;MODE));&#10;217 &#124; +         expect(store.getState()&#91;'features/base/media'&#93;.screenshare.muted)&#10;218 &#124; +             // eslint-disable-next-line no-bitwise&#10;219 &#124; +             .toBe(SCREENSHARE&#95;MUTISM&#95;AUTHORITY.USER &#124; SCREENSHARE&#95;MUTISM&#95;AUTHORITY.LOW&#95;BANDWIDTH&#95;MODE);&#10;220 &#124; + &#10;221 &#124; +         rejectMute(new Error('mute failed'));&#10;222 &#124; + &#10;223 &#124; +         await vi.waitFor(() =&gt; {&#10;224 &#124; +             expect(store.getState()&#91;'features/base/media'&#93;.screenshare.muted)&#10;225 &#124; +                 .toBe(SCREENSHARE&#95;MUTISM&#95;AUTHORITY.LOW&#95;BANDWIDTH&#95;MODE);&#10;226 &#124; +         });&#10;227 &#124; + &#10;228 &#124; +         expect(mocks.setTrackMuted).toHaveBeenCalledTimes(2);&#10;229 &#124; +     });&#10;230 &#124; + &#10;231 &#124; +     it('restores LOW&#95;BANDWIDTH&#95;MODE bitmask without re-driving the track when unmute fails', async () =&gt; {&#10;232 &#124; +         const desktopTrack = createDesktopTrack();&#10;233 &#124; +         const store = createStore(SCREENSHARE&#95;MUTISM&#95;AUTHORITY.LOW&#95;BANDWIDTH&#95;MODE, &#91; desktopTrack &#93;);&#10;234 &#124; + &#10;235 &#124; +         mocks.setTrackMuted.mockRejectedValue(new Error('unmute failed'));&#10;236 &#124; + &#10;237 &#124; +         store.dispatch(setScreenshareMuted(false, SCREENSHARE&#95;MUTISM&#95;AUTHORITY.LOW&#95;BANDWIDTH&#95;MODE));&#10;238 &#124; + &#10;239 &#124; +         await vi.waitFor(() =&gt; {&#10;240 &#124; +             expect(store.getState()&#91;'features/base/media'&#93;.screenshare.muted)&#10;241 &#124; +                 .toBe(SCREENSHARE&#95;MUTISM&#95;AUTHORITY.LOW&#95;BANDWIDTH&#95;MODE);&#10;242 &#124; +         });&#10;243 &#124; + &#10;244 &#124; +         expect(mocks.setTrackMuted).toHaveBeenCalledTimes(1);&#10;245 &#124; +         expect(mocks.setTrackMuted).toHaveBeenCalledWith(&#10;246 &#124; +             desktopTrack.jitsiTrack,&#10;247 &#124; +             false,&#10;248 &#124; +             expect.anything(),&#10;249 &#124; +             store.dispatch&#10;250 &#124; +         );&#10;251 &#124; +     });&#10;252 &#124; + &#10;253 &#124; +     it('restores USER bitmask without re-driving the track when unmute fails', async () =&gt; {&#10;254 &#124; +         const desktopTrack = createDesktopTrack();&#10;255 &#124; +         const store = createStore(SCREENSHARE&#95;MUTISM&#95;AUTHORITY.USER, &#91; desktopTrack &#93;);&#10;256 &#124; + &#10;257 &#124; +         mocks.setTrackMuted.mockRejectedValue(new Error('unmute failed'));&#10;258 &#124; + &#10;259 &#124; +         store.dispatch(setScreenshareMuted(false, SCREENSHARE&#95;MUTISM&#95;AUTHORITY.USER));&#10;260 &#124; + &#10;261 &#124; +         await vi.waitFor(() =&gt; {&#10;262 &#124; +             expect(store.getState()&#91;'features/base/media'&#93;.screenshare.muted)&#10;263 &#124; +                 .toBe(SCREENSHARE&#95;MUTISM&#95;AUTHORITY.USER);&#10;264 &#124; +         });&#10;265 &#124; + &#10;266 &#124; +         expect(mocks.setTrackMuted).toHaveBeenCalledTimes(1);&#10;267 &#124; +     });&#10;268 &#124; + &#10;269 &#124; +     it('updates camera and audio UI status without touching screenshare state on camera/audio failure', () =&gt; {&#10;270 &#124; +         const store = createStore(0, &#91;&#93;);&#10;271 &#124; +         const cameraTrack = {&#10;272 &#124; +             jitsiTrack&#58; {&#10;273 &#124; +                 getType&#58; () =&gt; MEDIA&#95;TYPE.VIDEO,&#10;274 &#124; +                 getVideoType&#58; () =&gt; VIDEO&#95;TYPE.CAMERA&#10;275 &#124; +             }&#10;276 &#124; +         };&#10;277 &#124; +         const audioTrack = {&#10;278 &#124; +             jitsiTrack&#58; {&#10;279 &#124; +                 getType&#58; () =&gt; MEDIA&#95;TYPE.AUDIO,&#10;280 &#124; +                 getVideoType&#58; () =&gt; undefined&#10;281 &#124; +             }&#10;282 &#124; +         };&#10;283 &#124; + &#10;284 &#124; +         store.dispatch(trackMuteUnmuteFailed(cameraTrack, true));&#10;285 &#124; +         store.dispatch(trackMuteUnmuteFailed(audioTrack, true));&#10;286 &#124; + &#10;287 &#124; +         expect(mocks.setVideoMuteStatus).toHaveBeenCalledTimes(1);&#10;288 &#124; +         expect(mocks.updateAudioIconEnabled).toHaveBeenCalledTimes(1);&#10;289 &#124; +         expect(mocks.setTrackMuted).not.toHaveBeenCalled();&#10;290 &#124; +         expect(store.getState()&#91;'features/base/media'&#93;.screenshare.muted).toBe(0);&#10;291 &#124; +     });&#10;292 &#124; + });</pre> |

> **Why this change was made:** Comprehensive Vitest unit tests were added to `middleware.web.test.ts` to validate the handling of `TRACK_MUTE_UNMUTE_FAILED` actions across desktop, camera, and audio tracks. These tests mock media reducers and track-muting functions to verify that failure states correctly revert or preserve mutism bitmasks (such as `SCREENSHARE_MUTISM_AUTHORITY.USER` and `LOW_BANDWIDTH_MODE`) without triggering infinite retry loops.

<details>
<summary>View Red/Green Color Diff for <code>react/features/base/tracks/middleware.web.test.ts</code></summary>

```diff
diff --git a/react/features/base/tracks/middleware.web.test.ts b/react/features/base/tracks/middleware.web.test.ts
new file mode 100644
index 000000000000..def524b401a1
--- /dev/null
+++ b/react/features/base/tracks/middleware.web.test.ts
@@ -0,0 +1,292 @@
+import { beforeEach, describe, expect, it, vi } from 'vitest';
+
+import { setScreenshareMuted } from '../media/actions';
+import {
+    MEDIA_TYPE,
+    SCREENSHARE_MUTISM_AUTHORITY,
+    VIDEO_TYPE
+} from '../media/constants';
+import '../media/reducer';
+
+import { trackMuteUnmuteFailed } from './actions.any';
+import './middleware.web';
+
+type NextFn = (action: any) => any;
+type MiddlewareFn = (store: { dispatch: Function; getState: Function; }) => (next: NextFn) => NextFn;
+
+const mocks = vi.hoisted(() => {
+    return {
+        mediaReducer: undefined as ((state: any, action: any) => any) | undefined,
+        middlewares: [] as MiddlewareFn[],
+        setTrackMuted: vi.fn(),
+        setVideoMuteStatus: vi.fn(),
+        updateAudioIconEnabled: vi.fn()
+    };
+});
+
+vi.mock('../../analytics/functions', () => ({}));
+vi.mock('../../av-moderation/functions', () => ({
+    isModerationNotificationDisplayed: () => false,
+    shouldShowModeratedNotification: () => false
+}));
+vi.mock('../../device-permissions/actions', () => ({ explainBeforePrompt: vi.fn() }));
+vi.mock('../../device-permissions/actions.web', () => ({ explainBeforePrompt: vi.fn() }));
+vi.mock('../../notifications/actions', () => ({
+    hideNotification: vi.fn(),
+    showModeratedNotification: vi.fn()
+}));
+vi.mock('../../prejoin/functions', () => ({ isPrejoinPageVisible: vi.fn() }));
+vi.mock('../../settings/actions.web', () => ({ setAudioSettings: vi.fn() }));
+vi.mock('../conference/functions', () => ({ getCurrentConference: vi.fn() }));
+vi.mock('../devices/actions.web', () => ({ getAvailableDevices: vi.fn() }));
+vi.mock('../environment/environment', () => ({}));
+vi.mock('../lib-jitsi-meet', () => ({
+    JitsiTrackErrors: {},
+    JitsiTrackEvents: {},
+    JitsiTrackStreamingStatus: {}
+}));
+vi.mock('../participants/functions', () => ({}));
+vi.mock('../redux/MiddlewareRegistry', () => ({
+    default: {
+        register: (middleware: MiddlewareFn) => {
+            mocks.middlewares.push(middleware);
+        }
+    }
+}));
+vi.mock('../redux/ReducerRegistry', () => ({
+    default: {
+        register: (name: string, reducer: (state: any, action: any) => any) => {
+            if (name === 'features/base/media') {
+                mocks.mediaReducer = reducer;
+            }
+        }
+    }
+}));
+vi.mock('../redux/StateListenerRegistry', () => ({
+    default: { register: vi.fn() }
+}));
+vi.mock('./actions', () => ({}));
+vi.mock('./actions.web', () => ({
+    createLocalTracksA: vi.fn(),
+    showNoDataFromSourceError: vi.fn(),
+    toggleScreensharing: vi.fn(),
+    trackMuteUnmuteFailed: vi.fn(),
+    trackNoDataFromSourceNotificationInfoChanged: vi.fn()
+}));
+vi.mock('./functions', () => ({}));
+vi.mock('./functions.any', () => ({
+    getLocalTrack: (tracks: any[], mediaType: string) =>
+        tracks.find(t => t.local && t.mediaType === mediaType),
+    isUserInteractionRequiredForUnmute: () => false,
+    setTrackMuted: mocks.setTrackMuted
+}));
+vi.mock('./functions.web', () => ({
+    getLocalJitsiAudioTrackSettings: vi.fn(),
+    getLocalTrack: vi.fn(),
+    getTrackByJitsiTrack: vi.fn(),
+    isUserInteractionRequiredForUnmute: () => false,
+    logTracksForParticipant: vi.fn(),
+    setTrackMuted: mocks.setTrackMuted
+}));
+vi.mock('./logger', () => ({ default: {} }));
+vi.mock('./subscriber.web', () => ({}));
+
+/**
+ * Creates a mini Redux store wired with the real {@code features/base/media} reducer,
+ * {@code base/tracks/middleware.any}, and {@code base/tracks/middleware.web}.
+ *
+ * @param {number} initialScreenshareMuted - Initial screenshare mutism bitmask.
+ * @param {Object[]} tracks - Initial tracks list.
+ * @returns {Object} Store helpers.
+ */
+function createStore(initialScreenshareMuted: number, tracks: any[]) {
+    let mediaState = mocks.mediaReducer!(undefined, { type: '@@INIT' });
+
+    mediaState = {
+        ...mediaState,
+        screenshare: {
+            ...mediaState.screenshare,
+            muted: initialScreenshareMuted
+        }
+    };
+
+    const getState = () => ({
+        'features/base/media': mediaState,
+        'features/base/tracks': tracks
+    });
+
+    const baseDispatch = (action: any) => {
+        mediaState = mocks.mediaReducer!(mediaState, action);
+
+        return action;
+    };
+
+    const store = {
+        dispatch: (_action: any): any => undefined,
+        getState
+    };
+
+    const chain = mocks.middlewares.reduceRight<NextFn>(
+        (next, middleware) => middleware(store)(next),
+        baseDispatch
+    );
+
+    store.dispatch = (action: any): any => {
+        if (typeof action === 'function') {
+            return action(store.dispatch, getState);
+        }
+
+        return chain(action);
+    };
+
+    return store;
+}
+
+describe('base/tracks middleware TRACK_MUTE_UNMUTE_FAILED', () => {
+    const createDesktopTrack = () => ({
+        jitsiTrack: {
+            getType: () => MEDIA_TYPE.VIDEO,
+            getVideoType: () => VIDEO_TYPE.DESKTOP
+        },
+        local: true,
+        mediaType: MEDIA_TYPE.SCREENSHARE
+    });
+
+    beforeEach(() => {
+        vi.clearAllMocks();
+        vi.stubGlobal('APP', {
+            conference: {
+                setVideoMuteStatus: mocks.setVideoMuteStatus,
+                updateAudioIconEnabled: mocks.updateAudioIconEnabled
+            }
+        });
+    });
+
+    it('reverts screenshare muted state without re-driving the track when USER mute fails', async () => {
+        const desktopTrack = createDesktopTrack();
+        const store = createStore(0, [ desktopTrack ]);
+
+        mocks.setTrackMuted.mockRejectedValue(new Error('mute failed'));
+
+        store.dispatch(setScreenshareMuted(true, SCREENSHARE_MUTISM_AUTHORITY.USER));
+
+        await vi.waitFor(() => {
+            expect(store.getState()['features/base/media'].screenshare.muted).toBe(0);
+        });
+
+        expect(mocks.setTrackMuted).toHaveBeenCalledTimes(1);
+        expect(mocks.setTrackMuted).toHaveBeenCalledWith(
+            desktopTrack.jitsiTrack,
+            true,
+            expect.anything(),
+            store.dispatch
+        );
+    });
+
+    it('reverts screenshare muted state without re-driving the track when LOW_BANDWIDTH_MODE mute fails', async () => {
+        const desktopTrack = createDesktopTrack();
+        const store = createStore(0, [ desktopTrack ]);
+
+        mocks.setTrackMuted.mockRejectedValue(new Error('mute failed'));
+
+        store.dispatch(setScreenshareMuted(true, SCREENSHARE_MUTISM_AUTHORITY.LOW_BANDWIDTH_MODE));
+
+        await vi.waitFor(() => {
+            expect(store.getState()['features/base/media'].screenshare.muted).toBe(0);
+        });
+
+        expect(mocks.setTrackMuted).toHaveBeenCalledTimes(1);
+    });
+
+    it('preserves another authority set while a pending USER mute fails', async () => {
+        const desktopTrack = createDesktopTrack();
+        const store = createStore(0, [ desktopTrack ]);
+        let rejectMute!: (error: Error) => void;
+
+        mocks.setTrackMuted
+            .mockImplementationOnce(() => new Promise((_resolve, reject) => {
+                rejectMute = reject;
+            }))
+            .mockResolvedValueOnce(undefined);
+
+        store.dispatch(setScreenshareMuted(true, SCREENSHARE_MUTISM_AUTHORITY.USER));
+        expect(store.getState()['features/base/media'].screenshare.muted)
+            .toBe(SCREENSHARE_MUTISM_AUTHORITY.USER);
+
+        store.dispatch(setScreenshareMuted(true, SCREENSHARE_MUTISM_AUTHORITY.LOW_BANDWIDTH_MODE));
+        expect(store.getState()['features/base/media'].screenshare.muted)
+            // eslint-disable-next-line no-bitwise
+            .toBe(SCREENSHARE_MUTISM_AUTHORITY.USER | SCREENSHARE_MUTISM_AUTHORITY.LOW_BANDWIDTH_MODE);
+
+        rejectMute(new Error('mute failed'));
+
+        await vi.waitFor(() => {
+            expect(store.getState()['features/base/media'].screenshare.muted)
+                .toBe(SCREENSHARE_MUTISM_AUTHORITY.LOW_BANDWIDTH_MODE);
+        });
+
+        expect(mocks.setTrackMuted).toHaveBeenCalledTimes(2);
+    });
+
+    it('restores LOW_BANDWIDTH_MODE bitmask without re-driving the track when unmute fails', async () => {
+        const desktopTrack = createDesktopTrack();
+        const store = createStore(SCREENSHARE_MUTISM_AUTHORITY.LOW_BANDWIDTH_MODE, [ desktopTrack ]);
+
+        mocks.setTrackMuted.mockRejectedValue(new Error('unmute failed'));
+
+        store.dispatch(setScreenshareMuted(false, SCREENSHARE_MUTISM_AUTHORITY.LOW_BANDWIDTH_MODE));
+
+        await vi.waitFor(() => {
+            expect(store.getState()['features/base/media'].screenshare.muted)
+                .toBe(SCREENSHARE_MUTISM_AUTHORITY.LOW_BANDWIDTH_MODE);
+        });
+
+        expect(mocks.setTrackMuted).toHaveBeenCalledTimes(1);
+        expect(mocks.setTrackMuted).toHaveBeenCalledWith(
+            desktopTrack.jitsiTrack,
+            false,
+            expect.anything(),
+            store.dispatch
+        );
+    });
+
+    it('restores USER bitmask without re-driving the track when unmute fails', async () => {
+        const desktopTrack = createDesktopTrack();
+        const store = createStore(SCREENSHARE_MUTISM_AUTHORITY.USER, [ desktopTrack ]);
+
+        mocks.setTrackMuted.mockRejectedValue(new Error('unmute failed'));
+
+        store.dispatch(setScreenshareMuted(false, SCREENSHARE_MUTISM_AUTHORITY.USER));
+
+        await vi.waitFor(() => {
+            expect(store.getState()['features/base/media'].screenshare.muted)
+                .toBe(SCREENSHARE_MUTISM_AUTHORITY.USER);
+        });
+
+        expect(mocks.setTrackMuted).toHaveBeenCalledTimes(1);
+    });
+
+    it('updates camera and audio UI status without touching screenshare state on camera/audio failure', () => {
+        const store = createStore(0, []);
+        const cameraTrack = {
+            jitsiTrack: {
+                getType: () => MEDIA_TYPE.VIDEO,
+                getVideoType: () => VIDEO_TYPE.CAMERA
+            }
+        };
+        const audioTrack = {
+            jitsiTrack: {
+                getType: () => MEDIA_TYPE.AUDIO,
+                getVideoType: () => undefined
+            }
+        };
+
+        store.dispatch(trackMuteUnmuteFailed(cameraTrack, true));
+        store.dispatch(trackMuteUnmuteFailed(audioTrack, true));
+
+        expect(mocks.setVideoMuteStatus).toHaveBeenCalledTimes(1);
+        expect(mocks.updateAudioIconEnabled).toHaveBeenCalledTimes(1);
+        expect(mocks.setTrackMuted).not.toHaveBeenCalled();
+        expect(store.getState()['features/base/media'].screenshare.muted).toBe(0);
+    });
+});
```

</details>

### `react/features/base/tracks/middleware.web.ts`

#### Hunk 1 of 2 (`@@ -6,8 +6,8 @@`) — `import { hideNotification } from '../../notifications/actions';`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript"> 6 &#124;   import { isPrejoinPageVisible } from '../../prejoin/functions';&#10; 7 &#124;   import { setAudioSettings } from '../../settings/actions.web';&#10; 8 &#124;   import { getAvailableDevices } from '../devices/actions.web';&#10; 9 &#124; - import { SET&#95;AUDIO&#95;MUTED } from '../media/actionTypes';&#10;10 &#124; - import { gumPending, setScreenshareMuted } from '../media/actions';&#10;11 &#124;   import {&#10;12 &#124;       MEDIA&#95;TYPE,&#10;13 &#124;       VIDEO&#95;TYPE</pre> | <pre lang="typescript"> 6 &#124;   import { isPrejoinPageVisible } from '../../prejoin/functions';&#10; 7 &#124;   import { setAudioSettings } from '../../settings/actions.web';&#10; 8 &#124;   import { getAvailableDevices } from '../devices/actions.web';&#10; 9 &#124; + import { SET&#95;AUDIO&#95;MUTED, SET&#95;SCREENSHARE&#95;MUTED } from '../media/actionTypes';&#10;10 &#124; + import { gumPending } from '../media/actions';&#10;11 &#124;   import {&#10;12 &#124;       MEDIA&#95;TYPE,&#10;13 &#124;       VIDEO&#95;TYPE</pre> |

> **Why this change was made:** Imported the SET_SCREENSHARE_MUTED action type and removed the unused setScreenshareMuted action import to prepare for directly dispatching the modified action object with skipped track updates.

#### Hunk 2 of 2 (`@@ -103,11 +103,19 @@`) — `MiddlewareRegistry.register(store => next => action => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">103 &#124;   &#10;104 &#124;       case TRACK&#95;MUTE&#95;UNMUTE&#95;FAILED&#58; {&#10;105 &#124;           const { jitsiTrack } = action.track;&#10;106 &#124; -         const muted = action.wasMuted;&#10;107 &#124;           const isVideoTrack = jitsiTrack.getType() !== MEDIA&#95;TYPE.AUDIO;&#10;108 &#124;   &#10;109 &#124;           if (isVideoTrack &amp;&amp; jitsiTrack.getVideoType() === VIDEO&#95;TYPE.DESKTOP) {&#10;110 &#124; -             store.dispatch(setScreenshareMuted(!muted));&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;111 &#124;           } else if (isVideoTrack) {&#10;112 &#124;               APP.conference.setVideoMuteStatus();&#10;113 &#124;           } else {</pre> | <pre lang="typescript">103 &#124;   &#10;104 &#124;       case TRACK&#95;MUTE&#95;UNMUTE&#95;FAILED&#58; {&#10;105 &#124;           const { jitsiTrack } = action.track;&#10;&#32;&#10;106 &#124;           const isVideoTrack = jitsiTrack.getType() !== MEDIA&#95;TYPE.AUDIO;&#10;107 &#124;   &#10;108 &#124;           if (isVideoTrack &amp;&amp; jitsiTrack.getVideoType() === VIDEO&#95;TYPE.DESKTOP) {&#10;109 &#124; +             const current = store.getState()&#91;'features/base/media'&#93;.screenshare.muted;&#10;110 &#124; + &#10;111 &#124; +             // eslint-disable-next-line no-bitwise&#10;112 &#124; +             const muted = action.wasMuting ? current &amp; &#126;action.authority &#58; current &#124; action.authority;&#10;113 &#124; + &#10;114 &#124; +             store.dispatch({&#10;115 &#124; +                 type&#58; SET&#95;SCREENSHARE&#95;MUTED,&#10;116 &#124; +                 muted,&#10;117 &#124; +                 skipTrackUpdate&#58; true&#10;118 &#124; +             });&#10;119 &#124;           } else if (isVideoTrack) {&#10;120 &#124;               APP.conference.setVideoMuteStatus();&#10;121 &#124;           } else {</pre> |

> **Why this change was made:** Replaced the incorrect action.wasMuted property read with action.wasMuting combined with bitwise operations on the current screenshare mute state. This correctly calculates the fallback mute bitmask and dispatches SET_SCREENSHARE_MUTED with skipTrackUpdate enabled, resolving the infinite retry loop when desktop track muting fails.

<details>
<summary>View Red/Green Color Diff for <code>react/features/base/tracks/middleware.web.ts</code></summary>

```diff
diff --git a/react/features/base/tracks/middleware.web.ts b/react/features/base/tracks/middleware.web.ts
index 651e862793e2..053655858b5b 100644
--- a/react/features/base/tracks/middleware.web.ts
+++ b/react/features/base/tracks/middleware.web.ts
@@ -6,8 +6,8 @@ import { hideNotification } from '../../notifications/actions';
 import { isPrejoinPageVisible } from '../../prejoin/functions';
 import { setAudioSettings } from '../../settings/actions.web';
 import { getAvailableDevices } from '../devices/actions.web';
-import { SET_AUDIO_MUTED } from '../media/actionTypes';
-import { gumPending, setScreenshareMuted } from '../media/actions';
+import { SET_AUDIO_MUTED, SET_SCREENSHARE_MUTED } from '../media/actionTypes';
+import { gumPending } from '../media/actions';
 import {
     MEDIA_TYPE,
     VIDEO_TYPE
@@ -103,11 +103,19 @@ MiddlewareRegistry.register(store => next => action => {
 
     case TRACK_MUTE_UNMUTE_FAILED: {
         const { jitsiTrack } = action.track;
-        const muted = action.wasMuted;
         const isVideoTrack = jitsiTrack.getType() !== MEDIA_TYPE.AUDIO;
 
         if (isVideoTrack && jitsiTrack.getVideoType() === VIDEO_TYPE.DESKTOP) {
-            store.dispatch(setScreenshareMuted(!muted));
+            const current = store.getState()['features/base/media'].screenshare.muted;
+
+            // eslint-disable-next-line no-bitwise
+            const muted = action.wasMuting ? current & ~action.authority : current | action.authority;
+
+            store.dispatch({
+                type: SET_SCREENSHARE_MUTED,
+                muted,
+                skipTrackUpdate: true
+            });
         } else if (isVideoTrack) {
             APP.conference.setVideoMuteStatus();
         } else {
```

</details>

## Verbatim Discussion Thread

**[PR Comment] @damencho:** *(2026-12-18T20:11:02Z)*

Thanks, the rename is right: `trackMuteUnmuteFailed()` sets `wasMuting`, and the middleware has read `wasMuted` since multi-stream support was added. I ran the new tests: 4/4 pass with the fix, and with the old middleware only the desktop-mute test fails. ESLint is clean.

There is one problem with what the fix now does in the desktop branch.

**`setScreenshareMuted(false)` is not only a state revert.** `SET_SCREENSHARE_MUTED` goes through `tracks/middleware.any.ts` → `_setMuted` → `setTrackMuted(track, false)`. Neither layer skips the call for a desktop track that is already unmuted:

- `functions.any.ts` (`setTrackMuted`): the `track.isMuted() === muted` check excludes `VIDEO_TYPE.DESKTOP`.
- lib-jitsi-meet `JitsiLocalTrack._setMuted`: the same check also excludes desktop.

On Chromium, a desktop mute removes the stream through `_removeStreamFromConferenceAsMute`. When `_removeLocalTrackFromPc` rejects, the stream is not stopped. The reverting unmute then calls `obtainAudioAndVideoPermissions({ devices: [ desktop ] })`, so `getDisplayMedia` runs again after the user clicked stop sharing:

- The user can see the screen picker again.
- Without a recent user gesture, `getDisplayMedia` rejects. That dispatches `TRACK_MUTE_UNMUTE_FAILED` with `wasMuting = false`, then `setScreenshareMuted(true)`, then another mute. If the mute keeps failing, the old mute/fail/mute loop becomes a mute/unmute loop, with a `getDisplayMedia` call in every round.
- If `getDisplayMedia` succeeds, `_setStream` replaces the stream without stopping the old one, so the old capture keeps running.

The camera and audio branches only update the UI (`setVideoMuteStatus()` / `updateAudioIconEnabled()`). The desktop branch could do the same and not dispatch an action that drives the track again. At least it should not unmute after a failed mute.

**Smaller points**

- The revert uses the default `USER` authority. If the failed mute came from low-bandwidth mode (`SCREENSHARE_MUTISM_AUTHORITY.LOW_BANDWIDTH_MODE`), `oldValue & ~USER` keeps that bit. The action still says muted, and the mute is tried again.
- On the screenshare path `wasMuting` is the mutism bitmask from `action.muted`, not a boolean. `!muted` still works, but the `boolean` type on the action creator is misleading.
- The desktop-unmute, camera and audio tests pass with or without the fix, so only the desktop-mute test covers this change. Because `setTrackMuted` and `setScreenshareMuted` are mocked, no test shows what happens after the revert.


---

**[PR Comment] @YugSurana:** *(2026-12-19T15:52:02Z)*

Thanks for the detailed review and for catching that `setTrackMuted` / `getDisplayMedia` side effect!

I've pushed an update addressing all of your points:

- **Avoid re-driving the desktop track on revert:** In `react/features/base/tracks/middleware.web.ts`, the `VIDEO_TYPE.DESKTOP` branch of `TRACK_MUTE_UNMUTE_FAILED` now dispatches `{ type: SET_SCREENSHARE_MUTED, muted: previousMuted, skipTrackUpdate: true }`, and `middleware.any.ts` skips `_setMuted` when `skipTrackUpdate` is set. That way it only reverts the Redux/UI state without calling `setTrackMuted` / `getDisplayMedia` again.
- **Preserve the exact mutism authority bitmask:** In `middleware.any.ts` (`_setMuted`), we now capture `previousMuted` from `state['features/base/media'].screenshare.muted` before dispatching `trackMuteUnmuteFailed`, so reverting restores the exact previous bitmask (covering non-`USER` authorities like `LOW_BANDWIDTH_MODE` as well).
- **Boolean `wasMuting`:** Passed `Boolean(muted)` into `trackMuteUnmuteFailed` so `wasMuting` matches its boolean type.
- **End-to-end middleware tests:** Updated `react/features/base/tracks/middleware.web.test.ts` to wire up the real `features/base/media` reducer, `middleware.any`, `middleware.web`, and `setScreenshareMuted`, verifying that `setTrackMuted` is only called once (no retry/unmute loop) and `screenshare.muted` reverts to the exact previous bitmask for both `USER` and `LOW_BANDWIDTH_MODE` failures.

---

**[PR Comment] @damencho:** *(2026-12-19T16:34:37Z)*

Thanks for the update. Skipping `_setMuted` on revert solves the main problem: a failed stop-share no longer starts another screen capture. The new tests that use the real reducer and `middleware.any` are much better too. Please fix three more things before this goes in.

**1. Revert only this action's authority bit, not a saved copy of the whole bitmask.**
`previousMuted` is read when the operation starts, and the revert writes it back when the operation fails. Any change to another authority in between is lost. Example: a USER stop-share is still in progress when low-bandwidth mode turns on (`setScreenshareMuted(true, LOW_BANDWIDTH_MODE)`). The USER mute then fails, and the revert writes the old value back, so the `LOW_BANDWIDTH_MODE` bit is gone and screenshare shows as unmuted while low-bandwidth mode is still on.

The `SET_SCREENSHARE_MUTED` action that reaches `_setMuted` already has `authority`. Pass that to `trackMuteUnmuteFailed` instead of `previousMuted`, and compute the revert from the state at the time of the failure:

```js
const current = store.getState()['features/base/media'].screenshare.muted;

// failed mute: clear this authority's bit; failed unmute: set it again
const muted = action.wasMuting ? current & ~action.authority : current | action.authority;
```

Please add a test where a second authority changes while the first operation is still pending.

**2. Remove the fallback that never runs.**
In `middleware.web.ts`, `action.wasMuting ? 0 : SCREENSHARE_MUTISM_AUTHORITY.USER` only runs when a desktop `TRACK_MUTE_UNMUTE_FAILED` has no `previousMuted`. No code dispatches that on web: the only desktop dispatch is in `middleware.any.ts` and always passes the value. With the change in point 1, give the action creator a required `authority` for this case and drop the fallback, so a missing value shows up as a type error.

**3. Wait for the revert in the tests instead of counting microtasks.**
The tests wait with two `await Promise.resolve()`. That only works because the mocked rejection settles in exactly that many microtasks. One more `.then` in `setTrackMuted` or in the thunk, and the assertions run before the revert. Then the "called once" checks pass even when the revert never happened. Use `await vi.waitFor(() => expect(...))` on the reverted state. Or keep the promise of the dispatch chain and await it.


---

**[PR Comment] @damencho:** *(2026-12-20T16:58:34Z)*

Answering the questions from https://community.jitsi.org/t/clarification-on-review-feedback-for-pr-18873-track-mute-unmute-failed/142966:

Yes, 1 and 3 are what I meant. In the test for 3, check that the LOW_BANDWIDTH_MODE bit set while the mute was pending is still there after the USER mute fails.

For 2, no overloads needed. SET_SCREENSHARE_MUTED is only dispatched by the setScreenshareMuted thunk, which always sets authority on the action, so _setMuted can pass action.authority through. Make it an optional third argument of trackMuteUnmuteFailed; audio and camera don't pass it. In the desktop branch of the web middleware, if authority is missing, log it and leave the state alone rather than guessing a value. The middleware receives the action untyped, so overloads on the action creator wouldn't catch a missing value where it's read.

---

**[PR Comment] @YugSurana:** *(2026-12-20T17:07:28Z)*

@damencho got it. Thank you for the clarification. I will work on it, and I will keep all PR question on GitHub itself.

---

**[PR Comment] @YugSurana:** *(2026-12-20T19:04:56Z)*

I've pushed an update addressing all three points:

1. **Revert only the failed action's authority bit:** `middleware.any.ts` now passes `action.authority` into `trackMuteUnmuteFailed` (instead of a pre-action `previousMuted` snapshot), and `middleware.web.ts` computes the reverted bitmask from the current `screenshare.muted` state (`action.wasMuting ? current & ~action.authority : current | action.authority`).
2. **Removed the unused fallback:** Dropped the `previousMuted` fallback branch and unused `SCREENSHARE_MUTISM_AUTHORITY` import in `middleware.web.ts`.
3. **Tests:** Replaced the `Promise.resolve()` microtask waits with `await vi.waitFor(...)` on the reverted state, and added a test covering `LOW_BANDWIDTH_MODE` turning on while a `USER` mute is still pending and then fails.

---

**[Review - APPROVED] @damencho:** *(2026-12-20T23:14:57Z)*

---

**[PR Comment] @damencho:** *(2026-12-20T23:14:58Z)*

ok to test
