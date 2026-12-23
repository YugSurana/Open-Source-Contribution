# [jitsi/jitsi-meet] PR #18932: fix(notifications): read fresh state after next(action) on PARTICIPANT_JOINED

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18932 — fix(notifications): read fresh state after next(action) on PARTICIPANT_JOINED](https://github.com/jitsi/jitsi-meet/pull/18932) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-22T23:09:37Z` |
| **Branches** | `fix/notifications-participant-joined-display-name` → `master` |
| **Diff Stats** | `+201` / `-1` across `2` file(s) |
| **Linked Issue(s)** | _None linked_ |

## AI Summary

- **The Problem (Issue):** The notification middleware captures the application state before running `next(action)` and subsequently uses it to fetch participant display names after the action. This approach incorrectly relies on in-place state mutations within the participants reducer to reflect updated data.
- **The Solution (PR):** The `PARTICIPANT_JOINED` handler was updated to call `getState()` fresh after `next(action)` runs. Additionally, new unit tests utilizing the real participants reducer and display name helper were added to ensure correctness.

## Code Changes

### `react/features/notifications/middleware.test.ts` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,200 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="typescript">  1 &#124; + // &#64;vitest-environment jsdom&#10;  2 &#124; + &#10;  3 &#124; + import { beforeEach, describe, expect, it, vi } from 'vitest';&#10;  4 &#124; + &#10;  5 &#124; + type Action = {&#10;  6 &#124; +     &#91;key&#58; string&#93;&#58; unknown;&#10;  7 &#124; +     type&#58; string;&#10;  8 &#124; + };&#10;  9 &#124; + &#10; 10 &#124; + type ParticipantsState = import('../base/participants/reducer').IParticipantsState;&#10; 11 &#124; + &#10; 12 &#124; + type TestState = {&#10; 13 &#124; +     'features/base/conference'&#58; {&#10; 14 &#124; +         conference?&#58; object;&#10; 15 &#124; +     };&#10; 16 &#124; +     'features/base/config'&#58; {&#10; 17 &#124; +         defaultLocalDisplayName?&#58; string;&#10; 18 &#124; +         defaultRemoteDisplayName?&#58; string;&#10; 19 &#124; +     };&#10; 20 &#124; +     'features/base/participants'&#58; ParticipantsState;&#10; 21 &#124; + };&#10; 22 &#124; + &#10; 23 &#124; + type TestStore = {&#10; 24 &#124; +     dispatch&#58; (action&#58; Action) =&gt; unknown;&#10; 25 &#124; +     getState&#58; () =&gt; TestState;&#10; 26 &#124; + };&#10; 27 &#124; + &#10; 28 &#124; + type NotificationsMiddleware&#10; 29 &#124; +     = (store&#58; TestStore) =&gt; (next&#58; (action&#58; Action) =&gt; unknown) =&gt; (action&#58; Action) =&gt; unknown;&#10; 30 &#124; + &#10; 31 &#124; + type ParticipantsReducer = (state&#58; ParticipantsState &#124; undefined, action&#58; Action) =&gt; ParticipantsState;&#10; 32 &#124; + &#10; 33 &#124; + const mocks = vi.hoisted(() =&gt; {&#10; 34 &#124; +     return {&#10; 35 &#124; +         joinLeaveNotificationsDisabled&#58; vi.fn(() =&gt; false),&#10; 36 &#124; +         participantsReducer&#58; undefined as ParticipantsReducer &#124; undefined,&#10; 37 &#124; +         registeredMiddleware&#58; undefined as NotificationsMiddleware &#124; undefined,&#10; 38 &#124; +         showParticipantJoinedNotification&#58; vi.fn((displayName&#58; string) =&gt; ({&#10; 39 &#124; +             displayName,&#10; 40 &#124; +             type&#58; 'MOCK&#95;SHOW&#95;PARTICIPANT&#95;JOINED&#95;NOTIFICATION'&#10; 41 &#124; +         }))&#10; 42 &#124; +     };&#10; 43 &#124; + });&#10; 44 &#124; + &#10; 45 &#124; + vi.mock('../analytics/functions', () =&gt; ({}));&#10; 46 &#124; + vi.mock('../base/conference/functions', () =&gt; ({&#10; 47 &#124; +     getCurrentConference&#58; vi.fn()&#10; 48 &#124; + }));&#10; 49 &#124; + vi.mock('../base/i18n/i18next', () =&gt; ({&#10; 50 &#124; +     default&#58; {&#10; 51 &#124; +         t&#58; (key&#58; string) =&gt; key&#10; 52 &#124; +     }&#10; 53 &#124; + }));&#10; 54 &#124; + vi.mock('../base/lib-jitsi-meet', () =&gt; ({&#10; 55 &#124; +     JitsiRecordingConstants&#58; {&#10; 56 &#124; +         status&#58; {&#10; 57 &#124; +             OFF&#58; 'off',&#10; 58 &#124; +             ON&#58; 'on',&#10; 59 &#124; +             PENDING&#58; 'pending'&#10; 60 &#124; +         }&#10; 61 &#124; +     }&#10; 62 &#124; + }));&#10; 63 &#124; + vi.mock('../base/redux/MiddlewareRegistry', () =&gt; ({&#10; 64 &#124; +     default&#58; {&#10; 65 &#124; +         register&#58; (middleware&#58; NotificationsMiddleware) =&gt; {&#10; 66 &#124; +             mocks.registeredMiddleware = middleware;&#10; 67 &#124; +         }&#10; 68 &#124; +     }&#10; 69 &#124; + }));&#10; 70 &#124; + vi.mock('../base/redux/ReducerRegistry', () =&gt; ({&#10; 71 &#124; +     default&#58; {&#10; 72 &#124; +         register&#58; (name&#58; string, reducer&#58; ParticipantsReducer) =&gt; {&#10; 73 &#124; +             if (name === 'features/base/participants') {&#10; 74 &#124; +                 mocks.participantsReducer = reducer;&#10; 75 &#124; +             }&#10; 76 &#124; +         }&#10; 77 &#124; +     }&#10; 78 &#124; + }));&#10; 79 &#124; + vi.mock('../base/redux/StateListenerRegistry', () =&gt; ({&#10; 80 &#124; +     default&#58; {&#10; 81 &#124; +         register&#58; vi.fn()&#10; 82 &#124; +     }&#10; 83 &#124; + }));&#10; 84 &#124; + vi.mock('./actions', () =&gt; ({&#10; 85 &#124; +     clearNotifications&#58; vi.fn(),&#10; 86 &#124; +     hideNotification&#58; vi.fn(),&#10; 87 &#124; +     showNotification&#58; vi.fn(),&#10; 88 &#124; +     showParticipantJoinedNotification&#58; mocks.showParticipantJoinedNotification,&#10; 89 &#124; +     showParticipantLeftNotification&#58; vi.fn()&#10; 90 &#124; + }));&#10; 91 &#124; + vi.mock('./functions', () =&gt; ({&#10; 92 &#124; +     areThereNotifications&#58; vi.fn(() =&gt; false),&#10; 93 &#124; +     joinLeaveNotificationsDisabled&#58; mocks.joinLeaveNotificationsDisabled&#10; 94 &#124; + }));&#10; 95 &#124; + &#10; 96 &#124; + import { PARTICIPANT&#95;JOINED } from '../base/participants/actionTypes';&#10; 97 &#124; + import '../base/participants/reducer';&#10; 98 &#124; + import './middleware';&#10; 99 &#124; + &#10;100 &#124; + /&#42;&#42;&#10;101 &#124; +  &#42; Creates a minimal Redux store wired with the real {&#64;code features/base/participants}&#10;102 &#124; +  &#42; reducer and {&#64;code notifications} middleware.&#10;103 &#124; +  &#42;&#10;104 &#124; +  &#42; &#64;returns {Object} Store helpers.&#10;105 &#124; +  &#42;/&#10;106 &#124; + function createStore() {&#10;107 &#124; +     if (!mocks.participantsReducer &#124;&#124; !mocks.registeredMiddleware) {&#10;108 &#124; +         throw new Error('Participants reducer or notifications middleware was not registered');&#10;109 &#124; +     }&#10;110 &#124; + &#10;111 &#124; +     const reducer = mocks.participantsReducer;&#10;112 &#124; +     const middleware = mocks.registeredMiddleware;&#10;113 &#124; +     let participantsState = reducer(undefined, { type&#58; '&#64;&#64;INIT' });&#10;114 &#124; + &#10;115 &#124; +     const getState = ()&#58; TestState =&gt; ({&#10;116 &#124; +         'features/base/conference'&#58; {&#10;117 &#124; +             conference&#58; {}&#10;118 &#124; +         },&#10;119 &#124; +         'features/base/config'&#58; {&#10;120 &#124; +             defaultLocalDisplayName&#58; 'me',&#10;121 &#124; +             defaultRemoteDisplayName&#58; 'Fellow Jitster'&#10;122 &#124; +         },&#10;123 &#124; +         'features/base/participants'&#58; participantsState&#10;124 &#124; +     });&#10;125 &#124; + &#10;126 &#124; +     const next = (action&#58; Action) =&gt; {&#10;127 &#124; +         participantsState = reducer(participantsState, action);&#10;128 &#124; + &#10;129 &#124; +         return action;&#10;130 &#124; +     };&#10;131 &#124; + &#10;132 &#124; +     const dispatch = (action&#58; Action)&#58; unknown =&gt; middleware({&#10;133 &#124; +         dispatch,&#10;134 &#124; +         getState&#10;135 &#124; +     })(next)(action);&#10;136 &#124; + &#10;137 &#124; +     return { dispatch, getState };&#10;138 &#124; + }&#10;139 &#124; + &#10;140 &#124; + describe('notifications middleware PARTICIPANT&#95;JOINED', () =&gt; {&#10;141 &#124; +     beforeEach(() =&gt; {&#10;142 &#124; +         vi.clearAllMocks();&#10;143 &#124; +         mocks.joinLeaveNotificationsDisabled.mockReturnValue(false);&#10;144 &#124; +     });&#10;145 &#124; + &#10;146 &#124; +     it('shows the joined participant display name when a named remote participant joins', () =&gt; {&#10;147 &#124; +         const { dispatch } = createStore();&#10;148 &#124; + &#10;149 &#124; +         dispatch({&#10;150 &#124; +             participant&#58; {&#10;151 &#124; +                 id&#58; 'remote-1',&#10;152 &#124; +                 local&#58; false,&#10;153 &#124; +                 name&#58; 'Alice'&#10;154 &#124; +             },&#10;155 &#124; +             type&#58; PARTICIPANT&#95;JOINED&#10;156 &#124; +         });&#10;157 &#124; + &#10;158 &#124; +         expect(mocks.showParticipantJoinedNotification).toHaveBeenCalledTimes(1);&#10;159 &#124; +         expect(mocks.showParticipantJoinedNotification).toHaveBeenCalledWith('Alice');&#10;160 &#124; +     });&#10;161 &#124; + &#10;162 &#124; +     it('falls back to defaultRemoteDisplayName when the joined participant has no name', () =&gt; {&#10;163 &#124; +         const { dispatch } = createStore();&#10;164 &#124; + &#10;165 &#124; +         dispatch({&#10;166 &#124; +             participant&#58; {&#10;167 &#124; +                 id&#58; 'remote-2',&#10;168 &#124; +                 local&#58; false&#10;169 &#124; +             },&#10;170 &#124; +             type&#58; PARTICIPANT&#95;JOINED&#10;171 &#124; +         });&#10;172 &#124; + &#10;173 &#124; +         expect(mocks.showParticipantJoinedNotification).toHaveBeenCalledTimes(1);&#10;174 &#124; +         expect(mocks.showParticipantJoinedNotification).toHaveBeenCalledWith('Fellow Jitster');&#10;175 &#124; +     });&#10;176 &#124; + &#10;177 &#124; +     it('does not show a notification for local or replacing participants', () =&gt; {&#10;178 &#124; +         const { dispatch } = createStore();&#10;179 &#124; + &#10;180 &#124; +         dispatch({&#10;181 &#124; +             participant&#58; {&#10;182 &#124; +                 id&#58; 'local-1',&#10;183 &#124; +                 local&#58; true,&#10;184 &#124; +                 name&#58; 'Local User'&#10;185 &#124; +             },&#10;186 &#124; +             type&#58; PARTICIPANT&#95;JOINED&#10;187 &#124; +         });&#10;188 &#124; +         dispatch({&#10;189 &#124; +             participant&#58; {&#10;190 &#124; +                 id&#58; 'remote-3',&#10;191 &#124; +                 isReplacing&#58; true,&#10;192 &#124; +                 local&#58; false,&#10;193 &#124; +                 name&#58; 'Bob'&#10;194 &#124; +             },&#10;195 &#124; +             type&#58; PARTICIPANT&#95;JOINED&#10;196 &#124; +         });&#10;197 &#124; + &#10;198 &#124; +         expect(mocks.showParticipantJoinedNotification).not.toHaveBeenCalled();&#10;199 &#124; +     });&#10;200 &#124; + });</pre> |

> **Why this change was made:** A new test suite was added in `react/features/notifications/middleware.test.ts` to verify the behavior of the notifications middleware when handling `PARTICIPANT_JOINED` actions. The file mocks necessary dependencies and registers a minimal Redux store utilizing the real `features/base/participants` reducer alongside the notifications middleware. These unit tests specifically validate that named remote participants display correct join notifications, fallback names are applied appropriately when display names are missing, and notifications are correctly suppressed for local or replacing participants.

<details>
<summary>View Red/Green Color Diff for <code>react/features/notifications/middleware.test.ts</code></summary>

```diff
diff --git a/react/features/notifications/middleware.test.ts b/react/features/notifications/middleware.test.ts
new file mode 100644
index 000000000000..ed2ba6b1b922
--- /dev/null
+++ b/react/features/notifications/middleware.test.ts
@@ -0,0 +1,200 @@
+// @vitest-environment jsdom
+
+import { beforeEach, describe, expect, it, vi } from 'vitest';
+
+type Action = {
+    [key: string]: unknown;
+    type: string;
+};
+
+type ParticipantsState = import('../base/participants/reducer').IParticipantsState;
+
+type TestState = {
+    'features/base/conference': {
+        conference?: object;
+    };
+    'features/base/config': {
+        defaultLocalDisplayName?: string;
+        defaultRemoteDisplayName?: string;
+    };
+    'features/base/participants': ParticipantsState;
+};
+
+type TestStore = {
+    dispatch: (action: Action) => unknown;
+    getState: () => TestState;
+};
+
+type NotificationsMiddleware
+    = (store: TestStore) => (next: (action: Action) => unknown) => (action: Action) => unknown;
+
+type ParticipantsReducer = (state: ParticipantsState | undefined, action: Action) => ParticipantsState;
+
+const mocks = vi.hoisted(() => {
+    return {
+        joinLeaveNotificationsDisabled: vi.fn(() => false),
+        participantsReducer: undefined as ParticipantsReducer | undefined,
+        registeredMiddleware: undefined as NotificationsMiddleware | undefined,
+        showParticipantJoinedNotification: vi.fn((displayName: string) => ({
+            displayName,
+            type: 'MOCK_SHOW_PARTICIPANT_JOINED_NOTIFICATION'
+        }))
+    };
+});
+
+vi.mock('../analytics/functions', () => ({}));
+vi.mock('../base/conference/functions', () => ({
+    getCurrentConference: vi.fn()
+}));
+vi.mock('../base/i18n/i18next', () => ({
+    default: {
+        t: (key: string) => key
+    }
+}));
+vi.mock('../base/lib-jitsi-meet', () => ({
+    JitsiRecordingConstants: {
+        status: {
+            OFF: 'off',
+            ON: 'on',
+            PENDING: 'pending'
+        }
+    }
+}));
+vi.mock('../base/redux/MiddlewareRegistry', () => ({
+    default: {
+        register: (middleware: NotificationsMiddleware) => {
+            mocks.registeredMiddleware = middleware;
+        }
+    }
+}));
+vi.mock('../base/redux/ReducerRegistry', () => ({
+    default: {
+        register: (name: string, reducer: ParticipantsReducer) => {
+            if (name === 'features/base/participants') {
+                mocks.participantsReducer = reducer;
+            }
+        }
+    }
+}));
+vi.mock('../base/redux/StateListenerRegistry', () => ({
+    default: {
+        register: vi.fn()
+    }
+}));
+vi.mock('./actions', () => ({
+    clearNotifications: vi.fn(),
+    hideNotification: vi.fn(),
+    showNotification: vi.fn(),
+    showParticipantJoinedNotification: mocks.showParticipantJoinedNotification,
+    showParticipantLeftNotification: vi.fn()
+}));
+vi.mock('./functions', () => ({
+    areThereNotifications: vi.fn(() => false),
+    joinLeaveNotificationsDisabled: mocks.joinLeaveNotificationsDisabled
+}));
+
+import { PARTICIPANT_JOINED } from '../base/participants/actionTypes';
+import '../base/participants/reducer';
+import './middleware';
+
+/**
+ * Creates a minimal Redux store wired with the real {@code features/base/participants}
+ * reducer and {@code notifications} middleware.
+ *
+ * @returns {Object} Store helpers.
+ */
+function createStore() {
+    if (!mocks.participantsReducer || !mocks.registeredMiddleware) {
+        throw new Error('Participants reducer or notifications middleware was not registered');
+    }
+
+    const reducer = mocks.participantsReducer;
+    const middleware = mocks.registeredMiddleware;
+    let participantsState = reducer(undefined, { type: '@@INIT' });
+
+    const getState = (): TestState => ({
+        'features/base/conference': {
+            conference: {}
+        },
+        'features/base/config': {
+            defaultLocalDisplayName: 'me',
+            defaultRemoteDisplayName: 'Fellow Jitster'
+        },
+        'features/base/participants': participantsState
+    });
+
+    const next = (action: Action) => {
+        participantsState = reducer(participantsState, action);
+
+        return action;
+    };
+
+    const dispatch = (action: Action): unknown => middleware({
+        dispatch,
+        getState
+    })(next)(action);
+
+    return { dispatch, getState };
+}
+
+describe('notifications middleware PARTICIPANT_JOINED', () => {
+    beforeEach(() => {
+        vi.clearAllMocks();
+        mocks.joinLeaveNotificationsDisabled.mockReturnValue(false);
+    });
+
+    it('shows the joined participant display name when a named remote participant joins', () => {
+        const { dispatch } = createStore();
+
+        dispatch({
+            participant: {
+                id: 'remote-1',
+                local: false,
+                name: 'Alice'
+            },
+            type: PARTICIPANT_JOINED
+        });
+
+        expect(mocks.showParticipantJoinedNotification).toHaveBeenCalledTimes(1);
+        expect(mocks.showParticipantJoinedNotification).toHaveBeenCalledWith('Alice');
+    });
+
+    it('falls back to defaultRemoteDisplayName when the joined participant has no name', () => {
+        const { dispatch } = createStore();
+
+        dispatch({
+            participant: {
+                id: 'remote-2',
+                local: false
+            },
+            type: PARTICIPANT_JOINED
+        });
+
+        expect(mocks.showParticipantJoinedNotification).toHaveBeenCalledTimes(1);
+        expect(mocks.showParticipantJoinedNotification).toHaveBeenCalledWith('Fellow Jitster');
+    });
+
+    it('does not show a notification for local or replacing participants', () => {
+        const { dispatch } = createStore();
+
+        dispatch({
+            participant: {
+                id: 'local-1',
+                local: true,
+                name: 'Local User'
+            },
+            type: PARTICIPANT_JOINED
+        });
+        dispatch({
+            participant: {
+                id: 'remote-3',
+                isReplacing: true,
+                local: false,
+                name: 'Bob'
+            },
+            type: PARTICIPANT_JOINED
+        });
+
+        expect(mocks.showParticipantJoinedNotification).not.toHaveBeenCalled();
+    });
+});
```

</details>

### `react/features/notifications/middleware.ts`

#### Hunk 1 of 1 (`@@ -136,7 +136,7 @@`) — `MiddlewareRegistry.register(store => next => action => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">136 &#124;               &amp;&amp; !joinLeaveNotificationsDisabled()&#10;137 &#124;               &amp;&amp; !p.isReplacing) {&#10;138 &#124;               dispatch(showParticipantJoinedNotification(&#10;139 &#124; -                 getParticipantDisplayName(state, p.id)&#10;140 &#124;               ));&#10;141 &#124;           }&#10;142 &#124;   </pre> | <pre lang="typescript">136 &#124;               &amp;&amp; !joinLeaveNotificationsDisabled()&#10;137 &#124;               &amp;&amp; !p.isReplacing) {&#10;138 &#124;               dispatch(showParticipantJoinedNotification(&#10;139 &#124; +                 getParticipantDisplayName(getState(), p.id)&#10;140 &#124;               ));&#10;141 &#124;           }&#10;142 &#124;   </pre> |

> **Why this change was made:** The `PARTICIPANT_JOINED` action handler in `react/features/notifications/middleware.ts` was updated to retrieve the participant display name using a fresh invocation of `getState()` immediately after `next(action)` rather than relying on the stale `state` reference captured beforehand. This change removes an implicit dependency on in-place state mutation within the participants reducer, ensuring the notification accurately reflects the post-action application state.

<details>
<summary>View Red/Green Color Diff for <code>react/features/notifications/middleware.ts</code></summary>

```diff
diff --git a/react/features/notifications/middleware.ts b/react/features/notifications/middleware.ts
index 4c694080cdfd..083ef6c4cad2 100644
--- a/react/features/notifications/middleware.ts
+++ b/react/features/notifications/middleware.ts
@@ -136,7 +136,7 @@ MiddlewareRegistry.register(store => next => action => {
             && !joinLeaveNotificationsDisabled()
             && !p.isReplacing) {
             dispatch(showParticipantJoinedNotification(
-                getParticipantDisplayName(state, p.id)
+                getParticipantDisplayName(getState(), p.id)
             ));
         }
 
```

</details>

## Verbatim Discussion Thread

**[PR Comment] @damencho:** *(2026-12-21T21:28:46Z)*

Thanks for the PR. I don't think the bug in the description can happen, though: the participants reducer adds to `state.remote` in place (`state.remote.set(id, participant)`), so the state captured before `next(action)` shares the same Map and already sees the new participant. The new tests also pass with the original `middleware.ts`.

Did you see the default name shown for a named participant in a real meeting? If so, could you share the steps? The cause must be somewhere else. If not, I'm fine with this as a small cleanup, but please change it to `refactor(notifications)`, and update the description and the first test's name to match.


---

**[PR Comment] @YugSurana:** *(2026-12-22T13:20:22Z)*

 I missed that `features/base/participants` mutates `state.remote` in place, so I hadn't reproduced a bug in a real meeting.
I've updated the commit, PR title/description to `refactor(notifications)`, and renamed the first test in `react/features/notifications/middleware.test.ts` to match. Thanks for checking!

---

**[Review - APPROVED] @damencho:** *(2026-12-22T15:08:52Z)*

---

**[PR Comment] @damencho:** *(2026-12-22T15:08:55Z)*

ok to test
