# [jitsi/jitsi-meet] PR #18805: fix(visitors): run next(action) before checking moderator role on PARTICIPANT_UPDATED

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18805 — fix(visitors): run next(action) before checking moderator role on PARTICIPANT_UPDATED](https://github.com/jitsi/jitsi-meet/pull/18805) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-17T16:38:01Z` |
| **Branches** | `fix/visitors-participant-updated-middleware` → `master` |
| **Diff Stats** | `+297` / `-3` across `2` file(s) |
| **Linked Issue(s)** | [#18803 — visitors middleware reads stale moderator role on PARTICIPANT_UPDATED before next(action)](https://github.com/jitsi/jitsi-meet/issues/18803) |

## AI Summary

- **The Problem (Issue):** The visitors middleware reads the Redux state before calling `next(action)` during a `PARTICIPANT_UPDATED` event, resulting in a stale moderator role check. Because `isLocalParticipantModerator(getState)` still sees the old participant role, newly promoted moderators fail to subscribe to the visitor waiting-queue WebSocket or see the sticky notification.
- **The Solution (PR):** The visitors middleware was updated to invoke `next(action)` prior to running `_handleQueueAndNotification` so that Redux state reflects the updated participant role. Additionally, three unit tests were added to verify the queue subscription and notification behaviors for participant promotion scenarios.

## Code Changes

### `react/features/visitors/middleware.test.ts` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,278 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="typescript">  1 &#124; + import { beforeEach, describe, expect, it, vi } from 'vitest';&#10;  2 &#124; + &#10;  3 &#124; + import { PARTICIPANT&#95;UPDATED } from '../base/participants/actionTypes';&#10;  4 &#124; + import { NOTIFICATION&#95;TIMEOUT&#95;TYPE, VISITORS&#95;NOT&#95;LIVE&#95;NOTIFICATION&#95;ID } from '../notifications/constants';&#10;  5 &#124; + &#10;  6 &#124; + interface IParticipantUpdate {&#10;  7 &#124; +     id&#58; string;&#10;  8 &#124; +     name?&#58; string;&#10;  9 &#124; +     role?&#58; string;&#10; 10 &#124; + }&#10; 11 &#124; + &#10; 12 &#124; + interface IParticipantUpdatedAction {&#10; 13 &#124; +     participant&#58; IParticipantUpdate;&#10; 14 &#124; +     type&#58; string;&#10; 15 &#124; + }&#10; 16 &#124; + &#10; 17 &#124; + interface ITestState {&#10; 18 &#124; +     'features/base/conference'&#58; {&#10; 19 &#124; +         metadata&#58; { visitors&#58; { live&#58; boolean; }; };&#10; 20 &#124; +         room&#58; string;&#10; 21 &#124; +     };&#10; 22 &#124; +     'features/base/config'&#58; {&#10; 23 &#124; +         hosts&#58; { muc&#58; string; };&#10; 24 &#124; +         visitors&#58; { queueService&#58; string; };&#10; 25 &#124; +     };&#10; 26 &#124; +     'features/base/jwt'&#58; { jwt&#58; string; };&#10; 27 &#124; +     'features/base/participants'&#58; {&#10; 28 &#124; +         local&#58; { id&#58; string; local&#58; boolean; name?&#58; string; role&#58; string; };&#10; 29 &#124; +     };&#10; 30 &#124; +     'features/visitors'&#58; { count&#58; number; inQueue&#58; boolean; };&#10; 31 &#124; + }&#10; 32 &#124; + &#10; 33 &#124; + type NextFn = (action&#58; IParticipantUpdatedAction) =&gt; IParticipantUpdatedAction;&#10; 34 &#124; + type MiddlewareFn = (store&#58; { dispatch&#58; Function; getState&#58; () =&gt; ITestState; }) =&gt; (next&#58; NextFn) =&gt; NextFn;&#10; 35 &#124; + &#10; 36 &#124; + const mocks = vi.hoisted(() =&gt; {&#10; 37 &#124; +     return {&#10; 38 &#124; +         hideNotification&#58; vi.fn((uid&#58; string) =&gt; ({ type&#58; 'HIDE&#95;NOTIFICATION', uid })),&#10; 39 &#124; +         registeredMiddleware&#58; undefined as MiddlewareFn &#124; undefined,&#10; 40 &#124; +         showNotification&#58; vi.fn((props&#58; unknown, timeout&#58; unknown) =&gt; ({ props, timeout, type&#58; 'SHOW&#95;NOTIFICATION' })),&#10; 41 &#124; +         wsConnect&#58; vi.fn(),&#10; 42 &#124; +         wsDisconnect&#58; vi.fn(),&#10; 43 &#124; +         wsIsActive&#58; vi.fn(() =&gt; false)&#10; 44 &#124; +     };&#10; 45 &#124; + });&#10; 46 &#124; + &#10; 47 &#124; + vi.mock('i18next', () =&gt; ({ default&#58; { t&#58; vi.fn() } }));&#10; 48 &#124; + vi.mock('react-redux', () =&gt; ({ batch&#58; (fn&#58; Function) =&gt; fn() }));&#10; 49 &#124; + vi.mock('../base/config/functions.any', () =&gt; ({ getPageUnloadEventName&#58; () =&gt; 'beforeunload' }));&#10; 50 &#124; + vi.mock('../base/connection/actions', () =&gt; ({ connect&#58; vi.fn(), setPreferVisitor&#58; vi.fn() }));&#10; 51 &#124; + vi.mock('../base/connection/actions.any', () =&gt; ({ disconnect&#58; vi.fn() }));&#10; 52 &#124; + vi.mock('../base/dialog/actions', () =&gt; ({ openDialog&#58; vi.fn() }));&#10; 53 &#124; + vi.mock('../base/lib-jitsi-meet', () =&gt; ({&#10; 54 &#124; +     JitsiConferenceEvents&#58; {},&#10; 55 &#124; +     JitsiConnectionErrors&#58; {}&#10; 56 &#124; + }));&#10; 57 &#124; + vi.mock('../base/participants/actions', () =&gt; ({ raiseHand&#58; vi.fn() }));&#10; 58 &#124; + vi.mock('../base/participants/functions', () =&gt; ({&#10; 59 &#124; +     getLocalParticipant&#58; (state&#58; ITestState) =&gt; state&#91;'features/base/participants'&#93;.local,&#10; 60 &#124; +     getParticipantById&#58; vi.fn(),&#10; 61 &#124; +     isLocalParticipantModerator&#58; (stateful&#58; ITestState &#124; (() =&gt; ITestState)) =&gt; {&#10; 62 &#124; +         const state = typeof stateful === 'function' ? stateful() &#58; stateful;&#10; 63 &#124; + &#10; 64 &#124; +         return state&#91;'features/base/participants'&#93;.local?.role === 'moderator';&#10; 65 &#124; +     }&#10; 66 &#124; + }));&#10; 67 &#124; + vi.mock('../base/redux/MiddlewareRegistry', () =&gt; ({&#10; 68 &#124; +     default&#58; {&#10; 69 &#124; +         register&#58; (middleware&#58; MiddlewareFn) =&gt; {&#10; 70 &#124; +             mocks.registeredMiddleware = middleware;&#10; 71 &#124; +         }&#10; 72 &#124; +     }&#10; 73 &#124; + }));&#10; 74 &#124; + vi.mock('../base/ui/constants.any', () =&gt; ({ BUTTON&#95;TYPES&#58; { PRIMARY&#58; 'primary' } }));&#10; 75 &#124; + vi.mock('../notifications/actions', () =&gt; ({&#10; 76 &#124; +     hideNotification&#58; mocks.hideNotification,&#10; 77 &#124; +     showNotification&#58; mocks.showNotification&#10; 78 &#124; + }));&#10; 79 &#124; + vi.mock('../participants-pane/actions', () =&gt; ({ open&#58; vi.fn() }));&#10; 80 &#124; + vi.mock('../prejoin/actions', () =&gt; ({ joinConference&#58; vi.fn() }));&#10; 81 &#124; + vi.mock('./VisitorsListWebsocketClient', () =&gt; ({&#10; 82 &#124; +     VisitorsListWebsocketClient&#58; { getInstance&#58; () =&gt; ({ connectVisitorsList&#58; vi.fn(), disconnect&#58; vi.fn() }) }&#10; 83 &#124; + }));&#10; 84 &#124; + vi.mock('./actions', () =&gt; ({&#10; 85 &#124; +     approveRequest&#58; vi.fn(),&#10; 86 &#124; +     clearPromotionRequest&#58; vi.fn(),&#10; 87 &#124; +     denyRequest&#58; vi.fn(),&#10; 88 &#124; +     goLive&#58; vi.fn(),&#10; 89 &#124; +     promotionRequestReceived&#58; vi.fn(),&#10; 90 &#124; +     setInVisitorsQueue&#58; vi.fn(),&#10; 91 &#124; +     setVisitorDemoteActor&#58; vi.fn(),&#10; 92 &#124; +     setVisitorsSupported&#58; vi.fn(),&#10; 93 &#124; +     updateVisitorsInQueueCount&#58; vi.fn(),&#10; 94 &#124; +     updateVisitorsList&#58; vi.fn()&#10; 95 &#124; + }));&#10; 96 &#124; + vi.mock('./components', () =&gt; ({ JoinMeetingDialog&#58; () =&gt; null }));&#10; 97 &#124; + vi.mock('./functions', () =&gt; ({&#10; 98 &#124; +     getPromotionRequests&#58; () =&gt; &#91;&#93;,&#10; 99 &#124; +     getVisitorsInQueueCount&#58; (stateful&#58; ITestState &#124; (() =&gt; ITestState)) =&gt; {&#10;100 &#124; +         const state = typeof stateful === 'function' ? stateful() &#58; stateful;&#10;101 &#124; + &#10;102 &#124; +         return state&#91;'features/visitors'&#93;.count ?? 0;&#10;103 &#124; +     },&#10;104 &#124; +     isVisitorsListEnabled&#58; () =&gt; false&#10;105 &#124; + }));&#10;106 &#124; + vi.mock('./logger', () =&gt; ({ default&#58; { debug&#58; vi.fn(), error&#58; vi.fn(), info&#58; vi.fn(), warn&#58; vi.fn() } }));&#10;107 &#124; + vi.mock('./websocket-client', () =&gt; ({&#10;108 &#124; +     WebsocketClient&#58; {&#10;109 &#124; +         getInstance&#58; () =&gt; ({&#10;110 &#124; +             connect&#58; mocks.wsConnect,&#10;111 &#124; +             disconnect&#58; mocks.wsDisconnect,&#10;112 &#124; +             isActive&#58; mocks.wsIsActive&#10;113 &#124; +         })&#10;114 &#124; +     }&#10;115 &#124; + }));&#10;116 &#124; + &#10;117 &#124; + import './middleware';&#10;118 &#124; + &#10;119 &#124; + /&#42;&#42;&#10;120 &#124; +  &#42; Creates a minimal typed store harness for testing {&#64;code PARTICIPANT&#95;UPDATED} in the visitors middleware.&#10;121 &#124; +  &#42;&#10;122 &#124; +  &#42; &#64;param {Object} &#91;options&#93; - Initial state overrides.&#10;123 &#124; +  &#42; &#64;returns {Object} The store harness with an {&#64;code invoke} helper.&#10;124 &#124; +  &#42;/&#10;125 &#124; + function createTestStore(options&#58; {&#10;126 &#124; +     count?&#58; number;&#10;127 &#124; +     inQueue?&#58; boolean;&#10;128 &#124; +     live?&#58; boolean;&#10;129 &#124; +     role?&#58; string;&#10;130 &#124; + } = {}) {&#10;131 &#124; +     const { count = 0, inQueue = false, live = false, role = 'participant' } = options;&#10;132 &#124; + &#10;133 &#124; +     let state&#58; ITestState = {&#10;134 &#124; +         'features/base/conference'&#58; {&#10;135 &#124; +             metadata&#58; { visitors&#58; { live } },&#10;136 &#124; +             room&#58; 'test-room'&#10;137 &#124; +         },&#10;138 &#124; +         'features/base/config'&#58; {&#10;139 &#124; +             hosts&#58; { muc&#58; 'conference.example.com' },&#10;140 &#124; +             visitors&#58; { queueService&#58; 'queue.example.com' }&#10;141 &#124; +         },&#10;142 &#124; +         'features/base/jwt'&#58; { jwt&#58; 'test-jwt' },&#10;143 &#124; +         'features/base/participants'&#58; {&#10;144 &#124; +             local&#58; { id&#58; 'local-1', local&#58; true, role }&#10;145 &#124; +         },&#10;146 &#124; +         'features/visitors'&#58; { count, inQueue }&#10;147 &#124; +     };&#10;148 &#124; + &#10;149 &#124; +     const dispatch = vi.fn((action&#58; unknown) =&gt; action);&#10;150 &#124; +     const getState = vi.fn(() =&gt; state);&#10;151 &#124; +     const next = vi.fn((action&#58; IParticipantUpdatedAction) =&gt; {&#10;152 &#124; +         if (action.type === PARTICIPANT&#95;UPDATED&#10;153 &#124; +                 &amp;&amp; action.participant.id === state&#91;'features/base/participants'&#93;.local.id) {&#10;154 &#124; +             state = {&#10;155 &#124; +                 ...state,&#10;156 &#124; +                 'features/base/participants'&#58; {&#10;157 &#124; +                     local&#58; {&#10;158 &#124; +                         ...state&#91;'features/base/participants'&#93;.local,&#10;159 &#124; +                         ...action.participant&#10;160 &#124; +                     }&#10;161 &#124; +                 }&#10;162 &#124; +             };&#10;163 &#124; +         }&#10;164 &#124; + &#10;165 &#124; +         return action;&#10;166 &#124; +     });&#10;167 &#124; + &#10;168 &#124; +     const invoke = (participant&#58; IParticipantUpdate) =&gt;&#10;169 &#124; +         mocks.registeredMiddleware!({ dispatch, getState })(next)({&#10;170 &#124; +             participant,&#10;171 &#124; +             type&#58; PARTICIPANT&#95;UPDATED&#10;172 &#124; +         });&#10;173 &#124; + &#10;174 &#124; +     return { dispatch, getState, invoke, next };&#10;175 &#124; + }&#10;176 &#124; + &#10;177 &#124; + describe('visitors middleware PARTICIPANT&#95;UPDATED', () =&gt; {&#10;178 &#124; +     beforeEach(() =&gt; {&#10;179 &#124; +         vi.clearAllMocks();&#10;180 &#124; +         mocks.wsIsActive.mockReturnValue(false);&#10;181 &#124; +     });&#10;182 &#124; + &#10;183 &#124; +     it('subscribes to visitor queue and shows go-live notification when local participant becomes moderator', () =&gt; {&#10;184 &#124; +         const { invoke, next } = createTestStore({ count&#58; 3, live&#58; false, role&#58; 'participant' });&#10;185 &#124; + &#10;186 &#124; +         invoke({ id&#58; 'local-1', role&#58; 'moderator' });&#10;187 &#124; + &#10;188 &#124; +         expect(next).toHaveBeenCalledTimes(1);&#10;189 &#124; +         expect(mocks.wsConnect).toHaveBeenCalledTimes(1);&#10;190 &#124; +         expect(mocks.wsConnect).toHaveBeenCalledWith(&#10;191 &#124; +             'wss&#58;//queue.example.com/visitor/websocket',&#10;192 &#124; +             '/secured/conference/state/topic.test-room&#64;conference.example.com',&#10;193 &#124; +             expect.any(Function),&#10;194 &#124; +             'test-jwt'&#10;195 &#124; +         );&#10;196 &#124; +         expect(mocks.showNotification).toHaveBeenCalledWith(&#10;197 &#124; +             expect.objectContaining({&#10;198 &#124; +                 descriptionArguments&#58; { waitingVisitors&#58; 3 },&#10;199 &#124; +                 uid&#58; VISITORS&#95;NOT&#95;LIVE&#95;NOTIFICATION&#95;ID&#10;200 &#124; +             }),&#10;201 &#124; +             NOTIFICATION&#95;TIMEOUT&#95;TYPE.STICKY&#10;202 &#124; +         );&#10;203 &#124; +     });&#10;204 &#124; + &#10;205 &#124; +     it('does nothing when local participant remains a non-moderator', () =&gt; {&#10;206 &#124; +         const { invoke, next } = createTestStore({ live&#58; false, role&#58; 'participant' });&#10;207 &#124; + &#10;208 &#124; +         invoke({ id&#58; 'local-1', name&#58; 'Alice' });&#10;209 &#124; + &#10;210 &#124; +         expect(next).toHaveBeenCalledTimes(1);&#10;211 &#124; +         expect(mocks.wsConnect).not.toHaveBeenCalled();&#10;212 &#124; +         expect(mocks.showNotification).not.toHaveBeenCalled();&#10;213 &#124; +     });&#10;214 &#124; + &#10;215 &#124; +     it('hides go-live notification and disconnects queue when local participant becomes moderator in a live meeting', () =&gt; {&#10;216 &#124; +         const { invoke, next } = createTestStore({ live&#58; true, role&#58; 'participant' });&#10;217 &#124; + &#10;218 &#124; +         invoke({ id&#58; 'local-1', role&#58; 'moderator' });&#10;219 &#124; + &#10;220 &#124; +         expect(next).toHaveBeenCalledTimes(1);&#10;221 &#124; +         expect(mocks.wsConnect).not.toHaveBeenCalled();&#10;222 &#124; +         expect(mocks.hideNotification).toHaveBeenCalledWith(VISITORS&#95;NOT&#95;LIVE&#95;NOTIFICATION&#95;ID);&#10;223 &#124; +         expect(mocks.wsDisconnect).toHaveBeenCalledTimes(1);&#10;224 &#124; +     });&#10;225 &#124; + &#10;226 &#124; +     it('does not repeat queue or notification handling when moderator role does not change and socket is open', () =&gt; {&#10;227 &#124; +         mocks.wsIsActive.mockReturnValue(true);&#10;228 &#124; + &#10;229 &#124; +         const { invoke, next } = createTestStore({ count&#58; 2, live&#58; false, role&#58; 'moderator' });&#10;230 &#124; + &#10;231 &#124; +         invoke({ id&#58; 'remote-2', name&#58; 'Bob' });&#10;232 &#124; +         invoke({ id&#58; 'local-1', name&#58; 'Mod Alice' });&#10;233 &#124; + &#10;234 &#124; +         expect(next).toHaveBeenCalledTimes(2);&#10;235 &#124; +         expect(mocks.wsConnect).not.toHaveBeenCalled();&#10;236 &#124; +         expect(mocks.showNotification).not.toHaveBeenCalled();&#10;237 &#124; +         expect(mocks.hideNotification).not.toHaveBeenCalled();&#10;238 &#124; +         expect(mocks.wsDisconnect).not.toHaveBeenCalled();&#10;239 &#124; +     });&#10;240 &#124; + &#10;241 &#124; +     it('re-subscribes to visitor queue when a moderator&#92;'s queue websocket is closed', () =&gt; {&#10;242 &#124; +         mocks.wsIsActive.mockReturnValue(false);&#10;243 &#124; + &#10;244 &#124; +         const { invoke, next } = createTestStore({ count&#58; 4, live&#58; false, role&#58; 'moderator' });&#10;245 &#124; + &#10;246 &#124; +         invoke({ id&#58; 'remote-2', name&#58; 'Bob' });&#10;247 &#124; + &#10;248 &#124; +         expect(next).toHaveBeenCalledTimes(1);&#10;249 &#124; +         expect(mocks.wsConnect).toHaveBeenCalledTimes(1);&#10;250 &#124; +         expect(mocks.showNotification).toHaveBeenCalledWith(&#10;251 &#124; +             expect.objectContaining({&#10;252 &#124; +                 descriptionArguments&#58; { waitingVisitors&#58; 4 },&#10;253 &#124; +                 uid&#58; VISITORS&#95;NOT&#95;LIVE&#95;NOTIFICATION&#95;ID&#10;254 &#124; +             }),&#10;255 &#124; +             NOTIFICATION&#95;TIMEOUT&#95;TYPE.STICKY&#10;256 &#124; +         );&#10;257 &#124; +     });&#10;258 &#124; + &#10;259 &#124; +     it('cleans up go-live notification and queue websocket when a moderator loses the role', () =&gt; {&#10;260 &#124; +         const { invoke, next } = createTestStore({ inQueue&#58; false, live&#58; false, role&#58; 'moderator' });&#10;261 &#124; + &#10;262 &#124; +         invoke({ id&#58; 'local-1', role&#58; 'participant' });&#10;263 &#124; + &#10;264 &#124; +         expect(next).toHaveBeenCalledTimes(1);&#10;265 &#124; +         expect(mocks.hideNotification).toHaveBeenCalledWith(VISITORS&#95;NOT&#95;LIVE&#95;NOTIFICATION&#95;ID);&#10;266 &#124; +         expect(mocks.wsDisconnect).toHaveBeenCalledTimes(1);&#10;267 &#124; +     });&#10;268 &#124; + &#10;269 &#124; +     it('does not disconnect queue websocket on moderator demotion if user is in the visitor queue', () =&gt; {&#10;270 &#124; +         const { invoke, next } = createTestStore({ inQueue&#58; true, live&#58; false, role&#58; 'moderator' });&#10;271 &#124; + &#10;272 &#124; +         invoke({ id&#58; 'local-1', role&#58; 'participant' });&#10;273 &#124; + &#10;274 &#124; +         expect(next).toHaveBeenCalledTimes(1);&#10;275 &#124; +         expect(mocks.hideNotification).toHaveBeenCalledWith(VISITORS&#95;NOT&#95;LIVE&#95;NOTIFICATION&#95;ID);&#10;276 &#124; +         expect(mocks.wsDisconnect).not.toHaveBeenCalled();&#10;277 &#124; +     });&#10;278 &#124; + });</pre> |

> **Why this change was made:** A comprehensive test suite was added to `react/features/visitors/middleware.test.ts` to validate the visitor middleware behavior specifically for `PARTICIPANT_UPDATED` actions. These tests configure a test store harness with mock state transitions to verify that local participant role promotions and demotions correctly trigger or clean up WebSocket subscriptions and sticky notifications. The new tests confirm that state checks properly evaluate updated store values rather than stale pre-action data.

<details>
<summary>View Red/Green Color Diff for <code>react/features/visitors/middleware.test.ts</code></summary>

```diff
diff --git a/react/features/visitors/middleware.test.ts b/react/features/visitors/middleware.test.ts
new file mode 100644
index 000000000000..08a20a7d721e
--- /dev/null
+++ b/react/features/visitors/middleware.test.ts
@@ -0,0 +1,278 @@
+import { beforeEach, describe, expect, it, vi } from 'vitest';
+
+import { PARTICIPANT_UPDATED } from '../base/participants/actionTypes';
+import { NOTIFICATION_TIMEOUT_TYPE, VISITORS_NOT_LIVE_NOTIFICATION_ID } from '../notifications/constants';
+
+interface IParticipantUpdate {
+    id: string;
+    name?: string;
+    role?: string;
+}
+
+interface IParticipantUpdatedAction {
+    participant: IParticipantUpdate;
+    type: string;
+}
+
+interface ITestState {
+    'features/base/conference': {
+        metadata: { visitors: { live: boolean; }; };
+        room: string;
+    };
+    'features/base/config': {
+        hosts: { muc: string; };
+        visitors: { queueService: string; };
+    };
+    'features/base/jwt': { jwt: string; };
+    'features/base/participants': {
+        local: { id: string; local: boolean; name?: string; role: string; };
+    };
+    'features/visitors': { count: number; inQueue: boolean; };
+}
+
+type NextFn = (action: IParticipantUpdatedAction) => IParticipantUpdatedAction;
+type MiddlewareFn = (store: { dispatch: Function; getState: () => ITestState; }) => (next: NextFn) => NextFn;
+
+const mocks = vi.hoisted(() => {
+    return {
+        hideNotification: vi.fn((uid: string) => ({ type: 'HIDE_NOTIFICATION', uid })),
+        registeredMiddleware: undefined as MiddlewareFn | undefined,
+        showNotification: vi.fn((props: unknown, timeout: unknown) => ({ props, timeout, type: 'SHOW_NOTIFICATION' })),
+        wsConnect: vi.fn(),
+        wsDisconnect: vi.fn(),
+        wsIsActive: vi.fn(() => false)
+    };
+});
+
+vi.mock('i18next', () => ({ default: { t: vi.fn() } }));
+vi.mock('react-redux', () => ({ batch: (fn: Function) => fn() }));
+vi.mock('../base/config/functions.any', () => ({ getPageUnloadEventName: () => 'beforeunload' }));
+vi.mock('../base/connection/actions', () => ({ connect: vi.fn(), setPreferVisitor: vi.fn() }));
+vi.mock('../base/connection/actions.any', () => ({ disconnect: vi.fn() }));
+vi.mock('../base/dialog/actions', () => ({ openDialog: vi.fn() }));
+vi.mock('../base/lib-jitsi-meet', () => ({
+    JitsiConferenceEvents: {},
+    JitsiConnectionErrors: {}
+}));
+vi.mock('../base/participants/actions', () => ({ raiseHand: vi.fn() }));
+vi.mock('../base/participants/functions', () => ({
+    getLocalParticipant: (state: ITestState) => state['features/base/participants'].local,
+    getParticipantById: vi.fn(),
+    isLocalParticipantModerator: (stateful: ITestState | (() => ITestState)) => {
+        const state = typeof stateful === 'function' ? stateful() : stateful;
+
+        return state['features/base/participants'].local?.role === 'moderator';
+    }
+}));
+vi.mock('../base/redux/MiddlewareRegistry', () => ({
+    default: {
+        register: (middleware: MiddlewareFn) => {
+            mocks.registeredMiddleware = middleware;
+        }
+    }
+}));
+vi.mock('../base/ui/constants.any', () => ({ BUTTON_TYPES: { PRIMARY: 'primary' } }));
+vi.mock('../notifications/actions', () => ({
+    hideNotification: mocks.hideNotification,
+    showNotification: mocks.showNotification
+}));
+vi.mock('../participants-pane/actions', () => ({ open: vi.fn() }));
+vi.mock('../prejoin/actions', () => ({ joinConference: vi.fn() }));
+vi.mock('./VisitorsListWebsocketClient', () => ({
+    VisitorsListWebsocketClient: { getInstance: () => ({ connectVisitorsList: vi.fn(), disconnect: vi.fn() }) }
+}));
+vi.mock('./actions', () => ({
+    approveRequest: vi.fn(),
+    clearPromotionRequest: vi.fn(),
+    denyRequest: vi.fn(),
+    goLive: vi.fn(),
+    promotionRequestReceived: vi.fn(),
+    setInVisitorsQueue: vi.fn(),
+    setVisitorDemoteActor: vi.fn(),
+    setVisitorsSupported: vi.fn(),
+    updateVisitorsInQueueCount: vi.fn(),
+    updateVisitorsList: vi.fn()
+}));
+vi.mock('./components', () => ({ JoinMeetingDialog: () => null }));
+vi.mock('./functions', () => ({
+    getPromotionRequests: () => [],
+    getVisitorsInQueueCount: (stateful: ITestState | (() => ITestState)) => {
+        const state = typeof stateful === 'function' ? stateful() : stateful;
+
+        return state['features/visitors'].count ?? 0;
+    },
+    isVisitorsListEnabled: () => false
+}));
+vi.mock('./logger', () => ({ default: { debug: vi.fn(), error: vi.fn(), info: vi.fn(), warn: vi.fn() } }));
+vi.mock('./websocket-client', () => ({
+    WebsocketClient: {
+        getInstance: () => ({
+            connect: mocks.wsConnect,
+            disconnect: mocks.wsDisconnect,
+            isActive: mocks.wsIsActive
+        })
+    }
+}));
+
+import './middleware';
+
+/**
+ * Creates a minimal typed store harness for testing {@code PARTICIPANT_UPDATED} in the visitors middleware.
+ *
+ * @param {Object} [options] - Initial state overrides.
+ * @returns {Object} The store harness with an {@code invoke} helper.
+ */
+function createTestStore(options: {
+    count?: number;
+    inQueue?: boolean;
+    live?: boolean;
+    role?: string;
+} = {}) {
+    const { count = 0, inQueue = false, live = false, role = 'participant' } = options;
+
+    let state: ITestState = {
+        'features/base/conference': {
+            metadata: { visitors: { live } },
+            room: 'test-room'
+        },
+        'features/base/config': {
+            hosts: { muc: 'conference.example.com' },
+            visitors: { queueService: 'queue.example.com' }
+        },
+        'features/base/jwt': { jwt: 'test-jwt' },
+        'features/base/participants': {
+            local: { id: 'local-1', local: true, role }
+        },
+        'features/visitors': { count, inQueue }
+    };
+
+    const dispatch = vi.fn((action: unknown) => action);
+    const getState = vi.fn(() => state);
+    const next = vi.fn((action: IParticipantUpdatedAction) => {
+        if (action.type === PARTICIPANT_UPDATED
+                && action.participant.id === state['features/base/participants'].local.id) {
+            state = {
+                ...state,
+                'features/base/participants': {
+                    local: {
+                        ...state['features/base/participants'].local,
+                        ...action.participant
+                    }
+                }
+            };
+        }
+
+        return action;
+    });
+
+    const invoke = (participant: IParticipantUpdate) =>
+        mocks.registeredMiddleware!({ dispatch, getState })(next)({
+            participant,
+            type: PARTICIPANT_UPDATED
+        });
+
+    return { dispatch, getState, invoke, next };
+}
+
+describe('visitors middleware PARTICIPANT_UPDATED', () => {
+    beforeEach(() => {
+        vi.clearAllMocks();
+        mocks.wsIsActive.mockReturnValue(false);
+    });
+
+    it('subscribes to visitor queue and shows go-live notification when local participant becomes moderator', () => {
+        const { invoke, next } = createTestStore({ count: 3, live: false, role: 'participant' });
+
+        invoke({ id: 'local-1', role: 'moderator' });
+
+        expect(next).toHaveBeenCalledTimes(1);
+        expect(mocks.wsConnect).toHaveBeenCalledTimes(1);
+        expect(mocks.wsConnect).toHaveBeenCalledWith(
+            'wss://queue.example.com/visitor/websocket',
+            '/secured/conference/state/topic.test-room@conference.example.com',
+            expect.any(Function),
+            'test-jwt'
+        );
+        expect(mocks.showNotification).toHaveBeenCalledWith(
+            expect.objectContaining({
+                descriptionArguments: { waitingVisitors: 3 },
+                uid: VISITORS_NOT_LIVE_NOTIFICATION_ID
+            }),
+            NOTIFICATION_TIMEOUT_TYPE.STICKY
+        );
+    });
+
+    it('does nothing when local participant remains a non-moderator', () => {
+        const { invoke, next } = createTestStore({ live: false, role: 'participant' });
+
+        invoke({ id: 'local-1', name: 'Alice' });
+
+        expect(next).toHaveBeenCalledTimes(1);
+        expect(mocks.wsConnect).not.toHaveBeenCalled();
+        expect(mocks.showNotification).not.toHaveBeenCalled();
+    });
+
+    it('hides go-live notification and disconnects queue when local participant becomes moderator in a live meeting', () => {
+        const { invoke, next } = createTestStore({ live: true, role: 'participant' });
+
+        invoke({ id: 'local-1', role: 'moderator' });
+
+        expect(next).toHaveBeenCalledTimes(1);
+        expect(mocks.wsConnect).not.toHaveBeenCalled();
+        expect(mocks.hideNotification).toHaveBeenCalledWith(VISITORS_NOT_LIVE_NOTIFICATION_ID);
+        expect(mocks.wsDisconnect).toHaveBeenCalledTimes(1);
+    });
+
+    it('does not repeat queue or notification handling when moderator role does not change and socket is open', () => {
+        mocks.wsIsActive.mockReturnValue(true);
+
+        const { invoke, next } = createTestStore({ count: 2, live: false, role: 'moderator' });
+
+        invoke({ id: 'remote-2', name: 'Bob' });
+        invoke({ id: 'local-1', name: 'Mod Alice' });
+
+        expect(next).toHaveBeenCalledTimes(2);
+        expect(mocks.wsConnect).not.toHaveBeenCalled();
+        expect(mocks.showNotification).not.toHaveBeenCalled();
+        expect(mocks.hideNotification).not.toHaveBeenCalled();
+        expect(mocks.wsDisconnect).not.toHaveBeenCalled();
+    });
+
+    it('re-subscribes to visitor queue when a moderator\'s queue websocket is closed', () => {
+        mocks.wsIsActive.mockReturnValue(false);
+
+        const { invoke, next } = createTestStore({ count: 4, live: false, role: 'moderator' });
+
+        invoke({ id: 'remote-2', name: 'Bob' });
+
+        expect(next).toHaveBeenCalledTimes(1);
+        expect(mocks.wsConnect).toHaveBeenCalledTimes(1);
+        expect(mocks.showNotification).toHaveBeenCalledWith(
+            expect.objectContaining({
+                descriptionArguments: { waitingVisitors: 4 },
+                uid: VISITORS_NOT_LIVE_NOTIFICATION_ID
+            }),
+            NOTIFICATION_TIMEOUT_TYPE.STICKY
+        );
+    });
+
+    it('cleans up go-live notification and queue websocket when a moderator loses the role', () => {
+        const { invoke, next } = createTestStore({ inQueue: false, live: false, role: 'moderator' });
+
+        invoke({ id: 'local-1', role: 'participant' });
+
+        expect(next).toHaveBeenCalledTimes(1);
+        expect(mocks.hideNotification).toHaveBeenCalledWith(VISITORS_NOT_LIVE_NOTIFICATION_ID);
+        expect(mocks.wsDisconnect).toHaveBeenCalledTimes(1);
+    });
+
+    it('does not disconnect queue websocket on moderator demotion if user is in the visitor queue', () => {
+        const { invoke, next } = createTestStore({ inQueue: true, live: false, role: 'moderator' });
+
+        invoke({ id: 'local-1', role: 'participant' });
+
+        expect(next).toHaveBeenCalledTimes(1);
+        expect(mocks.hideNotification).toHaveBeenCalledWith(VISITORS_NOT_LIVE_NOTIFICATION_ID);
+        expect(mocks.wsDisconnect).not.toHaveBeenCalled();
+    });
+});
```

</details>

### `react/features/visitors/middleware.ts`

#### Hunk 1 of 1 (`@@ -236,11 +236,27 @@`) — `MiddlewareRegistry.register(({ dispatch, getState }) => next => action => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">236 &#124;           break;&#10;237 &#124;       }&#10;238 &#124;       case PARTICIPANT&#95;UPDATED&#58; {&#10;239 &#124; -         const { metadata } = getState()&#91;'features/base/conference'&#93;;&#10;&#32;&#10;&#32;&#10;240 &#124;   &#10;241 &#124; -         &#95;handleQueueAndNotification(dispatch, getState, metadata);&#10;&#32;&#10;&#32;&#10;242 &#124;   &#10;243 &#124; -         break;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;244 &#124;       }&#10;245 &#124;       case UPDATE&#95;CONFERENCE&#95;METADATA&#58; {&#10;246 &#124;           const { metadata } = action;</pre> | <pre lang="typescript">236 &#124;           break;&#10;237 &#124;       }&#10;238 &#124;       case PARTICIPANT&#95;UPDATED&#58; {&#10;239 &#124; +         const wasModerator = isLocalParticipantModerator(getState);&#10;240 &#124; +         const result = next(action);&#10;241 &#124; +         const isModerator = isLocalParticipantModerator(getState);&#10;242 &#124;   &#10;243 &#124; +         if (isModerator) {&#10;244 &#124; +             const { metadata } = getState()&#91;'features/base/conference'&#93;;&#10;245 &#124; +             const isQueueClosed = metadata?.visitors?.live === false &amp;&amp; !WebsocketClient.getInstance().isActive();&#10;246 &#124;   &#10;247 &#124; +             // The client gives up after several connection errors, so subscribe again if it is closed.&#10;248 &#124; +             if (!wasModerator &#124;&#124; isQueueClosed) {&#10;249 &#124; +                 &#95;handleQueueAndNotification(dispatch, getState, metadata);&#10;250 &#124; +             }&#10;251 &#124; +         } else if (wasModerator) {&#10;252 &#124; +             dispatch(hideNotification(VISITORS&#95;NOT&#95;LIVE&#95;NOTIFICATION&#95;ID));&#10;253 &#124; + &#10;254 &#124; +             if (!getState()&#91;'features/visitors'&#93;.inQueue) {&#10;255 &#124; +                 WebsocketClient.getInstance().disconnect();&#10;256 &#124; +             }&#10;257 &#124; +         }&#10;258 &#124; + &#10;259 &#124; +         return result;&#10;260 &#124;       }&#10;261 &#124;       case UPDATE&#95;CONFERENCE&#95;METADATA&#58; {&#10;262 &#124;           const { metadata } = action;</pre> |

> **Why this change was made:** In `react/features/visitors/middleware.ts`, `next(action)` is now invoked before evaluating `isLocalParticipantModerator(getState)` within the `PARTICIPANT_UPDATED` case. This ordering fix prevents `_handleQueueAndNotification` from reading a stale participant role, ensuring that local role promotions correctly trigger visitor queue subscriptions and UI updates. Additionally, checking state transitions against `wasModerator` allows the middleware to gracefully clean up notifications and disconnect the websocket when a moderator is demoted.

<details>
<summary>View Red/Green Color Diff for <code>react/features/visitors/middleware.ts</code></summary>

```diff
diff --git a/react/features/visitors/middleware.ts b/react/features/visitors/middleware.ts
index 6bc76595ed41..9cd75e2ec856 100644
--- a/react/features/visitors/middleware.ts
+++ b/react/features/visitors/middleware.ts
@@ -236,11 +236,27 @@ MiddlewareRegistry.register(({ dispatch, getState }) => next => action => {
         break;
     }
     case PARTICIPANT_UPDATED: {
-        const { metadata } = getState()['features/base/conference'];
+        const wasModerator = isLocalParticipantModerator(getState);
+        const result = next(action);
+        const isModerator = isLocalParticipantModerator(getState);
 
-        _handleQueueAndNotification(dispatch, getState, metadata);
+        if (isModerator) {
+            const { metadata } = getState()['features/base/conference'];
+            const isQueueClosed = metadata?.visitors?.live === false && !WebsocketClient.getInstance().isActive();
 
-        break;
+            // The client gives up after several connection errors, so subscribe again if it is closed.
+            if (!wasModerator || isQueueClosed) {
+                _handleQueueAndNotification(dispatch, getState, metadata);
+            }
+        } else if (wasModerator) {
+            dispatch(hideNotification(VISITORS_NOT_LIVE_NOTIFICATION_ID));
+
+            if (!getState()['features/visitors'].inQueue) {
+                WebsocketClient.getInstance().disconnect();
+            }
+        }
+
+        return result;
     }
     case UPDATE_CONFERENCE_METADATA: {
         const { metadata } = action;
```

</details>

## Verbatim Discussion Thread

**[Review - COMMENTED] @damencho:** *(2026-12-16T19:12:53Z)*

The fix looks correct. `participantRoleChanged` sends the new role in `PARTICIPANT_UPDATED`, so checking the role before `next(action)` always saw the old one. I ran the new tests: they pass with this change, and the two promotion tests fail with the old source.

**Tests**

- The promotion tests dispatch `{ id, local: true, role }` ([line 130](https://github.com/jitsi/jitsi-meet/blob/5209b039c8c49a5bc300dc22523241469efbb660/react/features/visitors/middleware.test.ts#L130) and [line 230](https://github.com/jitsi/jitsi-meet/blob/5209b039c8c49a5bc300dc22523241469efbb660/react/features/visitors/middleware.test.ts#L230)), but the app dispatches only `{ id, role }`. If someone later adds an `action.participant.local` check to the middleware, the tests would still pass and the bug would be back. Could you drop `local: true` from the role updates and match the local participant by id in `next`?
- Optional: the same state and `next` are repeated in all three tests and typed as `any`. One typed helper would cover it.

**Related cases in the same handler (they were there before this PR, a follow-up is fine)**

- A moderator who loses the role keeps the "Go live" notification, which cannot be closed, and the open queue WebSocket. `_handleQueueAndNotification` returns early for a non-moderator, so nothing is cleaned up, also when another moderator goes live later. I found this by reading the code, I did not reproduce it. The cleanup should not disconnect a visitor who is waiting in the queue, because they use the same client.
- For a moderator, every `PARTICIPANT_UPDATED` of any participant repeats the notification and queue handling. Running it only when the local moderator role changes, comparing before and after `next(action)`, would avoid that.


---

**[PR Comment] @YugSurana:** *(2026-12-16T19:44:32Z)*

Thanks for the review `@damencho`! I've pushed an update addressing both the test feedback and the two related cases in `PARTICIPANT_UPDATED`:

- Updated `visitors/middleware.ts` to compare `isLocalParticipantModerator(getState)` before and after `next(action)`, running `_handleQueueAndNotification` only when the local participant gains the moderator role, and hiding `VISITORS_NOT_LIVE_NOTIFICATION_ID` (and disconnecting `WebsocketClient` if not `inQueue`) when losing it.
- Updated `visitors/middleware.test.ts` to drop `local: true` from the dispatched role updates, match the local participant by `id` in `next`, use a single typed `createTestStore` helper, and cover unchanged-role updates and moderator demotion (with `inQueue: false` and `inQueue: true`).

---

**[Review - COMMENTED] @damencho:** *(2026-12-16T20:44:49Z)*

Thanks for the quick update. All the points from my review are covered, and the new tests fail with the old source.

My suggestion to run the handling only when the role changes has a side effect that I missed: a closed queue WebSocket is not opened again.

`WebsocketClient` gives up after five failed connection attempts. Before, the next `PARTICIPANT_UPDATED` of any participant opened it again for a moderator. Now only a role or metadata change does, so after a longer outage of the queue service the moderator stops getting the count of waiting visitors. The same happens when a moderator is demoted and promoted again before the first `disconnect()` finishes.

I reproduced both in unit tests with the real `WebsocketClient` and a fake STOMP client (not in a browser). This change fixed them:

```ts
if (isModerator) {
    const { metadata } = getState()['features/base/conference'];
    const isQueueClosed = metadata?.visitors?.live === false && !WebsocketClient.getInstance().isActive();

    // The client gives up after several connection errors, so subscribe again if it is closed.
    if (!wasModerator || isQueueClosed) {
        _handleQueueAndNotification(dispatch, getState, metadata);
    }
} else if (wasModerator) {
    dispatch(hideNotification(VISITORS_NOT_LIVE_NOTIFICATION_ID));

    if (!getState()['features/visitors'].inQueue) {
        WebsocketClient.getInstance().disconnect();
    }
}
```

The "does not repeat queue or notification handling" test then needs `mocks.wsIsActive.mockReturnValue(true)`, because that moderator already has an open socket. Could you add this, with a test for a moderator whose socket is closed?

Nit: the JSDoc of `createTestStore` mentions a `dispatchParticipantUpdated` helper, but it is called `invoke`.


---

**[PR Comment] @YugSurana:** *(2026-12-17T06:02:00Z)*

@damencho Good catch on the closed queue WebSocket case! I've pushed the update:

- Updated `PARTICIPANT_UPDATED` in `react/features/visitors/middleware.ts` to also run `_handleQueueAndNotification` for an existing moderator when `metadata?.visitors?.live === false && !WebsocketClient.getInstance().isActive()`.
- Updated `react/features/visitors/middleware.test.ts` to mock `wsIsActive` as `true` in the unchanged-role test, added a test for re-subscribing when a moderator's queue WebSocket is closed, and fixed the `createTestStore` JSDoc nit (`invoke`).

Ready for another look!

---

**[Review - APPROVED] @damencho:** *(2026-12-17T14:00:51Z)*

---

**[PR Comment] @damencho:** *(2026-12-17T14:00:53Z)*

ok to test
