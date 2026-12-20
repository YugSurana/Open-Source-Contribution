# [jitsi/jitsi-meet] PR #18886: fix(filmstrip): preserve resizeFilmStrip width across CLIENT_RESIZED

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18886 — fix(filmstrip): preserve resizeFilmStrip width across CLIENT_RESIZED](https://github.com/jitsi/jitsi-meet/pull/18886) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-20T16:06:19Z` |
| **Branches** | `fix/filmstrip-resize-preserve-width` → `master` |
| **Diff Stats** | `+206` / `-2` across `2` file(s) |
| **Linked Issue(s)** | _None linked_ |

## AI Summary

- **The Problem (Issue):** When resizing the filmstrip via the External API `resizeFilmStrip` command, the application only updated the current width without modifying the user-set state. Consequently, subsequent `CLIENT_RESIZED` events caused the filmstrip to unexpectedly snap back to its previous or default width.
- **The Solution (PR):** The `RESIZE_FILMSTRIP` handler was updated to dispatch `setUserFilmstripWidth`, ensuring both current and user-set widths are updated so the API-configured width persists across client resizing events. Additionally, comprehensive unit tests were added to verify viewport clamping, `width: 0` handling, and default behaviors.

## Code Changes

### `react/features/filmstrip/middleware.web.test.ts` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,203 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="typescript">  1 &#124; + import { beforeEach, describe, expect, it, vi } from 'vitest';&#10;  2 &#124; + &#10;  3 &#124; + type Action = {&#10;  4 &#124; +     &#91;key&#58; string&#93;&#58; unknown;&#10;  5 &#124; +     type&#58; string;&#10;  6 &#124; + };&#10;  7 &#124; + &#10;  8 &#124; + type FilmstripState = import('./reducer').IFilmstripState;&#10;  9 &#124; + &#10; 10 &#124; + type TestState = {&#10; 11 &#124; +     'features/filmstrip'&#58; FilmstripState;&#10; 12 &#124; + };&#10; 13 &#124; + &#10; 14 &#124; + type TestStore = {&#10; 15 &#124; +     dispatch&#58; (action&#58; Action) =&gt; unknown;&#10; 16 &#124; +     getState&#58; () =&gt; TestState;&#10; 17 &#124; + };&#10; 18 &#124; + &#10; 19 &#124; + type FilmstripMiddleware = (store&#58; TestStore) =&gt; (next&#58; (action&#58; Action) =&gt; unknown) =&gt; (action&#58; Action) =&gt; unknown;&#10; 20 &#124; + &#10; 21 &#124; + type FilmstripReducer = (state&#58; FilmstripState &#124; undefined, action&#58; Action) =&gt; FilmstripState;&#10; 22 &#124; + &#10; 23 &#124; + const mocks = vi.hoisted(() =&gt; {&#10; 24 &#124; +     return {&#10; 25 &#124; +         refreshLayout&#58; vi.fn(),&#10; 26 &#124; +         registeredMiddleware&#58; undefined as FilmstripMiddleware &#124; undefined,&#10; 27 &#124; +         registeredReducer&#58; undefined as FilmstripReducer &#124; undefined&#10; 28 &#124; +     };&#10; 29 &#124; + });&#10; 30 &#124; + &#10; 31 &#124; + vi.mock('react-redux', () =&gt; ({ batch&#58; (fn&#58; () =&gt; void) =&gt; fn() }));&#10; 32 &#124; + vi.mock('../../../modules/UI/videolayout/VideoLayout', () =&gt; ({&#10; 33 &#124; +     default&#58; {&#10; 34 &#124; +         refreshLayout&#58; mocks.refreshLayout&#10; 35 &#124; +     }&#10; 36 &#124; + }));&#10; 37 &#124; + vi.mock('../base/participants/functions', () =&gt; ({&#10; 38 &#124; +     getDominantSpeakerParticipant&#58; vi.fn(),&#10; 39 &#124; +     getLocalParticipant&#58; vi.fn(),&#10; 40 &#124; +     getLocalScreenShareParticipant&#58; vi.fn(),&#10; 41 &#124; +     isScreenShareParticipant&#58; vi.fn(() =&gt; false)&#10; 42 &#124; + }));&#10; 43 &#124; + vi.mock('../base/redux/MiddlewareRegistry', () =&gt; ({&#10; 44 &#124; +     default&#58; {&#10; 45 &#124; +         register&#58; (middleware&#58; FilmstripMiddleware) =&gt; {&#10; 46 &#124; +             mocks.registeredMiddleware = middleware;&#10; 47 &#124; +         }&#10; 48 &#124; +     }&#10; 49 &#124; + }));&#10; 50 &#124; + vi.mock('../base/redux/ReducerRegistry', () =&gt; ({&#10; 51 &#124; +     default&#58; {&#10; 52 &#124; +         register&#58; (name&#58; string, reducer&#58; FilmstripReducer) =&gt; {&#10; 53 &#124; +             if (name === 'features/filmstrip') {&#10; 54 &#124; +                 mocks.registeredReducer = reducer;&#10; 55 &#124; +             }&#10; 56 &#124; +         }&#10; 57 &#124; +     }&#10; 58 &#124; + }));&#10; 59 &#124; + vi.mock('../video-layout/actions.web', () =&gt; ({ setTileView&#58; vi.fn() }));&#10; 60 &#124; + vi.mock('../video-layout/constants', () =&gt; ({ LAYOUTS&#58; { STAGE&#95;FILMSTRIP&#95;VIEW&#58; 'stage-filmstrip-view' } }));&#10; 61 &#124; + vi.mock('../video-layout/functions.web', () =&gt; ({ getCurrentLayout&#58; vi.fn() }));&#10; 62 &#124; + vi.mock('../whiteboard/constants', () =&gt; ({ WHITEBOARD&#95;ID&#58; 'whiteboard' }));&#10; 63 &#124; + vi.mock('../whiteboard/functions', () =&gt; ({ isWhiteboardVisible&#58; vi.fn(() =&gt; false) }));&#10; 64 &#124; + vi.mock('./functions.web', () =&gt; ({&#10; 65 &#124; +     getActiveParticipantsIds&#58; vi.fn(() =&gt; &#91;&#93;),&#10; 66 &#124; +     getPinnedActiveParticipants&#58; vi.fn(() =&gt; &#91;&#93;),&#10; 67 &#124; +     isFilmstripResizable&#58; vi.fn(() =&gt; true),&#10; 68 &#124; +     isStageFilmstripAvailable&#58; vi.fn(() =&gt; false),&#10; 69 &#124; +     isStageFilmstripTopPanel&#58; vi.fn(() =&gt; false),&#10; 70 &#124; +     updateRemoteParticipants&#58; vi.fn(),&#10; 71 &#124; +     updateRemoteParticipantsOnLeave&#58; vi.fn()&#10; 72 &#124; + }));&#10; 73 &#124; + vi.mock('./subscriber.web', () =&gt; ({}));&#10; 74 &#124; + &#10; 75 &#124; + import { CLIENT&#95;RESIZED } from '../base/responsive-ui/actionTypes';&#10; 76 &#124; + &#10; 77 &#124; + import { resizeFilmStrip } from './actions.web';&#10; 78 &#124; + import { MIN&#95;STAGE&#95;VIEW&#95;WIDTH } from './constants';&#10; 79 &#124; + import './reducer';&#10; 80 &#124; + import './middleware.web';&#10; 81 &#124; + &#10; 82 &#124; + /&#42;&#42;&#10; 83 &#124; +  &#42; Creates a minimal Redux store wired with the real filmstrip reducer and middleware.&#10; 84 &#124; +  &#42;&#10; 85 &#124; +  &#42; &#64;returns {Object} Store helpers.&#10; 86 &#124; +  &#42;/&#10; 87 &#124; + function createStore() {&#10; 88 &#124; +     if (!mocks.registeredReducer &#124;&#124; !mocks.registeredMiddleware) {&#10; 89 &#124; +         throw new Error('Filmstrip reducer or middleware was not registered');&#10; 90 &#124; +     }&#10; 91 &#124; + &#10; 92 &#124; +     const reducer = mocks.registeredReducer;&#10; 93 &#124; +     const middleware = mocks.registeredMiddleware;&#10; 94 &#124; +     let filmstripState = reducer(undefined, { type&#58; '&#64;&#64;INIT' });&#10; 95 &#124; + &#10; 96 &#124; +     const getState = ()&#58; TestState =&gt; ({&#10; 97 &#124; +         'features/filmstrip'&#58; filmstripState&#10; 98 &#124; +     });&#10; 99 &#124; + &#10;100 &#124; +     const next = (action&#58; Action) =&gt; {&#10;101 &#124; +         filmstripState = reducer(filmstripState, action);&#10;102 &#124; + &#10;103 &#124; +         return action;&#10;104 &#124; +     };&#10;105 &#124; + &#10;106 &#124; +     const dispatch = (action&#58; Action)&#58; unknown =&gt; middleware({ dispatch, getState })(next)(action);&#10;107 &#124; + &#10;108 &#124; +     return { dispatch, getState };&#10;109 &#124; + }&#10;110 &#124; + &#10;111 &#124; + describe('filmstrip middleware RESIZE&#95;FILMSTRIP', () =&gt; {&#10;112 &#124; +     beforeEach(() =&gt; {&#10;113 &#124; +         vi.clearAllMocks();&#10;114 &#124; +     });&#10;115 &#124; + &#10;116 &#124; +     it('preserves width set via resizeFilmStrip across CLIENT&#95;RESIZED', () =&gt; {&#10;117 &#124; +         const { dispatch, getState } = createStore();&#10;118 &#124; + &#10;119 &#124; +         dispatch(resizeFilmStrip(350));&#10;120 &#124; + &#10;121 &#124; +         expect(getState()&#91;'features/filmstrip'&#93;.width).toEqual({&#10;122 &#124; +             current&#58; 350,&#10;123 &#124; +             userSet&#58; 350&#10;124 &#124; +         });&#10;125 &#124; +         expect(mocks.refreshLayout).toHaveBeenCalledTimes(1);&#10;126 &#124; + &#10;127 &#124; +         dispatch({&#10;128 &#124; +             clientHeight&#58; 800,&#10;129 &#124; +             type&#58; CLIENT&#95;RESIZED,&#10;130 &#124; +             videoSpaceWidth&#58; 1200&#10;131 &#124; +         });&#10;132 &#124; + &#10;133 &#124; +         expect(getState()&#91;'features/filmstrip'&#93;.width).toEqual({&#10;134 &#124; +             current&#58; 350,&#10;135 &#124; +             userSet&#58; 350&#10;136 &#124; +         });&#10;137 &#124; +     });&#10;138 &#124; + &#10;139 &#124; +     it('clamps width on narrow viewport and restores resizeFilmStrip width when space returns', () =&gt; {&#10;140 &#124; +         const { dispatch, getState } = createStore();&#10;141 &#124; + &#10;142 &#124; +         dispatch(resizeFilmStrip(350));&#10;143 &#124; + &#10;144 &#124; +         // Narrow viewport where videoSpaceWidth - MIN&#95;STAGE&#95;VIEW&#95;WIDTH (200) &lt; 350.&#10;145 &#124; +         dispatch({&#10;146 &#124; +             clientHeight&#58; 800,&#10;147 &#124; +             type&#58; CLIENT&#95;RESIZED,&#10;148 &#124; +             videoSpaceWidth&#58; MIN&#95;STAGE&#95;VIEW&#95;WIDTH + 200&#10;149 &#124; +         });&#10;150 &#124; + &#10;151 &#124; +         expect(getState()&#91;'features/filmstrip'&#93;.width).toEqual({&#10;152 &#124; +             current&#58; 200,&#10;153 &#124; +             userSet&#58; 350&#10;154 &#124; +         });&#10;155 &#124; + &#10;156 &#124; +         // Viewport widens again&#58; width should restore to 350.&#10;157 &#124; +         dispatch({&#10;158 &#124; +             clientHeight&#58; 800,&#10;159 &#124; +             type&#58; CLIENT&#95;RESIZED,&#10;160 &#124; +             videoSpaceWidth&#58; MIN&#95;STAGE&#95;VIEW&#95;WIDTH + 600&#10;161 &#124; +         });&#10;162 &#124; + &#10;163 &#124; +         expect(getState()&#91;'features/filmstrip'&#93;.width).toEqual({&#10;164 &#124; +             current&#58; 350,&#10;165 &#124; +             userSet&#58; 350&#10;166 &#124; +         });&#10;167 &#124; +     });&#10;168 &#124; + &#10;169 &#124; +     it('allows width 0 via resizeFilmStrip and keeps it 0 across CLIENT&#95;RESIZED', () =&gt; {&#10;170 &#124; +         const { dispatch, getState } = createStore();&#10;171 &#124; + &#10;172 &#124; +         dispatch(resizeFilmStrip(350));&#10;173 &#124; +         dispatch(resizeFilmStrip(0));&#10;174 &#124; + &#10;175 &#124; +         expect(getState()&#91;'features/filmstrip'&#93;.width).toEqual({&#10;176 &#124; +             current&#58; 0,&#10;177 &#124; +             userSet&#58; 0&#10;178 &#124; +         });&#10;179 &#124; + &#10;180 &#124; +         dispatch({&#10;181 &#124; +             clientHeight&#58; 800,&#10;182 &#124; +             type&#58; CLIENT&#95;RESIZED,&#10;183 &#124; +             videoSpaceWidth&#58; 1200&#10;184 &#124; +         });&#10;185 &#124; + &#10;186 &#124; +         expect(getState()&#91;'features/filmstrip'&#93;.width).toEqual({&#10;187 &#124; +             current&#58; 0,&#10;188 &#124; +             userSet&#58; 0&#10;189 &#124; +         });&#10;190 &#124; +     });&#10;191 &#124; + &#10;192 &#124; +     it('resets width to 0 when resizeFilmStrip is called without width', () =&gt; {&#10;193 &#124; +         const { dispatch, getState } = createStore();&#10;194 &#124; + &#10;195 &#124; +         dispatch(resizeFilmStrip(350));&#10;196 &#124; +         dispatch(resizeFilmStrip(undefined as unknown as number));&#10;197 &#124; + &#10;198 &#124; +         expect(getState()&#91;'features/filmstrip'&#93;.width).toEqual({&#10;199 &#124; +             current&#58; 0,&#10;200 &#124; +             userSet&#58; 0&#10;201 &#124; +         });&#10;202 &#124; +     });&#10;203 &#124; + });</pre> |

> **Why this change was made:** This hunk adds a comprehensive suite of unit tests for the filmstrip middleware and reducer in `react/features/filmstrip/middleware.web.test.ts`. It mocks necessary Redux dependencies and UI registries to instantiate a test store, validating that filmstrip dimensions set via `resizeFilmStrip` properly persist through `CLIENT_RESIZED` events. Furthermore, the tests verify correct behavior for narrow-viewport space clamping, subsequent width restorations, and zero-width edge cases.

<details>
<summary>View Red/Green Color Diff for <code>react/features/filmstrip/middleware.web.test.ts</code></summary>

```diff
diff --git a/react/features/filmstrip/middleware.web.test.ts b/react/features/filmstrip/middleware.web.test.ts
new file mode 100644
index 000000000000..c9ceaf05b4d8
--- /dev/null
+++ b/react/features/filmstrip/middleware.web.test.ts
@@ -0,0 +1,203 @@
+import { beforeEach, describe, expect, it, vi } from 'vitest';
+
+type Action = {
+    [key: string]: unknown;
+    type: string;
+};
+
+type FilmstripState = import('./reducer').IFilmstripState;
+
+type TestState = {
+    'features/filmstrip': FilmstripState;
+};
+
+type TestStore = {
+    dispatch: (action: Action) => unknown;
+    getState: () => TestState;
+};
+
+type FilmstripMiddleware = (store: TestStore) => (next: (action: Action) => unknown) => (action: Action) => unknown;
+
+type FilmstripReducer = (state: FilmstripState | undefined, action: Action) => FilmstripState;
+
+const mocks = vi.hoisted(() => {
+    return {
+        refreshLayout: vi.fn(),
+        registeredMiddleware: undefined as FilmstripMiddleware | undefined,
+        registeredReducer: undefined as FilmstripReducer | undefined
+    };
+});
+
+vi.mock('react-redux', () => ({ batch: (fn: () => void) => fn() }));
+vi.mock('../../../modules/UI/videolayout/VideoLayout', () => ({
+    default: {
+        refreshLayout: mocks.refreshLayout
+    }
+}));
+vi.mock('../base/participants/functions', () => ({
+    getDominantSpeakerParticipant: vi.fn(),
+    getLocalParticipant: vi.fn(),
+    getLocalScreenShareParticipant: vi.fn(),
+    isScreenShareParticipant: vi.fn(() => false)
+}));
+vi.mock('../base/redux/MiddlewareRegistry', () => ({
+    default: {
+        register: (middleware: FilmstripMiddleware) => {
+            mocks.registeredMiddleware = middleware;
+        }
+    }
+}));
+vi.mock('../base/redux/ReducerRegistry', () => ({
+    default: {
+        register: (name: string, reducer: FilmstripReducer) => {
+            if (name === 'features/filmstrip') {
+                mocks.registeredReducer = reducer;
+            }
+        }
+    }
+}));
+vi.mock('../video-layout/actions.web', () => ({ setTileView: vi.fn() }));
+vi.mock('../video-layout/constants', () => ({ LAYOUTS: { STAGE_FILMSTRIP_VIEW: 'stage-filmstrip-view' } }));
+vi.mock('../video-layout/functions.web', () => ({ getCurrentLayout: vi.fn() }));
+vi.mock('../whiteboard/constants', () => ({ WHITEBOARD_ID: 'whiteboard' }));
+vi.mock('../whiteboard/functions', () => ({ isWhiteboardVisible: vi.fn(() => false) }));
+vi.mock('./functions.web', () => ({
+    getActiveParticipantsIds: vi.fn(() => []),
+    getPinnedActiveParticipants: vi.fn(() => []),
+    isFilmstripResizable: vi.fn(() => true),
+    isStageFilmstripAvailable: vi.fn(() => false),
+    isStageFilmstripTopPanel: vi.fn(() => false),
+    updateRemoteParticipants: vi.fn(),
+    updateRemoteParticipantsOnLeave: vi.fn()
+}));
+vi.mock('./subscriber.web', () => ({}));
+
+import { CLIENT_RESIZED } from '../base/responsive-ui/actionTypes';
+
+import { resizeFilmStrip } from './actions.web';
+import { MIN_STAGE_VIEW_WIDTH } from './constants';
+import './reducer';
+import './middleware.web';
+
+/**
+ * Creates a minimal Redux store wired with the real filmstrip reducer and middleware.
+ *
+ * @returns {Object} Store helpers.
+ */
+function createStore() {
+    if (!mocks.registeredReducer || !mocks.registeredMiddleware) {
+        throw new Error('Filmstrip reducer or middleware was not registered');
+    }
+
+    const reducer = mocks.registeredReducer;
+    const middleware = mocks.registeredMiddleware;
+    let filmstripState = reducer(undefined, { type: '@@INIT' });
+
+    const getState = (): TestState => ({
+        'features/filmstrip': filmstripState
+    });
+
+    const next = (action: Action) => {
+        filmstripState = reducer(filmstripState, action);
+
+        return action;
+    };
+
+    const dispatch = (action: Action): unknown => middleware({ dispatch, getState })(next)(action);
+
+    return { dispatch, getState };
+}
+
+describe('filmstrip middleware RESIZE_FILMSTRIP', () => {
+    beforeEach(() => {
+        vi.clearAllMocks();
+    });
+
+    it('preserves width set via resizeFilmStrip across CLIENT_RESIZED', () => {
+        const { dispatch, getState } = createStore();
+
+        dispatch(resizeFilmStrip(350));
+
+        expect(getState()['features/filmstrip'].width).toEqual({
+            current: 350,
+            userSet: 350
+        });
+        expect(mocks.refreshLayout).toHaveBeenCalledTimes(1);
+
+        dispatch({
+            clientHeight: 800,
+            type: CLIENT_RESIZED,
+            videoSpaceWidth: 1200
+        });
+
+        expect(getState()['features/filmstrip'].width).toEqual({
+            current: 350,
+            userSet: 350
+        });
+    });
+
+    it('clamps width on narrow viewport and restores resizeFilmStrip width when space returns', () => {
+        const { dispatch, getState } = createStore();
+
+        dispatch(resizeFilmStrip(350));
+
+        // Narrow viewport where videoSpaceWidth - MIN_STAGE_VIEW_WIDTH (200) < 350.
+        dispatch({
+            clientHeight: 800,
+            type: CLIENT_RESIZED,
+            videoSpaceWidth: MIN_STAGE_VIEW_WIDTH + 200
+        });
+
+        expect(getState()['features/filmstrip'].width).toEqual({
+            current: 200,
+            userSet: 350
+        });
+
+        // Viewport widens again: width should restore to 350.
+        dispatch({
+            clientHeight: 800,
+            type: CLIENT_RESIZED,
+            videoSpaceWidth: MIN_STAGE_VIEW_WIDTH + 600
+        });
+
+        expect(getState()['features/filmstrip'].width).toEqual({
+            current: 350,
+            userSet: 350
+        });
+    });
+
+    it('allows width 0 via resizeFilmStrip and keeps it 0 across CLIENT_RESIZED', () => {
+        const { dispatch, getState } = createStore();
+
+        dispatch(resizeFilmStrip(350));
+        dispatch(resizeFilmStrip(0));
+
+        expect(getState()['features/filmstrip'].width).toEqual({
+            current: 0,
+            userSet: 0
+        });
+
+        dispatch({
+            clientHeight: 800,
+            type: CLIENT_RESIZED,
+            videoSpaceWidth: 1200
+        });
+
+        expect(getState()['features/filmstrip'].width).toEqual({
+            current: 0,
+            userSet: 0
+        });
+    });
+
+    it('resets width to 0 when resizeFilmStrip is called without width', () => {
+        const { dispatch, getState } = createStore();
+
+        dispatch(resizeFilmStrip(350));
+        dispatch(resizeFilmStrip(undefined as unknown as number));
+
+        expect(getState()['features/filmstrip'].width).toEqual({
+            current: 0,
+            userSet: 0
+        });
+    });
+});
```

</details>

### `react/features/filmstrip/middleware.web.ts`

#### Hunk 1 of 2 (`@@ -41,7 +41,8 @@`) — `import {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">41 &#124;       setFilmstripHeight,&#10;42 &#124;       setFilmstripWidth,&#10;43 &#124;       setScreenshareFilmstripParticipant,&#10;44 &#124; -     setStageParticipants&#10;&#32;&#10;45 &#124;   } from './actions.web';&#10;46 &#124;   import {&#10;47 &#124;       ACTIVE&#95;PARTICIPANT&#95;TIMEOUT,</pre> | <pre lang="typescript">41 &#124;       setFilmstripHeight,&#10;42 &#124;       setFilmstripWidth,&#10;43 &#124;       setScreenshareFilmstripParticipant,&#10;44 &#124; +     setStageParticipants,&#10;45 &#124; +     setUserFilmstripWidth&#10;46 &#124;   } from './actions.web';&#10;47 &#124;   import {&#10;48 &#124;       ACTIVE&#95;PARTICIPANT&#95;TIMEOUT,</pre> |

> **Why this change was made:** Imported the `setUserFilmstripWidth` action creator into the middleware file to enable updating both the current and user-set filmstrip dimensions simultaneously. This ensures that programmatic resizes via the external API correctly persist their state rather than being treated as temporary layout adjustments.

#### Hunk 2 of 2 (`@@ -207,7 +208,7 @@`) — `MiddlewareRegistry.register(store => next => action => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">207 &#124;       case RESIZE&#95;FILMSTRIP&#58; {&#10;208 &#124;           const { width = 0 } = action;&#10;209 &#124;   &#10;210 &#124; -         store.dispatch(setFilmstripWidth(width));&#10;211 &#124;   &#10;212 &#124;           break;&#10;213 &#124;       }</pre> | <pre lang="typescript">208 &#124;       case RESIZE&#95;FILMSTRIP&#58; {&#10;209 &#124;           const { width = 0 } = action;&#10;210 &#124;   &#10;211 &#124; +         store.dispatch(setUserFilmstripWidth(width));&#10;212 &#124;   &#10;213 &#124;           break;&#10;214 &#124;       }</pre> |

> **Why this change was made:** Replaced the dispatch of `setFilmstripWidth` with `setUserFilmstripWidth` inside the `RESIZE_FILMSTRIP` action handler. This change ensures that subsequent `CLIENT_RESIZED` events recalculate widths based on the new user-set baseline, preventing the filmstrip from unexpectedly snapping back to its prior or default width.

<details>
<summary>View Red/Green Color Diff for <code>react/features/filmstrip/middleware.web.ts</code></summary>

```diff
diff --git a/react/features/filmstrip/middleware.web.ts b/react/features/filmstrip/middleware.web.ts
index 0d0d9abd57f8..4e19ea53d548 100644
--- a/react/features/filmstrip/middleware.web.ts
+++ b/react/features/filmstrip/middleware.web.ts
@@ -41,7 +41,8 @@ import {
     setFilmstripHeight,
     setFilmstripWidth,
     setScreenshareFilmstripParticipant,
-    setStageParticipants
+    setStageParticipants,
+    setUserFilmstripWidth
 } from './actions.web';
 import {
     ACTIVE_PARTICIPANT_TIMEOUT,
@@ -207,7 +208,7 @@ MiddlewareRegistry.register(store => next => action => {
     case RESIZE_FILMSTRIP: {
         const { width = 0 } = action;
 
-        store.dispatch(setFilmstripWidth(width));
+        store.dispatch(setUserFilmstripWidth(width));
 
         break;
     }
```

</details>

## Verbatim Discussion Thread

**[Review - CHANGES_REQUESTED] @damencho:** *(2026-12-19T17:06:16Z)*

The fix itself looks right: `setFilmstripWidth` only updated `width.current`, and `CLIENT_RESIZED` rebuilds the width from `width.userSet`, so the API width was lost on the next resize. Using `setUserFilmstripWidth` matches how `config.filmstrip.initialWidth` and the drag handle set the width. I checked that the new tests fail against the current master middleware and pass with the change.

Two things in the test file need fixing before merge; see the inline comments.

---

**[Inline Review on `react/features/filmstrip/middleware.web.test.ts`] @damencho:** *(2026-12-19T17:06:16Z)*

This keeps whatever reducer registers last, whatever its name. It works today because the filmstrip reducer happens to register last, but if a later import registers another reducer after it, these tests break in a way that is hard to trace. Please capture only the filmstrip one:

```ts
register: (name: string, reducer: ...) => {
    if (name === 'features/filmstrip') {
        mocks.registeredReducer = reducer;
    }
}
```

---

**[Inline Review on `react/features/filmstrip/middleware.web.test.ts`] @damencho:** *(2026-12-19T17:06:16Z)*

Please drop the `any` types in this file (here, line 7, the `register` mocks on lines 25 and 32, and `next`/`dispatch` on lines 72 and 78) and the `Function` type on line 11. The project asks to avoid `any`. Typing the action as `{ type: string; [key: string]: unknown }`, the batch callback as `() => void`, and the captured reducer/middleware with their real signatures (or `IFilmstripState` for the state) is enough.

---

**[PR Comment] @YugSurana:** *(2026-12-19T18:14:55Z)*

@damencho Thanks for the review! I've pushed an update addressing both comments in `react/features/filmstrip/middleware.web.test.ts`:

- Narrowed the `ReducerRegistry.register` mock to only capture the reducer when `name === 'features/filmstrip'`.
- Removed all `any` types and `Function`, replacing them with `{ type: string; [key: string]: unknown }`, `() => void`, and typed signatures using `IFilmstripState`.

---

**[Review - APPROVED] @damencho:** *(2026-12-19T21:03:03Z)*

---

**[PR Comment] @damencho:** *(2026-12-19T21:03:18Z)*

ok to test
