# [jitsi/jitsi-meet] PR #18771: fix(device-selection): read fresh Redux state after getAvailableDevices resolves

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18771 — fix(device-selection): read fresh Redux state after getAvailableDevices resolves](https://github.com/jitsi/jitsi-meet/pull/18771) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-15T23:46:26Z` |
| **Branches** | `fix/device-selection-stale-state` → `master` |
| **Diff Stats** | `+641` / `-16` across `4` file(s) |
| **Linked Issue(s)** | [#18769 — processExternalDeviceRequest checks stale Redux state after async getAvailableDevices()](https://github.com/jitsi/jitsi-meet/issues/18769) |

## AI Summary

- **The Problem (Issue):** `processExternalDeviceRequest` captures Redux state and settings before dispatching `getAvailableDevices()`, leading to stale state checks inside asynchronous callbacks. Consequently, device requests are incorrectly queued instead of immediately resolving with newly fetched devices after permissions are granted.
- **The Solution (PR):** The PR updates the `.then()` callbacks for both `getAvailableDevices` and `getCurrentDevices` to fetch fresh state via `getState()` rather than relying on pre-dispatch variables. It also introduces comprehensive unit tests to verify that fresh state is correctly read after device resolution and that uninitialized labels still trigger proper request queuing.

## Code Changes

### `react/features/base/devices/middleware.web.test.ts` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,298 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="typescript">  1 &#124; + import { beforeEach, describe, expect, it, vi } from 'vitest';&#10;  2 &#124; + &#10;  3 &#124; + const mocks = vi.hoisted(() =&gt; {&#10;  4 &#124; +     return {&#10;  5 &#124; +         processExternalDeviceRequest&#58; vi.fn(),&#10;  6 &#124; +         registeredMiddleware&#58; undefined as any,&#10;  7 &#124; +         removePendingDeviceRequests&#58; vi.fn(() =&gt; ({ type&#58; 'REMOVE&#95;PENDING&#95;DEVICE&#95;REQUESTS' }))&#10;  8 &#124; +     };&#10;  9 &#124; + });&#10; 10 &#124; + &#10; 11 &#124; + vi.mock('../../analytics/AnalyticsEvents', () =&gt; ({ createDevicePermissionDeniedEvent&#58; vi.fn() }));&#10; 12 &#124; + vi.mock('../../analytics/functions', () =&gt; ({ sendAnalytics&#58; vi.fn() }));&#10; 13 &#124; + vi.mock('../../device-permissions/actions.web', () =&gt; ({ ignoreTrackEnd&#58; vi.fn() }));&#10; 14 &#124; + vi.mock('../../device-permissions/functions', () =&gt; ({ shouldShowGuidance&#58; vi.fn() }));&#10; 15 &#124; + vi.mock('../../device-selection/functions', () =&gt; ({&#10; 16 &#124; +     processExternalDeviceRequest&#58; mocks.processExternalDeviceRequest&#10; 17 &#124; + }));&#10; 18 &#124; + vi.mock('../../notifications/actions', () =&gt; ({&#10; 19 &#124; +     showNotification&#58; vi.fn(),&#10; 20 &#124; +     showWarningNotification&#58; vi.fn()&#10; 21 &#124; + }));&#10; 22 &#124; + vi.mock('../../notifications/constants', () =&gt; ({ NOTIFICATION&#95;TIMEOUT&#95;TYPE&#58; {} }));&#10; 23 &#124; + vi.mock('../../prejoin/actions', () =&gt; ({&#10; 24 &#124; +     replaceAudioTrackById&#58; vi.fn(),&#10; 25 &#124; +     replaceVideoTrackById&#58; vi.fn(),&#10; 26 &#124; +     setDeviceStatusWarning&#58; vi.fn()&#10; 27 &#124; + }));&#10; 28 &#124; + vi.mock('../../prejoin/functions', () =&gt; ({ isPrejoinPageVisible&#58; vi.fn() }));&#10; 29 &#124; + vi.mock('../environment/utils', () =&gt; ({ isMobileBrowser&#58; vi.fn() }));&#10; 30 &#124; + vi.mock('../lib-jitsi-meet', () =&gt; {&#10; 31 &#124; +     return {&#10; 32 &#124; +         JitsiMediaDevicesEvents&#58; {},&#10; 33 &#124; +         JitsiTrackErrors&#58; {&#10; 34 &#124; +             CONSTRAINT&#95;FAILED&#58; 'gum.constraint&#95;failed',&#10; 35 &#124; +             GENERAL&#58; 'gum.general',&#10; 36 &#124; +             NOT&#95;FOUND&#58; 'gum.not&#95;found',&#10; 37 &#124; +             PERMISSION&#95;DENIED&#58; 'gum.permission&#95;denied',&#10; 38 &#124; +             TIMEOUT&#58; 'gum.timeout',&#10; 39 &#124; +             UNSUPPORTED&#95;RESOLUTION&#58; 'gum.unsupported&#95;resolution'&#10; 40 &#124; +         },&#10; 41 &#124; +         default&#58; {&#10; 42 &#124; +             mediaDevices&#58; {&#10; 43 &#124; +                 addEventListener&#58; vi.fn(),&#10; 44 &#124; +                 removeEventListener&#58; vi.fn()&#10; 45 &#124; +             }&#10; 46 &#124; +         }&#10; 47 &#124; +     };&#10; 48 &#124; + });&#10; 49 &#124; + vi.mock('../redux/MiddlewareRegistry', () =&gt; {&#10; 50 &#124; +     return {&#10; 51 &#124; +         default&#58; {&#10; 52 &#124; +             register&#58; (middleware&#58; any) =&gt; {&#10; 53 &#124; +                 mocks.registeredMiddleware = middleware;&#10; 54 &#124; +             }&#10; 55 &#124; +         }&#10; 56 &#124; +     };&#10; 57 &#124; + });&#10; 58 &#124; + vi.mock('../settings/actions', () =&gt; ({ updateSettings&#58; vi.fn() }));&#10; 59 &#124; + vi.mock('../tracks/functions', () =&gt; ({ getLocalTrack&#58; vi.fn() }));&#10; 60 &#124; + vi.mock('./actions', () =&gt; ({&#10; 61 &#124; +     devicePermissionStatusChanged&#58; vi.fn(),&#10; 62 &#124; +     devicePermissionsChanged&#58; vi.fn(),&#10; 63 &#124; +     removePendingDeviceRequests&#58; mocks.removePendingDeviceRequests,&#10; 64 &#124; +     setAudioInputDevice&#58; vi.fn(),&#10; 65 &#124; +     setAudioOutputDevice&#58; vi.fn(),&#10; 66 &#124; +     setVideoInputDevice&#58; vi.fn()&#10; 67 &#124; + }));&#10; 68 &#124; + vi.mock('./functions', async importOriginal =&gt; {&#10; 69 &#124; +     const actual = await importOriginal&lt;typeof import('./functions.web')&gt;();&#10; 70 &#124; + &#10; 71 &#124; +     return {&#10; 72 &#124; +         ...actual,&#10; 73 &#124; +         logDevices&#58; vi.fn()&#10; 74 &#124; +     };&#10; 75 &#124; + });&#10; 76 &#124; + &#10; 77 &#124; + import { UPDATE&#95;DEVICE&#95;LIST } from './actionTypes';&#10; 78 &#124; + import './middleware.web';&#10; 79 &#124; + &#10; 80 &#124; + describe('base/devices middleware UPDATE&#95;DEVICE&#95;LIST', () =&gt; {&#10; 81 &#124; +     const unlabeledMic = {&#10; 82 &#124; +         deviceId&#58; '',&#10; 83 &#124; +         groupId&#58; '',&#10; 84 &#124; +         kind&#58; 'audioinput',&#10; 85 &#124; +         label&#58; ''&#10; 86 &#124; +     } as MediaDeviceInfo;&#10; 87 &#124; +     const labeledMic = {&#10; 88 &#124; +         deviceId&#58; 'built-in-mic',&#10; 89 &#124; +         groupId&#58; 'built-in',&#10; 90 &#124; +         kind&#58; 'audioinput',&#10; 91 &#124; +         label&#58; 'Built-in Microphone'&#10; 92 &#124; +     } as MediaDeviceInfo;&#10; 93 &#124; + &#10; 94 &#124; +     beforeEach(() =&gt; {&#10; 95 &#124; +         vi.clearAllMocks();&#10; 96 &#124; +         vi.stubGlobal('APP', { conference&#58; { &#95;localTracksInitialized&#58; false } });&#10; 97 &#124; +     });&#10; 98 &#124; + &#10; 99 &#124; +     it('processes pending requests when UPDATE&#95;DEVICE&#95;LIST first brings labeled devices', () =&gt; {&#10;100 &#124; +         const responseCallback = vi.fn();&#10;101 &#124; +         const pendingRequest = {&#10;102 &#124; +             name&#58; 'getAvailableDevices',&#10;103 &#124; +             responseCallback,&#10;104 &#124; +             type&#58; 'devices'&#10;105 &#124; +         };&#10;106 &#124; +         let state&#58; any = {&#10;107 &#124; +             'features/base/devices'&#58; {&#10;108 &#124; +                 availableDevices&#58; {&#10;109 &#124; +                     audioInput&#58; &#91; unlabeledMic &#93;,&#10;110 &#124; +                     audioOutput&#58; &#91;&#93;,&#10;111 &#124; +                     videoInput&#58; &#91;&#93;&#10;112 &#124; +                 },&#10;113 &#124; +                 pendingRequests&#58; &#91; pendingRequest &#93;&#10;114 &#124; +             }&#10;115 &#124; +         };&#10;116 &#124; +         const dispatch = vi.fn();&#10;117 &#124; +         const getState = vi.fn(() =&gt; state);&#10;118 &#124; +         const next = vi.fn((action&#58; any) =&gt; {&#10;119 &#124; +             if (action.type === UPDATE&#95;DEVICE&#95;LIST) {&#10;120 &#124; +                 state = {&#10;121 &#124; +                     'features/base/devices'&#58; {&#10;122 &#124; +                         ...state&#91;'features/base/devices'&#93;,&#10;123 &#124; +                         availableDevices&#58; action.devices&#10;124 &#124; +                     }&#10;125 &#124; +                 };&#10;126 &#124; +             }&#10;127 &#124; + &#10;128 &#124; +             return action;&#10;129 &#124; +         });&#10;130 &#124; + &#10;131 &#124; +         mocks.registeredMiddleware({ dispatch, getState })(next)({&#10;132 &#124; +             devices&#58; {&#10;133 &#124; +                 audioInput&#58; &#91; labeledMic &#93;,&#10;134 &#124; +                 audioOutput&#58; &#91;&#93;,&#10;135 &#124; +                 videoInput&#58; &#91;&#93;&#10;136 &#124; +             },&#10;137 &#124; +             type&#58; UPDATE&#95;DEVICE&#95;LIST&#10;138 &#124; +         });&#10;139 &#124; + &#10;140 &#124; +         expect(next).toHaveBeenCalledTimes(1);&#10;141 &#124; +         expect(mocks.processExternalDeviceRequest).toHaveBeenCalledTimes(1);&#10;142 &#124; +         expect(mocks.processExternalDeviceRequest).toHaveBeenCalledWith(&#10;143 &#124; +             dispatch,&#10;144 &#124; +             getState,&#10;145 &#124; +             pendingRequest,&#10;146 &#124; +             responseCallback&#10;147 &#124; +         );&#10;148 &#124; +         expect(mocks.removePendingDeviceRequests).toHaveBeenCalledTimes(1);&#10;149 &#124; +         expect(dispatch).toHaveBeenCalledWith({ type&#58; 'REMOVE&#95;PENDING&#95;DEVICE&#95;REQUESTS' });&#10;150 &#124; +     });&#10;151 &#124; + &#10;152 &#124; +     it('keeps pending requests queued when UPDATE&#95;DEVICE&#95;LIST still has no device labels', () =&gt; {&#10;153 &#124; +         const responseCallback = vi.fn();&#10;154 &#124; +         const pendingRequest = {&#10;155 &#124; +             name&#58; 'getAvailableDevices',&#10;156 &#124; +             responseCallback,&#10;157 &#124; +             type&#58; 'devices'&#10;158 &#124; +         };&#10;159 &#124; +         let state&#58; any = {&#10;160 &#124; +             'features/base/devices'&#58; {&#10;161 &#124; +                 availableDevices&#58; {&#10;162 &#124; +                     audioInput&#58; &#91;&#93;,&#10;163 &#124; +                     audioOutput&#58; &#91;&#93;,&#10;164 &#124; +                     videoInput&#58; &#91;&#93;&#10;165 &#124; +                 },&#10;166 &#124; +                 pendingRequests&#58; &#91; pendingRequest &#93;&#10;167 &#124; +             }&#10;168 &#124; +         };&#10;169 &#124; +         const dispatch = vi.fn();&#10;170 &#124; +         const getState = vi.fn(() =&gt; state);&#10;171 &#124; +         const next = vi.fn((action&#58; any) =&gt; {&#10;172 &#124; +             if (action.type === UPDATE&#95;DEVICE&#95;LIST) {&#10;173 &#124; +                 state = {&#10;174 &#124; +                     'features/base/devices'&#58; {&#10;175 &#124; +                         ...state&#91;'features/base/devices'&#93;,&#10;176 &#124; +                         availableDevices&#58; action.devices&#10;177 &#124; +                     }&#10;178 &#124; +                 };&#10;179 &#124; +             }&#10;180 &#124; + &#10;181 &#124; +             return action;&#10;182 &#124; +         });&#10;183 &#124; + &#10;184 &#124; +         mocks.registeredMiddleware({ dispatch, getState })(next)({&#10;185 &#124; +             devices&#58; {&#10;186 &#124; +                 audioInput&#58; &#91; unlabeledMic &#93;,&#10;187 &#124; +                 audioOutput&#58; &#91;&#93;,&#10;188 &#124; +                 videoInput&#58; &#91;&#93;&#10;189 &#124; +             },&#10;190 &#124; +             type&#58; UPDATE&#95;DEVICE&#95;LIST&#10;191 &#124; +         });&#10;192 &#124; + &#10;193 &#124; +         expect(next).toHaveBeenCalledTimes(1);&#10;194 &#124; +         expect(mocks.processExternalDeviceRequest).not.toHaveBeenCalled();&#10;195 &#124; +         expect(mocks.removePendingDeviceRequests).not.toHaveBeenCalled();&#10;196 &#124; +     });&#10;197 &#124; + &#10;198 &#124; +     it('clears pending requests before processing so a re-queued camera request is preserved when mic is allowed first', () =&gt; {&#10;199 &#124; +         const unlabeledCam = {&#10;200 &#124; +             deviceId&#58; '',&#10;201 &#124; +             groupId&#58; '',&#10;202 &#124; +             kind&#58; 'videoinput',&#10;203 &#124; +             label&#58; ''&#10;204 &#124; +         } as MediaDeviceInfo;&#10;205 &#124; +         const labeledCam = {&#10;206 &#124; +             deviceId&#58; 'webcam-1',&#10;207 &#124; +             groupId&#58; 'webcam',&#10;208 &#124; +             kind&#58; 'videoinput',&#10;209 &#124; +             label&#58; 'Webcam'&#10;210 &#124; +         } as MediaDeviceInfo;&#10;211 &#124; +         const responseCallback = vi.fn();&#10;212 &#124; +         const cameraRequest = {&#10;213 &#124; +             device&#58; { kind&#58; 'videoinput', label&#58; 'Webcam' },&#10;214 &#124; +             name&#58; 'setDevice',&#10;215 &#124; +             responseCallback,&#10;216 &#124; +             type&#58; 'devices'&#10;217 &#124; +         };&#10;218 &#124; +         let state&#58; any = {&#10;219 &#124; +             'features/base/devices'&#58; {&#10;220 &#124; +                 availableDevices&#58; {&#10;221 &#124; +                     audioInput&#58; &#91; unlabeledMic &#93;,&#10;222 &#124; +                     audioOutput&#58; &#91;&#93;,&#10;223 &#124; +                     videoInput&#58; &#91; unlabeledCam &#93;&#10;224 &#124; +                 },&#10;225 &#124; +                 pendingRequests&#58; &#91; cameraRequest &#93;&#10;226 &#124; +             }&#10;227 &#124; +         };&#10;228 &#124; +         const getState = vi.fn(() =&gt; state);&#10;229 &#124; +         const dispatch = vi.fn((action&#58; any) =&gt; {&#10;230 &#124; +             if (action.type === 'REMOVE&#95;PENDING&#95;DEVICE&#95;REQUESTS') {&#10;231 &#124; +                 state = {&#10;232 &#124; +                     'features/base/devices'&#58; {&#10;233 &#124; +                         ...state&#91;'features/base/devices'&#93;,&#10;234 &#124; +                         pendingRequests&#58; &#91;&#93;&#10;235 &#124; +                     }&#10;236 &#124; +                 };&#10;237 &#124; +             } else if (action.type === 'ADD&#95;PENDING&#95;DEVICE&#95;REQUEST') {&#10;238 &#124; +                 state = {&#10;239 &#124; +                     'features/base/devices'&#58; {&#10;240 &#124; +                         ...state&#91;'features/base/devices'&#93;,&#10;241 &#124; +                         pendingRequests&#58; &#91; ...state&#91;'features/base/devices'&#93;.pendingRequests, action.request &#93;&#10;242 &#124; +                     }&#10;243 &#124; +                 };&#10;244 &#124; +             }&#10;245 &#124; + &#10;246 &#124; +             return action;&#10;247 &#124; +         });&#10;248 &#124; +         const next = vi.fn((action&#58; any) =&gt; {&#10;249 &#124; +             if (action.type === UPDATE&#95;DEVICE&#95;LIST) {&#10;250 &#124; +                 state = {&#10;251 &#124; +                     'features/base/devices'&#58; {&#10;252 &#124; +                         ...state&#91;'features/base/devices'&#93;,&#10;253 &#124; +                         availableDevices&#58; action.devices&#10;254 &#124; +                     }&#10;255 &#124; +                 };&#10;256 &#124; +             }&#10;257 &#124; + &#10;258 &#124; +             return action;&#10;259 &#124; +         });&#10;260 &#124; + &#10;261 &#124; +         // When only mic has a label, simulate setDevice re-queueing the camera request.&#10;262 &#124; +         mocks.processExternalDeviceRequest.mockImplementation((d&#58; any, gs&#58; any, req&#58; any, cb&#58; any) =&gt; {&#10;263 &#124; +             const cams = gs()&#91;'features/base/devices'&#93;.availableDevices.videoInput;&#10;264 &#124; + &#10;265 &#124; +             if (cams.every((c&#58; MediaDeviceInfo) =&gt; !c.label)) {&#10;266 &#124; +                 d({ request&#58; req, type&#58; 'ADD&#95;PENDING&#95;DEVICE&#95;REQUEST' });&#10;267 &#124; +             } else {&#10;268 &#124; +                 cb(true);&#10;269 &#124; +             }&#10;270 &#124; +         });&#10;271 &#124; + &#10;272 &#124; +         // 1. Microphone allowed first&#58; camera still has no label, so camera request must remain queued.&#10;273 &#124; +         mocks.registeredMiddleware({ dispatch, getState })(next)({&#10;274 &#124; +             devices&#58; {&#10;275 &#124; +                 audioInput&#58; &#91; labeledMic &#93;,&#10;276 &#124; +                 audioOutput&#58; &#91;&#93;,&#10;277 &#124; +                 videoInput&#58; &#91; unlabeledCam &#93;&#10;278 &#124; +             },&#10;279 &#124; +             type&#58; UPDATE&#95;DEVICE&#95;LIST&#10;280 &#124; +         });&#10;281 &#124; + &#10;282 &#124; +         expect(responseCallback).not.toHaveBeenCalled();&#10;283 &#124; +         expect(state&#91;'features/base/devices'&#93;.pendingRequests).toEqual(&#91; cameraRequest &#93;);&#10;284 &#124; + &#10;285 &#124; +         // 2. Camera allowed later&#58; the preserved camera request is now processed and succeeds.&#10;286 &#124; +         mocks.registeredMiddleware({ dispatch, getState })(next)({&#10;287 &#124; +             devices&#58; {&#10;288 &#124; +                 audioInput&#58; &#91; labeledMic &#93;,&#10;289 &#124; +                 audioOutput&#58; &#91;&#93;,&#10;290 &#124; +                 videoInput&#58; &#91; labeledCam &#93;&#10;291 &#124; +             },&#10;292 &#124; +             type&#58; UPDATE&#95;DEVICE&#95;LIST&#10;293 &#124; +         });&#10;294 &#124; + &#10;295 &#124; +         expect(responseCallback).toHaveBeenCalledWith(true);&#10;296 &#124; +         expect(state&#91;'features/base/devices'&#93;.pendingRequests).toEqual(&#91;&#93;);&#10;297 &#124; +     });&#10;298 &#124; + });</pre> |

> **Why this change was made:** This test file adds unit coverage for the base devices Redux middleware, specifically targeting the `UPDATE_DEVICE_LIST` action handler. The tests verify that pending external device requests are appropriately processed when device labels become initialized or remain queued when labels are still missing. Additionally, a test ensures that pending requests are cleared prior to processing so that re-queued requests like `setDevice` are preserved correctly.

<details>
<summary>View Red/Green Color Diff for <code>react/features/base/devices/middleware.web.test.ts</code></summary>

```diff
diff --git a/react/features/base/devices/middleware.web.test.ts b/react/features/base/devices/middleware.web.test.ts
new file mode 100644
index 000000000000..15c3425db66c
--- /dev/null
+++ b/react/features/base/devices/middleware.web.test.ts
@@ -0,0 +1,298 @@
+import { beforeEach, describe, expect, it, vi } from 'vitest';
+
+const mocks = vi.hoisted(() => {
+    return {
+        processExternalDeviceRequest: vi.fn(),
+        registeredMiddleware: undefined as any,
+        removePendingDeviceRequests: vi.fn(() => ({ type: 'REMOVE_PENDING_DEVICE_REQUESTS' }))
+    };
+});
+
+vi.mock('../../analytics/AnalyticsEvents', () => ({ createDevicePermissionDeniedEvent: vi.fn() }));
+vi.mock('../../analytics/functions', () => ({ sendAnalytics: vi.fn() }));
+vi.mock('../../device-permissions/actions.web', () => ({ ignoreTrackEnd: vi.fn() }));
+vi.mock('../../device-permissions/functions', () => ({ shouldShowGuidance: vi.fn() }));
+vi.mock('../../device-selection/functions', () => ({
+    processExternalDeviceRequest: mocks.processExternalDeviceRequest
+}));
+vi.mock('../../notifications/actions', () => ({
+    showNotification: vi.fn(),
+    showWarningNotification: vi.fn()
+}));
+vi.mock('../../notifications/constants', () => ({ NOTIFICATION_TIMEOUT_TYPE: {} }));
+vi.mock('../../prejoin/actions', () => ({
+    replaceAudioTrackById: vi.fn(),
+    replaceVideoTrackById: vi.fn(),
+    setDeviceStatusWarning: vi.fn()
+}));
+vi.mock('../../prejoin/functions', () => ({ isPrejoinPageVisible: vi.fn() }));
+vi.mock('../environment/utils', () => ({ isMobileBrowser: vi.fn() }));
+vi.mock('../lib-jitsi-meet', () => {
+    return {
+        JitsiMediaDevicesEvents: {},
+        JitsiTrackErrors: {
+            CONSTRAINT_FAILED: 'gum.constraint_failed',
+            GENERAL: 'gum.general',
+            NOT_FOUND: 'gum.not_found',
+            PERMISSION_DENIED: 'gum.permission_denied',
+            TIMEOUT: 'gum.timeout',
+            UNSUPPORTED_RESOLUTION: 'gum.unsupported_resolution'
+        },
+        default: {
+            mediaDevices: {
+                addEventListener: vi.fn(),
+                removeEventListener: vi.fn()
+            }
+        }
+    };
+});
+vi.mock('../redux/MiddlewareRegistry', () => {
+    return {
+        default: {
+            register: (middleware: any) => {
+                mocks.registeredMiddleware = middleware;
+            }
+        }
+    };
+});
+vi.mock('../settings/actions', () => ({ updateSettings: vi.fn() }));
+vi.mock('../tracks/functions', () => ({ getLocalTrack: vi.fn() }));
+vi.mock('./actions', () => ({
+    devicePermissionStatusChanged: vi.fn(),
+    devicePermissionsChanged: vi.fn(),
+    removePendingDeviceRequests: mocks.removePendingDeviceRequests,
+    setAudioInputDevice: vi.fn(),
+    setAudioOutputDevice: vi.fn(),
+    setVideoInputDevice: vi.fn()
+}));
+vi.mock('./functions', async importOriginal => {
+    const actual = await importOriginal<typeof import('./functions.web')>();
+
+    return {
+        ...actual,
+        logDevices: vi.fn()
+    };
+});
+
+import { UPDATE_DEVICE_LIST } from './actionTypes';
+import './middleware.web';
+
+describe('base/devices middleware UPDATE_DEVICE_LIST', () => {
+    const unlabeledMic = {
+        deviceId: '',
+        groupId: '',
+        kind: 'audioinput',
+        label: ''
+    } as MediaDeviceInfo;
+    const labeledMic = {
+        deviceId: 'built-in-mic',
+        groupId: 'built-in',
+        kind: 'audioinput',
+        label: 'Built-in Microphone'
+    } as MediaDeviceInfo;
+
+    beforeEach(() => {
+        vi.clearAllMocks();
+        vi.stubGlobal('APP', { conference: { _localTracksInitialized: false } });
+    });
+
+    it('processes pending requests when UPDATE_DEVICE_LIST first brings labeled devices', () => {
+        const responseCallback = vi.fn();
+        const pendingRequest = {
+            name: 'getAvailableDevices',
+            responseCallback,
+            type: 'devices'
+        };
+        let state: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [ unlabeledMic ],
+                    audioOutput: [],
+                    videoInput: []
+                },
+                pendingRequests: [ pendingRequest ]
+            }
+        };
+        const dispatch = vi.fn();
+        const getState = vi.fn(() => state);
+        const next = vi.fn((action: any) => {
+            if (action.type === UPDATE_DEVICE_LIST) {
+                state = {
+                    'features/base/devices': {
+                        ...state['features/base/devices'],
+                        availableDevices: action.devices
+                    }
+                };
+            }
+
+            return action;
+        });
+
+        mocks.registeredMiddleware({ dispatch, getState })(next)({
+            devices: {
+                audioInput: [ labeledMic ],
+                audioOutput: [],
+                videoInput: []
+            },
+            type: UPDATE_DEVICE_LIST
+        });
+
+        expect(next).toHaveBeenCalledTimes(1);
+        expect(mocks.processExternalDeviceRequest).toHaveBeenCalledTimes(1);
+        expect(mocks.processExternalDeviceRequest).toHaveBeenCalledWith(
+            dispatch,
+            getState,
+            pendingRequest,
+            responseCallback
+        );
+        expect(mocks.removePendingDeviceRequests).toHaveBeenCalledTimes(1);
+        expect(dispatch).toHaveBeenCalledWith({ type: 'REMOVE_PENDING_DEVICE_REQUESTS' });
+    });
+
+    it('keeps pending requests queued when UPDATE_DEVICE_LIST still has no device labels', () => {
+        const responseCallback = vi.fn();
+        const pendingRequest = {
+            name: 'getAvailableDevices',
+            responseCallback,
+            type: 'devices'
+        };
+        let state: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [],
+                    audioOutput: [],
+                    videoInput: []
+                },
+                pendingRequests: [ pendingRequest ]
+            }
+        };
+        const dispatch = vi.fn();
+        const getState = vi.fn(() => state);
+        const next = vi.fn((action: any) => {
+            if (action.type === UPDATE_DEVICE_LIST) {
+                state = {
+                    'features/base/devices': {
+                        ...state['features/base/devices'],
+                        availableDevices: action.devices
+                    }
+                };
+            }
+
+            return action;
+        });
+
+        mocks.registeredMiddleware({ dispatch, getState })(next)({
+            devices: {
+                audioInput: [ unlabeledMic ],
+                audioOutput: [],
+                videoInput: []
+            },
+            type: UPDATE_DEVICE_LIST
+        });
+
+        expect(next).toHaveBeenCalledTimes(1);
+        expect(mocks.processExternalDeviceRequest).not.toHaveBeenCalled();
+        expect(mocks.removePendingDeviceRequests).not.toHaveBeenCalled();
+    });
+
+    it('clears pending requests before processing so a re-queued camera request is preserved when mic is allowed first', () => {
+        const unlabeledCam = {
+            deviceId: '',
+            groupId: '',
+            kind: 'videoinput',
+            label: ''
+        } as MediaDeviceInfo;
+        const labeledCam = {
+            deviceId: 'webcam-1',
+            groupId: 'webcam',
+            kind: 'videoinput',
+            label: 'Webcam'
+        } as MediaDeviceInfo;
+        const responseCallback = vi.fn();
+        const cameraRequest = {
+            device: { kind: 'videoinput', label: 'Webcam' },
+            name: 'setDevice',
+            responseCallback,
+            type: 'devices'
+        };
+        let state: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [ unlabeledMic ],
+                    audioOutput: [],
+                    videoInput: [ unlabeledCam ]
+                },
+                pendingRequests: [ cameraRequest ]
+            }
+        };
+        const getState = vi.fn(() => state);
+        const dispatch = vi.fn((action: any) => {
+            if (action.type === 'REMOVE_PENDING_DEVICE_REQUESTS') {
+                state = {
+                    'features/base/devices': {
+                        ...state['features/base/devices'],
+                        pendingRequests: []
+                    }
+                };
+            } else if (action.type === 'ADD_PENDING_DEVICE_REQUEST') {
+                state = {
+                    'features/base/devices': {
+                        ...state['features/base/devices'],
+                        pendingRequests: [ ...state['features/base/devices'].pendingRequests, action.request ]
+                    }
+                };
+            }
+
+            return action;
+        });
+        const next = vi.fn((action: any) => {
+            if (action.type === UPDATE_DEVICE_LIST) {
+                state = {
+                    'features/base/devices': {
+                        ...state['features/base/devices'],
+                        availableDevices: action.devices
+                    }
+                };
+            }
+
+            return action;
+        });
+
+        // When only mic has a label, simulate setDevice re-queueing the camera request.
+        mocks.processExternalDeviceRequest.mockImplementation((d: any, gs: any, req: any, cb: any) => {
+            const cams = gs()['features/base/devices'].availableDevices.videoInput;
+
+            if (cams.every((c: MediaDeviceInfo) => !c.label)) {
+                d({ request: req, type: 'ADD_PENDING_DEVICE_REQUEST' });
+            } else {
+                cb(true);
+            }
+        });
+
+        // 1. Microphone allowed first: camera still has no label, so camera request must remain queued.
+        mocks.registeredMiddleware({ dispatch, getState })(next)({
+            devices: {
+                audioInput: [ labeledMic ],
+                audioOutput: [],
+                videoInput: [ unlabeledCam ]
+            },
+            type: UPDATE_DEVICE_LIST
+        });
+
+        expect(responseCallback).not.toHaveBeenCalled();
+        expect(state['features/base/devices'].pendingRequests).toEqual([ cameraRequest ]);
+
+        // 2. Camera allowed later: the preserved camera request is now processed and succeeds.
+        mocks.registeredMiddleware({ dispatch, getState })(next)({
+            devices: {
+                audioInput: [ labeledMic ],
+                audioOutput: [],
+                videoInput: [ labeledCam ]
+            },
+            type: UPDATE_DEVICE_LIST
+        });
+
+        expect(responseCallback).toHaveBeenCalledWith(true);
+        expect(state['features/base/devices'].pendingRequests).toEqual([]);
+    });
+});
```

</details>

### `react/features/base/devices/middleware.web.ts`

#### Hunk 1 of 3 (`@@ -238,10 +238,8 @@`) — `MiddlewareRegistry.register(store => next => action => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">238 &#124;       }&#10;239 &#124;       case UPDATE&#95;DEVICE&#95;LIST&#58;&#10;240 &#124;           logDevices(action.devices, 'Device list updated');&#10;241 &#124; -         if (areDeviceLabelsInitialized(store.getState())) {&#10;242 &#124; -             return &#95;processPendingRequests(store, next, action);&#10;243 &#124; -         }&#10;244 &#124; -         break;&#10;245 &#124;       case CHECK&#95;AND&#95;NOTIFY&#95;FOR&#95;NEW&#95;DEVICE&#58;&#10;246 &#124;           &#95;checkAndNotifyForNewDevice(store, action.newDevices, action.oldDevices);&#10;247 &#124;           break;</pre> | <pre lang="typescript">238 &#124;       }&#10;239 &#124;       case UPDATE&#95;DEVICE&#95;LIST&#58;&#10;240 &#124;           logDevices(action.devices, 'Device list updated');&#10;241 &#124; + &#10;242 &#124; +         return &#95;processPendingRequests(store, next, action);&#10;&#32;&#10;&#32;&#10;243 &#124;       case CHECK&#95;AND&#95;NOTIFY&#95;FOR&#95;NEW&#95;DEVICE&#58;&#10;244 &#124;           &#95;checkAndNotifyForNewDevice(store, action.newDevices, action.oldDevices);&#10;245 &#124;           break;</pre> |

> **Why this change was made:** The `UPDATE_DEVICE_LIST` action handler in `react/features/base/devices/middleware.web.ts` was refactored to unconditionally invoke `_processPendingRequests` rather than gating the call behind a pre-existing `areDeviceLabelsInitialized(store.getState())` check. This change ensures that pending device requests are evaluated immediately upon updating the device list, allowing newly populated labels to satisfy initialization checks. Removing the redundant guard prevents requests from stalling when labels transition from uninitialized to initialized during the action lifecycle.

#### Hunk 2 of 3 (`@@ -268,10 +266,11 @@`) — `function _processPendingRequests({ dispatch, getState }: IStore, next: Function,`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">268 &#124;       const state = getState();&#10;269 &#124;       const { pendingRequests } = state&#91;'features/base/devices'&#93;;&#10;270 &#124;   &#10;271 &#124; -     if (!pendingRequests &#124;&#124; pendingRequests.length === 0) {&#10;272 &#124;           return result;&#10;273 &#124;       }&#10;274 &#124;   &#10;&#32;&#10;275 &#124;       pendingRequests.forEach((request&#58; any) =&gt; {&#10;276 &#124;           processExternalDeviceRequest(&#10;277 &#124;               dispatch,</pre> | <pre lang="typescript">266 &#124;       const state = getState();&#10;267 &#124;       const { pendingRequests } = state&#91;'features/base/devices'&#93;;&#10;268 &#124;   &#10;269 &#124; +     if (!pendingRequests &#124;&#124; pendingRequests.length === 0 &#124;&#124; !areDeviceLabelsInitialized(state)) {&#10;270 &#124;           return result;&#10;271 &#124;       }&#10;272 &#124;   &#10;273 &#124; +     dispatch(removePendingDeviceRequests());&#10;274 &#124;       pendingRequests.forEach((request&#58; any) =&gt; {&#10;275 &#124;           processExternalDeviceRequest(&#10;276 &#124;               dispatch,</pre> |

> **Why this change was made:** In `react/features/base/devices/middleware.web.ts`, the pending request processing logic was updated to add a guard clause checking `!areDeviceLabelsInitialized(state)` alongside the existing checks for empty or missing `pendingRequests`. This approach ensures that `_processPendingRequests` will not attempt to process queued external device requests until device labels are fully initialized in the Redux store. Additionally, `dispatch(removePendingDeviceRequests())` is now invoked immediately before iterating over `pendingRequests` to clear the queue and prevent race conditions or duplicate processing.

#### Hunk 3 of 3 (`@@ -279,7 +278,6 @@`) — `function _processPendingRequests({ dispatch, getState }: IStore, next: Function,`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">279 &#124;               request,&#10;280 &#124;               request.responseCallback);&#10;281 &#124;       });&#10;282 &#124; -     dispatch(removePendingDeviceRequests());&#10;283 &#124;   &#10;284 &#124;       return result;&#10;285 &#124;   }</pre> | <pre lang="typescript">278 &#124;               request,&#10;279 &#124;               request.responseCallback);&#10;280 &#124;       });&#10;&#32;&#10;281 &#124;   &#10;282 &#124;       return result;&#10;283 &#124;   }</pre> |

> **Why this change was made:** In `react/features/base/devices/middleware.web.ts`, the explicit call to `dispatch(removePendingDeviceRequests())` was removed from `_processPendingRequests`. This removal prevents premature clearing of pending device requests before they are fully processed, aligning the middleware with the updated asynchronous state handling in `processExternalDeviceRequest`.

<details>
<summary>View Red/Green Color Diff for <code>react/features/base/devices/middleware.web.ts</code></summary>

```diff
diff --git a/react/features/base/devices/middleware.web.ts b/react/features/base/devices/middleware.web.ts
index e6a6fa398342..136b77abf76a 100644
--- a/react/features/base/devices/middleware.web.ts
+++ b/react/features/base/devices/middleware.web.ts
@@ -238,10 +238,8 @@ MiddlewareRegistry.register(store => next => action => {
     }
     case UPDATE_DEVICE_LIST:
         logDevices(action.devices, 'Device list updated');
-        if (areDeviceLabelsInitialized(store.getState())) {
-            return _processPendingRequests(store, next, action);
-        }
-        break;
+
+        return _processPendingRequests(store, next, action);
     case CHECK_AND_NOTIFY_FOR_NEW_DEVICE:
         _checkAndNotifyForNewDevice(store, action.newDevices, action.oldDevices);
         break;
@@ -268,10 +266,11 @@ function _processPendingRequests({ dispatch, getState }: IStore, next: Function,
     const state = getState();
     const { pendingRequests } = state['features/base/devices'];
 
-    if (!pendingRequests || pendingRequests.length === 0) {
+    if (!pendingRequests || pendingRequests.length === 0 || !areDeviceLabelsInitialized(state)) {
         return result;
     }
 
+    dispatch(removePendingDeviceRequests());
     pendingRequests.forEach((request: any) => {
         processExternalDeviceRequest(
             dispatch,
@@ -279,7 +278,6 @@ function _processPendingRequests({ dispatch, getState }: IStore, next: Function,
             request,
             request.responseCallback);
     });
-    dispatch(removePendingDeviceRequests());
 
     return result;
 }
```

</details>

### `react/features/device-selection/functions.web.test.ts`

#### Hunk 1 of 3 (`@@ -2,18 +2,39 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript"> 2 &#124;   &#10; 3 &#124;   import { beforeEach, describe, expect, it, vi } from 'vitest';&#10; 4 &#124;   &#10; 5 &#124; - import { getAudioTestDevices, shouldShowAudioTestOnPrejoin } from './functions.web';&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10; 6 &#124;   &#10; 7 &#124;   const mocks = vi.hoisted(() =&gt; {&#10; 8 &#124;       return {&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10; 9 &#124;           iAmVisitor&#58; vi.fn(),&#10;10 &#124;           isMobileBrowser&#58; vi.fn()&#10;11 &#124;       };&#10;12 &#124;   });&#10;13 &#124;   &#10;14 &#124;   // Keep the import graph away from i18n, which needs a browser.&#10;15 &#124; - vi.mock('../base/devices/actions.web', () =&gt; ({}));&#10;16 &#124; - vi.mock('../base/devices/functions.web', () =&gt; ({ getAudioOutputDeviceId&#58; () =&gt; 'default' }));&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;17 &#124;   vi.mock('../base/environment/utils', () =&gt; {&#10;18 &#124;       return {&#10;19 &#124;           isIosMobileBrowser&#58; () =&gt; false,</pre> | <pre lang="typescript"> 2 &#124;   &#10; 3 &#124;   import { beforeEach, describe, expect, it, vi } from 'vitest';&#10; 4 &#124;   &#10; 5 &#124; + import {&#10; 6 &#124; +     getAudioTestDevices,&#10; 7 &#124; +     processExternalDeviceRequest,&#10; 8 &#124; +     shouldShowAudioTestOnPrejoin&#10; 9 &#124; + } from './functions.web';&#10;10 &#124;   &#10;11 &#124;   const mocks = vi.hoisted(() =&gt; {&#10;12 &#124;       return {&#10;13 &#124; +         addPendingDeviceRequest&#58; vi.fn((request&#58; any) =&gt; ({ request, type&#58; 'ADD&#95;PENDING&#95;DEVICE&#95;REQUEST' })),&#10;14 &#124; +         getAudioOutputDeviceId&#58; vi.fn(() =&gt; 'default'),&#10;15 &#124; +         getAvailableDevices&#58; vi.fn(() =&gt; ({ type&#58; 'GET&#95;AVAILABLE&#95;DEVICES' })),&#10;16 &#124; +         getUserSelectedCameraDeviceId&#58; vi.fn((&#95;state?&#58; any) =&gt; undefined),&#10;17 &#124; +         getUserSelectedMicDeviceId&#58; vi.fn((&#95;state?&#58; any) =&gt; undefined),&#10;18 &#124;           iAmVisitor&#58; vi.fn(),&#10;19 &#124;           isMobileBrowser&#58; vi.fn()&#10;20 &#124;       };&#10;21 &#124;   });&#10;22 &#124;   &#10;23 &#124;   // Keep the import graph away from i18n, which needs a browser.&#10;24 &#124; + vi.mock('../base/devices/actions.web', () =&gt; {&#10;25 &#124; +     return {&#10;26 &#124; +         addPendingDeviceRequest&#58; mocks.addPendingDeviceRequest,&#10;27 &#124; +         getAvailableDevices&#58; mocks.getAvailableDevices&#10;28 &#124; +     };&#10;29 &#124; + });&#10;30 &#124; + vi.mock('../base/devices/functions.web', async importOriginal =&gt; {&#10;31 &#124; +     const actual = await importOriginal&lt;typeof import('../base/devices/functions.web')&gt;();&#10;32 &#124; + &#10;33 &#124; +     return {&#10;34 &#124; +         ...actual,&#10;35 &#124; +         getAudioOutputDeviceId&#58; mocks.getAudioOutputDeviceId&#10;36 &#124; +     };&#10;37 &#124; + });&#10;38 &#124;   vi.mock('../base/environment/utils', () =&gt; {&#10;39 &#124;       return {&#10;40 &#124;           isIosMobileBrowser&#58; () =&gt; false,</pre> |

> **Why this change was made:** The unit test file was updated to mock essential action creators and selector functions like `addPendingDeviceRequest`, `getAvailableDevices`, and device ID getters using `vi.hoisted`. These mocks enable the test suite to intercept device selection workflows and verify how `processExternalDeviceRequest` interacts with the Redux store. Additionally, `processExternalDeviceRequest` was imported alongside existing functions to support the newly added unit test coverage.

#### Hunk 2 of 3 (`@@ -31,7 +52,12 @@`) — `vi.mock('../base/lib-jitsi-meet', () => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">31 &#124;           }&#10;32 &#124;       };&#10;33 &#124;   });&#10;34 &#124; - vi.mock('../base/settings/functions.web', () =&gt; ({ getUserSelectedMicDeviceId&#58; () =&gt; undefined }));&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;35 &#124;   vi.mock('../base/tracks/functions.any', () =&gt; ({}));&#10;36 &#124;   vi.mock('../noise-suppression/functions', () =&gt; ({ isNoiseSuppressionEnabled&#58; () =&gt; false }));&#10;37 &#124;   vi.mock('../prejoin/functions', () =&gt; ({ isPrejoinPageVisible&#58; () =&gt; true }));</pre> | <pre lang="typescript">52 &#124;           }&#10;53 &#124;       };&#10;54 &#124;   });&#10;55 &#124; + vi.mock('../base/settings/functions.web', () =&gt; {&#10;56 &#124; +     return {&#10;57 &#124; +         getUserSelectedCameraDeviceId&#58; mocks.getUserSelectedCameraDeviceId,&#10;58 &#124; +         getUserSelectedMicDeviceId&#58; mocks.getUserSelectedMicDeviceId&#10;59 &#124; +     };&#10;60 &#124; + });&#10;61 &#124;   vi.mock('../base/tracks/functions.any', () =&gt; ({}));&#10;62 &#124;   vi.mock('../noise-suppression/functions', () =&gt; ({ isNoiseSuppressionEnabled&#58; () =&gt; false }));&#10;63 &#124;   vi.mock('../prejoin/functions', () =&gt; ({ isPrejoinPageVisible&#58; () =&gt; true }));</pre> |

> **Why this change was made:** The test file was updated to mock `getUserSelectedCameraDeviceId` alongside `getUserSelectedMicDeviceId` by routing them through a centralized `mocks` object. This addition enables unit tests to track and assert device selection behavior accurately when processing external device requests. These mock configurations support the newly added test cases verifying that fresh Redux state is correctly evaluated after asynchronous device initialization.

#### Hunk 3 of 3 (`@@ -206,3 +232,301 @@`) — `describe('shouldShowAudioTestOnPrejoin', () => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">206 &#124;           expect(shouldShowAudioTestOnPrejoin(state)).toBe(false);&#10;207 &#124;       });&#10;208 &#124;   });&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="typescript">232 &#124;           expect(shouldShowAudioTestOnPrejoin(state)).toBe(false);&#10;233 &#124;       });&#10;234 &#124;   });&#10;235 &#124; + &#10;236 &#124; + describe('processExternalDeviceRequest', () =&gt; {&#10;237 &#124; +     const unlabeledMic = {&#10;238 &#124; +         deviceId&#58; '',&#10;239 &#124; +         groupId&#58; '',&#10;240 &#124; +         kind&#58; 'audioinput',&#10;241 &#124; +         label&#58; ''&#10;242 &#124; +     } as MediaDeviceInfo;&#10;243 &#124; +     const devices&#58; MediaDeviceInfo&#91;&#93; = &#91; builtInMic, builtInSpeakers, webcamMic &#93;;&#10;244 &#124; + &#10;245 &#124; +     beforeEach(() =&gt; {&#10;246 &#124; +         vi.clearAllMocks();&#10;247 &#124; +         vi.stubGlobal('APP', { conference&#58; { &#95;localTracksInitialized&#58; false } });&#10;248 &#124; +         mocks.getAudioOutputDeviceId.mockReturnValue('built-in-speakers');&#10;249 &#124; +         mocks.getUserSelectedCameraDeviceId.mockReturnValue(undefined);&#10;250 &#124; +         mocks.getUserSelectedMicDeviceId.mockReturnValue(undefined);&#10;251 &#124; +     });&#10;252 &#124; + &#10;253 &#124; +     it('uses fresh state for getAvailableDevices after getAvailableDevices resolves', async () =&gt; {&#10;254 &#124; +         let currentState&#58; any = {&#10;255 &#124; +             'features/base/devices'&#58; {&#10;256 &#124; +                 availableDevices&#58; {&#10;257 &#124; +                     audioInput&#58; &#91; unlabeledMic &#93;,&#10;258 &#124; +                     audioOutput&#58; &#91;&#93;,&#10;259 &#124; +                     videoInput&#58; &#91;&#93;&#10;260 &#124; +                 }&#10;261 &#124; +             },&#10;262 &#124; +             'features/base/settings'&#58; {}&#10;263 &#124; +         };&#10;264 &#124; +         const getState = vi.fn(() =&gt; currentState);&#10;265 &#124; +         const dispatch = vi.fn((action&#58; any) =&gt; {&#10;266 &#124; +             if (action.type === 'GET&#95;AVAILABLE&#95;DEVICES') {&#10;267 &#124; +                 currentState = {&#10;268 &#124; +                     ...currentState,&#10;269 &#124; +                     'features/base/devices'&#58; {&#10;270 &#124; +                         availableDevices&#58; {&#10;271 &#124; +                             audioInput&#58; &#91; builtInMic, webcamMic &#93;,&#10;272 &#124; +                             audioOutput&#58; &#91; builtInSpeakers &#93;,&#10;273 &#124; +                             videoInput&#58; &#91;&#93;&#10;274 &#124; +                         }&#10;275 &#124; +                     }&#10;276 &#124; +                 };&#10;277 &#124; + &#10;278 &#124; +                 return Promise.resolve(devices);&#10;279 &#124; +             }&#10;280 &#124; + &#10;281 &#124; +             return action;&#10;282 &#124; +         });&#10;283 &#124; +         const responseCallback = vi.fn();&#10;284 &#124; + &#10;285 &#124; +         processExternalDeviceRequest(&#10;286 &#124; +             dispatch as any,&#10;287 &#124; +             getState as any,&#10;288 &#124; +             { type&#58; 'devices', name&#58; 'getAvailableDevices' },&#10;289 &#124; +             responseCallback&#10;290 &#124; +         );&#10;291 &#124; +         await Promise.resolve();&#10;292 &#124; + &#10;293 &#124; +         expect(responseCallback).toHaveBeenCalledWith({&#10;294 &#124; +             audioInput&#58; &#91; builtInMic, webcamMic &#93;,&#10;295 &#124; +             audioOutput&#58; &#91; builtInSpeakers &#93;,&#10;296 &#124; +             videoInput&#58; &#91;&#93;&#10;297 &#124; +         });&#10;298 &#124; +         expect(mocks.addPendingDeviceRequest).not.toHaveBeenCalled();&#10;299 &#124; +     });&#10;300 &#124; + &#10;301 &#124; +     it('queues getAvailableDevices when device labels remain uninitialized', async () =&gt; {&#10;302 &#124; +         const currentState&#58; any = {&#10;303 &#124; +             'features/base/devices'&#58; {&#10;304 &#124; +                 availableDevices&#58; {&#10;305 &#124; +                     audioInput&#58; &#91; unlabeledMic &#93;,&#10;306 &#124; +                     audioOutput&#58; &#91;&#93;,&#10;307 &#124; +                     videoInput&#58; &#91;&#93;&#10;308 &#124; +                 }&#10;309 &#124; +             },&#10;310 &#124; +             'features/base/settings'&#58; {}&#10;311 &#124; +         };&#10;312 &#124; +         const getState = vi.fn(() =&gt; currentState);&#10;313 &#124; +         const dispatch = vi.fn((action&#58; any) =&gt; {&#10;314 &#124; +             if (action.type === 'GET&#95;AVAILABLE&#95;DEVICES') {&#10;315 &#124; +                 return Promise.resolve(&#91; unlabeledMic &#93;);&#10;316 &#124; +             }&#10;317 &#124; + &#10;318 &#124; +             return action;&#10;319 &#124; +         });&#10;320 &#124; +         const responseCallback = vi.fn();&#10;321 &#124; + &#10;322 &#124; +         processExternalDeviceRequest(&#10;323 &#124; +             dispatch as any,&#10;324 &#124; +             getState as any,&#10;325 &#124; +             { type&#58; 'devices', name&#58; 'getAvailableDevices' },&#10;326 &#124; +             responseCallback&#10;327 &#124; +         );&#10;328 &#124; +         await Promise.resolve();&#10;329 &#124; + &#10;330 &#124; +         expect(responseCallback).not.toHaveBeenCalled();&#10;331 &#124; +         expect(mocks.addPendingDeviceRequest).toHaveBeenCalledWith({&#10;332 &#124; +             name&#58; 'getAvailableDevices',&#10;333 &#124; +             responseCallback,&#10;334 &#124; +             type&#58; 'devices'&#10;335 &#124; +         });&#10;336 &#124; +     });&#10;337 &#124; + &#10;338 &#124; +     it('uses fresh state and settings for getCurrentDevices after getAvailableDevices resolves', async () =&gt; {&#10;339 &#124; +         const webcam = device('videoinput', 'webcam-cam', 'webcam');&#10;340 &#124; +         const allDevices&#58; MediaDeviceInfo&#91;&#93; = &#91; builtInMic, builtInSpeakers, webcam &#93;;&#10;341 &#124; +         let currentState&#58; any = {&#10;342 &#124; +             'features/base/devices'&#58; {&#10;343 &#124; +                 availableDevices&#58; {&#10;344 &#124; +                     audioInput&#58; &#91; unlabeledMic &#93;,&#10;345 &#124; +                     audioOutput&#58; &#91;&#93;,&#10;346 &#124; +                     videoInput&#58; &#91;&#93;&#10;347 &#124; +                 }&#10;348 &#124; +             },&#10;349 &#124; +             'features/base/settings'&#58; {}&#10;350 &#124; +         };&#10;351 &#124; +         const getState = vi.fn(() =&gt; currentState);&#10;352 &#124; +         const dispatch = vi.fn((action&#58; any) =&gt; {&#10;353 &#124; +             if (action.type === 'GET&#95;AVAILABLE&#95;DEVICES') {&#10;354 &#124; +                 currentState = {&#10;355 &#124; +                     'features/base/devices'&#58; {&#10;356 &#124; +                         availableDevices&#58; {&#10;357 &#124; +                             audioInput&#58; &#91; builtInMic &#93;,&#10;358 &#124; +                             audioOutput&#58; &#91; builtInSpeakers &#93;,&#10;359 &#124; +                             videoInput&#58; &#91; webcam &#93;&#10;360 &#124; +                         }&#10;361 &#124; +                     },&#10;362 &#124; +                     'features/base/settings'&#58; {&#10;363 &#124; +                         cameraDeviceId&#58; 'webcam-cam',&#10;364 &#124; +                         micDeviceId&#58; 'built-in-mic'&#10;365 &#124; +                     }&#10;366 &#124; +                 };&#10;367 &#124; + &#10;368 &#124; +                 return Promise.resolve(allDevices);&#10;369 &#124; +             }&#10;370 &#124; + &#10;371 &#124; +             return action;&#10;372 &#124; +         });&#10;373 &#124; +         const responseCallback = vi.fn();&#10;374 &#124; + &#10;375 &#124; +         processExternalDeviceRequest(&#10;376 &#124; +             dispatch as any,&#10;377 &#124; +             getState as any,&#10;378 &#124; +             { type&#58; 'devices', name&#58; 'getCurrentDevices' },&#10;379 &#124; +             responseCallback&#10;380 &#124; +         );&#10;381 &#124; +         await Promise.resolve();&#10;382 &#124; + &#10;383 &#124; +         expect(responseCallback).toHaveBeenCalledWith({&#10;384 &#124; +             audioInput&#58; builtInMic,&#10;385 &#124; +             audioOutput&#58; builtInSpeakers,&#10;386 &#124; +             videoInput&#58; webcam&#10;387 &#124; +         });&#10;388 &#124; +         expect(mocks.addPendingDeviceRequest).not.toHaveBeenCalled();&#10;389 &#124; +     });&#10;390 &#124; + &#10;391 &#124; +     it('passes fresh state to user-selected device selectors in getCurrentDevices', async () =&gt; {&#10;392 &#124; +         const webcam = device('videoinput', 'webcam-cam', 'webcam');&#10;393 &#124; +         const allDevices&#58; MediaDeviceInfo&#91;&#93; = &#91; builtInMic, builtInSpeakers, webcam &#93;;&#10;394 &#124; +         let currentState&#58; any = {&#10;395 &#124; +             'features/base/devices'&#58; {&#10;396 &#124; +                 availableDevices&#58; {&#10;397 &#124; +                     audioInput&#58; &#91; unlabeledMic &#93;,&#10;398 &#124; +                     audioOutput&#58; &#91;&#93;,&#10;399 &#124; +                     videoInput&#58; &#91;&#93;&#10;400 &#124; +                 }&#10;401 &#124; +             },&#10;402 &#124; +             'features/base/settings'&#58; {}&#10;403 &#124; +         };&#10;404 &#124; +         const updatedState&#58; any = {&#10;405 &#124; +             'features/base/devices'&#58; {&#10;406 &#124; +                 availableDevices&#58; {&#10;407 &#124; +                     audioInput&#58; &#91; builtInMic &#93;,&#10;408 &#124; +                     audioOutput&#58; &#91; builtInSpeakers &#93;,&#10;409 &#124; +                     videoInput&#58; &#91; webcam &#93;&#10;410 &#124; +                 }&#10;411 &#124; +             },&#10;412 &#124; +             'features/base/settings'&#58; {&#10;413 &#124; +                 userSelectedCameraDeviceId&#58; 'webcam-cam',&#10;414 &#124; +                 userSelectedMicDeviceId&#58; 'built-in-mic'&#10;415 &#124; +             }&#10;416 &#124; +         };&#10;417 &#124; + &#10;418 &#124; +         mocks.getUserSelectedMicDeviceId.mockImplementation(&#10;419 &#124; +             (s&#58; any) =&gt; s&#91;'features/base/settings'&#93;.userSelectedMicDeviceId&#10;420 &#124; +         );&#10;421 &#124; +         mocks.getUserSelectedCameraDeviceId.mockImplementation(&#10;422 &#124; +             (s&#58; any) =&gt; s&#91;'features/base/settings'&#93;.userSelectedCameraDeviceId&#10;423 &#124; +         );&#10;424 &#124; + &#10;425 &#124; +         const getState = vi.fn(() =&gt; currentState);&#10;426 &#124; +         const dispatch = vi.fn((action&#58; any) =&gt; {&#10;427 &#124; +             if (action.type === 'GET&#95;AVAILABLE&#95;DEVICES') {&#10;428 &#124; +                 currentState = updatedState;&#10;429 &#124; + &#10;430 &#124; +                 return Promise.resolve(allDevices);&#10;431 &#124; +             }&#10;432 &#124; + &#10;433 &#124; +             return action;&#10;434 &#124; +         });&#10;435 &#124; +         const responseCallback = vi.fn();&#10;436 &#124; + &#10;437 &#124; +         processExternalDeviceRequest(&#10;438 &#124; +             dispatch as any,&#10;439 &#124; +             getState as any,&#10;440 &#124; +             { type&#58; 'devices', name&#58; 'getCurrentDevices' },&#10;441 &#124; +             responseCallback&#10;442 &#124; +         );&#10;443 &#124; +         await Promise.resolve();&#10;444 &#124; + &#10;445 &#124; +         expect(mocks.getUserSelectedMicDeviceId).toHaveBeenCalledWith(updatedState);&#10;446 &#124; +         expect(mocks.getUserSelectedCameraDeviceId).toHaveBeenCalledWith(updatedState);&#10;447 &#124; +         expect(responseCallback).toHaveBeenCalledWith({&#10;448 &#124; +             audioInput&#58; builtInMic,&#10;449 &#124; +             audioOutput&#58; builtInSpeakers,&#10;450 &#124; +             videoInput&#58; webcam&#10;451 &#124; +         });&#10;452 &#124; +         expect(mocks.addPendingDeviceRequest).not.toHaveBeenCalled();&#10;453 &#124; +     });&#10;454 &#124; + &#10;455 &#124; +     it('queues getCurrentDevices when device labels remain uninitialized', async () =&gt; {&#10;456 &#124; +         const currentState&#58; any = {&#10;457 &#124; +             'features/base/devices'&#58; {&#10;458 &#124; +                 availableDevices&#58; {&#10;459 &#124; +                     audioInput&#58; &#91; unlabeledMic &#93;,&#10;460 &#124; +                     audioOutput&#58; &#91;&#93;,&#10;461 &#124; +                     videoInput&#58; &#91;&#93;&#10;462 &#124; +                 }&#10;463 &#124; +             },&#10;464 &#124; +             'features/base/settings'&#58; {}&#10;465 &#124; +         };&#10;466 &#124; +         const getState = vi.fn(() =&gt; currentState);&#10;467 &#124; +         const dispatch = vi.fn((action&#58; any) =&gt; {&#10;468 &#124; +             if (action.type === 'GET&#95;AVAILABLE&#95;DEVICES') {&#10;469 &#124; +                 return Promise.resolve(&#91; unlabeledMic &#93;);&#10;470 &#124; +             }&#10;471 &#124; + &#10;472 &#124; +             return action;&#10;473 &#124; +         });&#10;474 &#124; +         const responseCallback = vi.fn();&#10;475 &#124; + &#10;476 &#124; +         processExternalDeviceRequest(&#10;477 &#124; +             dispatch as any,&#10;478 &#124; +             getState as any,&#10;479 &#124; +             { type&#58; 'devices', name&#58; 'getCurrentDevices' },&#10;480 &#124; +             responseCallback&#10;481 &#124; +         );&#10;482 &#124; +         await Promise.resolve();&#10;483 &#124; + &#10;484 &#124; +         expect(responseCallback).not.toHaveBeenCalled();&#10;485 &#124; +         expect(mocks.addPendingDeviceRequest).toHaveBeenCalledWith({&#10;486 &#124; +             name&#58; 'getCurrentDevices',&#10;487 &#124; +             responseCallback,&#10;488 &#124; +             type&#58; 'devices'&#10;489 &#124; +         });&#10;490 &#124; +     });&#10;491 &#124; + &#10;492 &#124; +     it('queues setDevice for a camera when only microphones have labels so far', () =&gt; {&#10;493 &#124; +         const unlabeledCamera = {&#10;494 &#124; +             deviceId&#58; '',&#10;495 &#124; +             groupId&#58; '',&#10;496 &#124; +             kind&#58; 'videoinput',&#10;497 &#124; +             label&#58; ''&#10;498 &#124; +         } as MediaDeviceInfo;&#10;499 &#124; +         const currentState&#58; any = {&#10;500 &#124; +             'features/base/devices'&#58; {&#10;501 &#124; +                 availableDevices&#58; {&#10;502 &#124; +                     audioInput&#58; &#91; builtInMic &#93;,&#10;503 &#124; +                     audioOutput&#58; &#91;&#93;,&#10;504 &#124; +                     videoInput&#58; &#91; unlabeledCamera &#93;&#10;505 &#124; +                 }&#10;506 &#124; +             },&#10;507 &#124; +             'features/base/settings'&#58; {}&#10;508 &#124; +         };&#10;509 &#124; +         const getState = vi.fn(() =&gt; currentState);&#10;510 &#124; +         const dispatch = vi.fn(action =&gt; action);&#10;511 &#124; +         const responseCallback = vi.fn();&#10;512 &#124; +         const cameraDevice = {&#10;513 &#124; +             kind&#58; 'videoinput',&#10;514 &#124; +             label&#58; 'Webcam'&#10;515 &#124; +         };&#10;516 &#124; + &#10;517 &#124; +         processExternalDeviceRequest(&#10;518 &#124; +             dispatch as any,&#10;519 &#124; +             getState as any,&#10;520 &#124; +             { device&#58; cameraDevice, name&#58; 'setDevice', type&#58; 'devices' },&#10;521 &#124; +             responseCallback&#10;522 &#124; +         );&#10;523 &#124; + &#10;524 &#124; +         expect(responseCallback).not.toHaveBeenCalled();&#10;525 &#124; +         expect(mocks.addPendingDeviceRequest).toHaveBeenCalledWith({&#10;526 &#124; +             device&#58; cameraDevice,&#10;527 &#124; +             name&#58; 'setDevice',&#10;528 &#124; +             responseCallback,&#10;529 &#124; +             type&#58; 'devices'&#10;530 &#124; +         });&#10;531 &#124; +     });&#10;532 &#124; + });</pre> |

> **Why this change was made:** This hunk introduces a comprehensive test suite for `processExternalDeviceRequest` covering both <code>getAvailableDevices</code> and <code>getCurrentDevices</code> requests. The tests validate that asynchronous device retrieval correctly reads fresh Redux state and settings after the `getAvailableDevices()` action resolves, rather than relying on stale pre-dispatch values. Additionally, they ensure requests are properly queued via `addPendingDeviceRequest` when device labels remain uninitialized.

<details>
<summary>View Red/Green Color Diff for <code>react/features/device-selection/functions.web.test.ts</code></summary>

```diff
diff --git a/react/features/device-selection/functions.web.test.ts b/react/features/device-selection/functions.web.test.ts
index 1df034103d4f..c60fd65f5cd6 100644
--- a/react/features/device-selection/functions.web.test.ts
+++ b/react/features/device-selection/functions.web.test.ts
@@ -2,18 +2,39 @@
 
 import { beforeEach, describe, expect, it, vi } from 'vitest';
 
-import { getAudioTestDevices, shouldShowAudioTestOnPrejoin } from './functions.web';
+import {
+    getAudioTestDevices,
+    processExternalDeviceRequest,
+    shouldShowAudioTestOnPrejoin
+} from './functions.web';
 
 const mocks = vi.hoisted(() => {
     return {
+        addPendingDeviceRequest: vi.fn((request: any) => ({ request, type: 'ADD_PENDING_DEVICE_REQUEST' })),
+        getAudioOutputDeviceId: vi.fn(() => 'default'),
+        getAvailableDevices: vi.fn(() => ({ type: 'GET_AVAILABLE_DEVICES' })),
+        getUserSelectedCameraDeviceId: vi.fn((_state?: any) => undefined),
+        getUserSelectedMicDeviceId: vi.fn((_state?: any) => undefined),
         iAmVisitor: vi.fn(),
         isMobileBrowser: vi.fn()
     };
 });
 
 // Keep the import graph away from i18n, which needs a browser.
-vi.mock('../base/devices/actions.web', () => ({}));
-vi.mock('../base/devices/functions.web', () => ({ getAudioOutputDeviceId: () => 'default' }));
+vi.mock('../base/devices/actions.web', () => {
+    return {
+        addPendingDeviceRequest: mocks.addPendingDeviceRequest,
+        getAvailableDevices: mocks.getAvailableDevices
+    };
+});
+vi.mock('../base/devices/functions.web', async importOriginal => {
+    const actual = await importOriginal<typeof import('../base/devices/functions.web')>();
+
+    return {
+        ...actual,
+        getAudioOutputDeviceId: mocks.getAudioOutputDeviceId
+    };
+});
 vi.mock('../base/environment/utils', () => {
     return {
         isIosMobileBrowser: () => false,
@@ -31,7 +52,12 @@ vi.mock('../base/lib-jitsi-meet', () => {
         }
     };
 });
-vi.mock('../base/settings/functions.web', () => ({ getUserSelectedMicDeviceId: () => undefined }));
+vi.mock('../base/settings/functions.web', () => {
+    return {
+        getUserSelectedCameraDeviceId: mocks.getUserSelectedCameraDeviceId,
+        getUserSelectedMicDeviceId: mocks.getUserSelectedMicDeviceId
+    };
+});
 vi.mock('../base/tracks/functions.any', () => ({}));
 vi.mock('../noise-suppression/functions', () => ({ isNoiseSuppressionEnabled: () => false }));
 vi.mock('../prejoin/functions', () => ({ isPrejoinPageVisible: () => true }));
@@ -206,3 +232,301 @@ describe('shouldShowAudioTestOnPrejoin', () => {
         expect(shouldShowAudioTestOnPrejoin(state)).toBe(false);
     });
 });
+
+describe('processExternalDeviceRequest', () => {
+    const unlabeledMic = {
+        deviceId: '',
+        groupId: '',
+        kind: 'audioinput',
+        label: ''
+    } as MediaDeviceInfo;
+    const devices: MediaDeviceInfo[] = [ builtInMic, builtInSpeakers, webcamMic ];
+
+    beforeEach(() => {
+        vi.clearAllMocks();
+        vi.stubGlobal('APP', { conference: { _localTracksInitialized: false } });
+        mocks.getAudioOutputDeviceId.mockReturnValue('built-in-speakers');
+        mocks.getUserSelectedCameraDeviceId.mockReturnValue(undefined);
+        mocks.getUserSelectedMicDeviceId.mockReturnValue(undefined);
+    });
+
+    it('uses fresh state for getAvailableDevices after getAvailableDevices resolves', async () => {
+        let currentState: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [ unlabeledMic ],
+                    audioOutput: [],
+                    videoInput: []
+                }
+            },
+            'features/base/settings': {}
+        };
+        const getState = vi.fn(() => currentState);
+        const dispatch = vi.fn((action: any) => {
+            if (action.type === 'GET_AVAILABLE_DEVICES') {
+                currentState = {
+                    ...currentState,
+                    'features/base/devices': {
+                        availableDevices: {
+                            audioInput: [ builtInMic, webcamMic ],
+                            audioOutput: [ builtInSpeakers ],
+                            videoInput: []
+                        }
+                    }
+                };
+
+                return Promise.resolve(devices);
+            }
+
+            return action;
+        });
+        const responseCallback = vi.fn();
+
+        processExternalDeviceRequest(
+            dispatch as any,
+            getState as any,
+            { type: 'devices', name: 'getAvailableDevices' },
+            responseCallback
+        );
+        await Promise.resolve();
+
+        expect(responseCallback).toHaveBeenCalledWith({
+            audioInput: [ builtInMic, webcamMic ],
+            audioOutput: [ builtInSpeakers ],
+            videoInput: []
+        });
+        expect(mocks.addPendingDeviceRequest).not.toHaveBeenCalled();
+    });
+
+    it('queues getAvailableDevices when device labels remain uninitialized', async () => {
+        const currentState: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [ unlabeledMic ],
+                    audioOutput: [],
+                    videoInput: []
+                }
+            },
+            'features/base/settings': {}
+        };
+        const getState = vi.fn(() => currentState);
+        const dispatch = vi.fn((action: any) => {
+            if (action.type === 'GET_AVAILABLE_DEVICES') {
+                return Promise.resolve([ unlabeledMic ]);
+            }
+
+            return action;
+        });
+        const responseCallback = vi.fn();
+
+        processExternalDeviceRequest(
+            dispatch as any,
+            getState as any,
+            { type: 'devices', name: 'getAvailableDevices' },
+            responseCallback
+        );
+        await Promise.resolve();
+
+        expect(responseCallback).not.toHaveBeenCalled();
+        expect(mocks.addPendingDeviceRequest).toHaveBeenCalledWith({
+            name: 'getAvailableDevices',
+            responseCallback,
+            type: 'devices'
+        });
+    });
+
+    it('uses fresh state and settings for getCurrentDevices after getAvailableDevices resolves', async () => {
+        const webcam = device('videoinput', 'webcam-cam', 'webcam');
+        const allDevices: MediaDeviceInfo[] = [ builtInMic, builtInSpeakers, webcam ];
+        let currentState: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [ unlabeledMic ],
+                    audioOutput: [],
+                    videoInput: []
+                }
+            },
+            'features/base/settings': {}
+        };
+        const getState = vi.fn(() => currentState);
+        const dispatch = vi.fn((action: any) => {
+            if (action.type === 'GET_AVAILABLE_DEVICES') {
+                currentState = {
+                    'features/base/devices': {
+                        availableDevices: {
+                            audioInput: [ builtInMic ],
+                            audioOutput: [ builtInSpeakers ],
+                            videoInput: [ webcam ]
+                        }
+                    },
+                    'features/base/settings': {
+                        cameraDeviceId: 'webcam-cam',
+                        micDeviceId: 'built-in-mic'
+                    }
+                };
+
+                return Promise.resolve(allDevices);
+            }
+
+            return action;
+        });
+        const responseCallback = vi.fn();
+
+        processExternalDeviceRequest(
+            dispatch as any,
+            getState as any,
+            { type: 'devices', name: 'getCurrentDevices' },
+            responseCallback
+        );
+        await Promise.resolve();
+
+        expect(responseCallback).toHaveBeenCalledWith({
+            audioInput: builtInMic,
+            audioOutput: builtInSpeakers,
+            videoInput: webcam
+        });
+        expect(mocks.addPendingDeviceRequest).not.toHaveBeenCalled();
+    });
+
+    it('passes fresh state to user-selected device selectors in getCurrentDevices', async () => {
+        const webcam = device('videoinput', 'webcam-cam', 'webcam');
+        const allDevices: MediaDeviceInfo[] = [ builtInMic, builtInSpeakers, webcam ];
+        let currentState: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [ unlabeledMic ],
+                    audioOutput: [],
+                    videoInput: []
+                }
+            },
+            'features/base/settings': {}
+        };
+        const updatedState: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [ builtInMic ],
+                    audioOutput: [ builtInSpeakers ],
+                    videoInput: [ webcam ]
+                }
+            },
+            'features/base/settings': {
+                userSelectedCameraDeviceId: 'webcam-cam',
+                userSelectedMicDeviceId: 'built-in-mic'
+            }
+        };
+
+        mocks.getUserSelectedMicDeviceId.mockImplementation(
+            (s: any) => s['features/base/settings'].userSelectedMicDeviceId
+        );
+        mocks.getUserSelectedCameraDeviceId.mockImplementation(
+            (s: any) => s['features/base/settings'].userSelectedCameraDeviceId
+        );
+
+        const getState = vi.fn(() => currentState);
+        const dispatch = vi.fn((action: any) => {
+            if (action.type === 'GET_AVAILABLE_DEVICES') {
+                currentState = updatedState;
+
+                return Promise.resolve(allDevices);
+            }
+
+            return action;
+        });
+        const responseCallback = vi.fn();
+
+        processExternalDeviceRequest(
+            dispatch as any,
+            getState as any,
+            { type: 'devices', name: 'getCurrentDevices' },
+            responseCallback
+        );
+        await Promise.resolve();
+
+        expect(mocks.getUserSelectedMicDeviceId).toHaveBeenCalledWith(updatedState);
+        expect(mocks.getUserSelectedCameraDeviceId).toHaveBeenCalledWith(updatedState);
+        expect(responseCallback).toHaveBeenCalledWith({
+            audioInput: builtInMic,
+            audioOutput: builtInSpeakers,
+            videoInput: webcam
+        });
+        expect(mocks.addPendingDeviceRequest).not.toHaveBeenCalled();
+    });
+
+    it('queues getCurrentDevices when device labels remain uninitialized', async () => {
+        const currentState: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [ unlabeledMic ],
+                    audioOutput: [],
+                    videoInput: []
+                }
+            },
+            'features/base/settings': {}
+        };
+        const getState = vi.fn(() => currentState);
+        const dispatch = vi.fn((action: any) => {
+            if (action.type === 'GET_AVAILABLE_DEVICES') {
+                return Promise.resolve([ unlabeledMic ]);
+            }
+
+            return action;
+        });
+        const responseCallback = vi.fn();
+
+        processExternalDeviceRequest(
+            dispatch as any,
+            getState as any,
+            { type: 'devices', name: 'getCurrentDevices' },
+            responseCallback
+        );
+        await Promise.resolve();
+
+        expect(responseCallback).not.toHaveBeenCalled();
+        expect(mocks.addPendingDeviceRequest).toHaveBeenCalledWith({
+            name: 'getCurrentDevices',
+            responseCallback,
+            type: 'devices'
+        });
+    });
+
+    it('queues setDevice for a camera when only microphones have labels so far', () => {
+        const unlabeledCamera = {
+            deviceId: '',
+            groupId: '',
+            kind: 'videoinput',
+            label: ''
+        } as MediaDeviceInfo;
+        const currentState: any = {
+            'features/base/devices': {
+                availableDevices: {
+                    audioInput: [ builtInMic ],
+                    audioOutput: [],
+                    videoInput: [ unlabeledCamera ]
+                }
+            },
+            'features/base/settings': {}
+        };
+        const getState = vi.fn(() => currentState);
+        const dispatch = vi.fn(action => action);
+        const responseCallback = vi.fn();
+        const cameraDevice = {
+            kind: 'videoinput',
+            label: 'Webcam'
+        };
+
+        processExternalDeviceRequest(
+            dispatch as any,
+            getState as any,
+            { device: cameraDevice, name: 'setDevice', type: 'devices' },
+            responseCallback
+        );
+
+        expect(responseCallback).not.toHaveBeenCalled();
+        expect(mocks.addPendingDeviceRequest).toHaveBeenCalledWith({
+            device: cameraDevice,
+            name: 'setDevice',
+            responseCallback,
+            type: 'devices'
+        });
+    });
+});
```

</details>

### `react/features/device-selection/functions.web.ts`

#### Hunk 1 of 6 (`@@ -9,6 +9,7 @@`) — `import {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript"> 9 &#124;   } from '../base/devices/actions.web';&#10;10 &#124;   import {&#10;11 &#124;       areDeviceLabelsInitialized,&#10;&#32;&#10;12 &#124;       getAudioOutputDeviceId,&#10;13 &#124;       getDeviceIdByLabel,&#10;14 &#124;       groupDevicesByKind,</pre> | <pre lang="typescript"> 9 &#124;   } from '../base/devices/actions.web';&#10;10 &#124;   import {&#10;11 &#124;       areDeviceLabelsInitialized,&#10;12 &#124; +     flattenAvailableDevices,&#10;13 &#124;       getAudioOutputDeviceId,&#10;14 &#124;       getDeviceIdByLabel,&#10;15 &#124;       groupDevicesByKind,</pre> |

> **Why this change was made:** The code hunk imports the `flattenAvailableDevices` helper from the local device-selection functions to support the updated logic in `processExternalDeviceRequest`. This import is necessary because the refactored asynchronous handlers now evaluate fresh Redux state and device properties *after* `getAvailableDevices()` resolves. Bringing in this utility avoids relying on stale closures captured prior to the asynchronous dispatch call.

#### Hunk 2 of 6 (`@@ -217,7 +218,6 @@`) — `export function processExternalDeviceRequest( // eslint-disable-line max-params`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">217 &#124;           return false;&#10;218 &#124;       }&#10;219 &#124;       const state = getState();&#10;220 &#124; -     const settings = state&#91;'features/base/settings'&#93;;&#10;221 &#124;       let result = true;&#10;222 &#124;   &#10;223 &#124;       switch (request.name) {</pre> | <pre lang="typescript">218 &#124;           return false;&#10;219 &#124;       }&#10;220 &#124;       const state = getState();&#10;&#32;&#10;221 &#124;       let result = true;&#10;222 &#124;   &#10;223 &#124;       switch (request.name) {</pre> |

> **Why this change was made:** The pre-dispatch extraction of `settings` from `getState()` was removed to prevent `processExternalDeviceRequest` from referencing stale state after asynchronous execution. By deferring the state read until after `getAvailableDevices()` resolves, the `.then()` callbacks in both `getCurrentDevices` and `getAvailableDevices` evaluate `areDeviceLabelsInitialized(getState())` and read current settings against the newly populated Redux store. This ensures external device requests successfully execute immediately when labels become available rather than incorrectly falling back to queueing via `addPendingDeviceRequest`.

#### Hunk 3 of 6 (`@@ -235,7 +235,10 @@`) — `export function processExternalDeviceRequest( // eslint-disable-line max-params`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">235 &#124;           break;&#10;236 &#124;       case 'getCurrentDevices'&#58; // &#64;ts-ignore&#10;237 &#124;           dispatch(getAvailableDevices()).then((devices&#58; MediaDeviceInfo&#91;&#93;) =&gt; {&#10;238 &#124; -             if (areDeviceLabelsInitialized(state)) {&#10;&#32;&#10;&#32;&#10;&#32;&#10;239 &#124;                   const deviceDescriptions&#58; any = {&#10;240 &#124;                       audioInput&#58; undefined,&#10;241 &#124;                       audioOutput&#58; undefined,</pre> | <pre lang="typescript">235 &#124;           break;&#10;236 &#124;       case 'getCurrentDevices'&#58; // &#64;ts-ignore&#10;237 &#124;           dispatch(getAvailableDevices()).then((devices&#58; MediaDeviceInfo&#91;&#93;) =&gt; {&#10;238 &#124; +             const currentState = getState();&#10;239 &#124; + &#10;240 &#124; +             if (areDeviceLabelsInitialized(currentState)) {&#10;241 &#124; +                 const settings = currentState&#91;'features/base/settings'&#93;;&#10;242 &#124;                   const deviceDescriptions&#58; any = {&#10;243 &#124;                       audioInput&#58; undefined,&#10;244 &#124;                       audioOutput&#58; undefined,</pre> |

> **Why this change was made:** In `processExternalDeviceRequest`, the `.then()` callback for `getCurrentDevices` was updated to invoke `getState()` and capture `currentState` instead of relying on the stale pre-dispatch `state` variable. This approach ensures that `areDeviceLabelsInitialized(currentState)` evaluates correctly and the subsequent `settings` extraction reads up-to-date values after `getAvailableDevices()` populates the Redux store asynchronously.

#### Hunk 4 of 6 (`@@ -243,8 +246,8 @@`) — `export function processExternalDeviceRequest( // eslint-disable-line max-params`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">243 &#124;                   };&#10;244 &#124;   &#10;245 &#124;                   const audioOutputDeviceId = getAudioOutputDeviceId();&#10;246 &#124; -                 const audioInputDeviceId = settings.micDeviceId ?? getUserSelectedMicDeviceId(state);&#10;247 &#124; -                 const videoInputDeviceId = settings.cameraDeviceId ?? getUserSelectedCameraDeviceId(state);&#10;248 &#124;   &#10;249 &#124;                   devices.forEach(device =&gt; {&#10;250 &#124;                       const { deviceId, kind } = device;</pre> | <pre lang="typescript">246 &#124;                   };&#10;247 &#124;   &#10;248 &#124;                   const audioOutputDeviceId = getAudioOutputDeviceId();&#10;249 &#124; +                 const audioInputDeviceId = settings.micDeviceId ?? getUserSelectedMicDeviceId(currentState);&#10;250 &#124; +                 const videoInputDeviceId = settings.cameraDeviceId ?? getUserSelectedCameraDeviceId(currentState);&#10;251 &#124;   &#10;252 &#124;                   devices.forEach(device =&gt; {&#10;253 &#124;                       const { deviceId, kind } = device;</pre> |

> **Why this change was made:** The hunk updates `processExternalDeviceRequest` in `react/features/device-selection/functions.web.ts` to evaluate `audioInputDeviceId` and `videoInputDeviceId` using `currentState` instead of the stale pre-dispatch `state`. This change ensures that when `getUserSelectedMicDeviceId` and `getUserSelectedCameraDeviceId` run inside the `.then()` callback of `dispatch(getAvailableDevices())`, they access the freshly populated device state rather than outdated closure values. This approach prevents `getCurrentDevices` and `getAvailableDevices` requests from incorrectly falling back to queuing via `addPendingDeviceRequest` when labels have just become available.

#### Hunk 5 of 6 (`@@ -283,7 +286,7 @@`) — `export function processExternalDeviceRequest( // eslint-disable-line max-params`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">283 &#124;           break;&#10;284 &#124;       case 'getAvailableDevices'&#58; // &#64;ts-ignore&#10;285 &#124;           dispatch(getAvailableDevices()).then((devices&#58; MediaDeviceInfo&#91;&#93;) =&gt; {&#10;286 &#124; -             if (areDeviceLabelsInitialized(state)) {&#10;287 &#124;                   responseCallback(groupDevicesByKind(devices));&#10;288 &#124;               } else {&#10;289 &#124;                   // The labels are not available if the A/V permissions are</pre> | <pre lang="typescript">286 &#124;           break;&#10;287 &#124;       case 'getAvailableDevices'&#58; // &#64;ts-ignore&#10;288 &#124;           dispatch(getAvailableDevices()).then((devices&#58; MediaDeviceInfo&#91;&#93;) =&gt; {&#10;289 &#124; +             if (areDeviceLabelsInitialized(getState())) {&#10;290 &#124;                   responseCallback(groupDevicesByKind(devices));&#10;291 &#124;               } else {&#10;292 &#124;                   // The labels are not available if the A/V permissions are</pre> |

> **Why this change was made:** The `processExternalDeviceRequest` function was updated in the `getAvailableDevices` case block to call `getState()` directly inside the promise resolution handler rather than evaluating `areDeviceLabelsInitialized` against a stale pre-dispatch `state` reference. This change ensures that the logic correctly detects when device labels have been successfully populated by the asynchronous `getAvailableDevices()` action instead of erroneously falling back to queueing a pending request.

#### Hunk 6 of 6 (`@@ -299,8 +302,10 @@`) — `export function processExternalDeviceRequest( // eslint-disable-line max-params`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">299 &#124;           break;&#10;300 &#124;       case 'setDevice'&#58; {&#10;301 &#124;           const { device } = request;&#10;&#32;&#10;&#32;&#10;302 &#124;   &#10;303 &#124; -         if (!areDeviceLabelsInitialized(state)) {&#10;304 &#124;               dispatch(addPendingDeviceRequest({&#10;305 &#124;                   type&#58; 'devices',&#10;306 &#124;                   name&#58; 'setDevice',</pre> | <pre lang="typescript">302 &#124;           break;&#10;303 &#124;       case 'setDevice'&#58; {&#10;304 &#124;           const { device } = request;&#10;305 &#124; +         const sameKind = flattenAvailableDevices(state&#91;'features/base/devices'&#93;.availableDevices)&#10;306 &#124; +             .filter(({ kind }) =&gt; kind === device.kind.toLowerCase());&#10;307 &#124;   &#10;308 &#124; +         if (!areDeviceLabelsInitialized(state) &#124;&#124; (sameKind.length &gt; 0 &amp;&amp; sameKind.every(({ label }) =&gt; !label))) {&#10;309 &#124;               dispatch(addPendingDeviceRequest({&#10;310 &#124;                   type&#58; 'devices',&#10;311 &#124;                   name&#58; 'setDevice',</pre> |

> **Why this change was made:** In `processExternalDeviceRequest` for the `setDevice` case, the code now flattens `availableDevices` and filters them by the requested device kind to check if every matching device lacks a label. This condition was added alongside `areDeviceLabelsInitialized(state)` to ensure requests are correctly pended when device labels are missing, even if the initialization flag itself is technically set. This approach was chosen to handle edge cases where devices exist without labels, preventing premature execution of device selection commands against unpopulated hardware states.

<details>
<summary>View Red/Green Color Diff for <code>react/features/device-selection/functions.web.ts</code></summary>

```diff
diff --git a/react/features/device-selection/functions.web.ts b/react/features/device-selection/functions.web.ts
index b5ebdbdd61fc..42bfb8f605c8 100644
--- a/react/features/device-selection/functions.web.ts
+++ b/react/features/device-selection/functions.web.ts
@@ -9,6 +9,7 @@ import {
 } from '../base/devices/actions.web';
 import {
     areDeviceLabelsInitialized,
+    flattenAvailableDevices,
     getAudioOutputDeviceId,
     getDeviceIdByLabel,
     groupDevicesByKind,
@@ -217,7 +218,6 @@ export function processExternalDeviceRequest( // eslint-disable-line max-params
         return false;
     }
     const state = getState();
-    const settings = state['features/base/settings'];
     let result = true;
 
     switch (request.name) {
@@ -235,7 +235,10 @@ export function processExternalDeviceRequest( // eslint-disable-line max-params
         break;
     case 'getCurrentDevices': // @ts-ignore
         dispatch(getAvailableDevices()).then((devices: MediaDeviceInfo[]) => {
-            if (areDeviceLabelsInitialized(state)) {
+            const currentState = getState();
+
+            if (areDeviceLabelsInitialized(currentState)) {
+                const settings = currentState['features/base/settings'];
                 const deviceDescriptions: any = {
                     audioInput: undefined,
                     audioOutput: undefined,
@@ -243,8 +246,8 @@ export function processExternalDeviceRequest( // eslint-disable-line max-params
                 };
 
                 const audioOutputDeviceId = getAudioOutputDeviceId();
-                const audioInputDeviceId = settings.micDeviceId ?? getUserSelectedMicDeviceId(state);
-                const videoInputDeviceId = settings.cameraDeviceId ?? getUserSelectedCameraDeviceId(state);
+                const audioInputDeviceId = settings.micDeviceId ?? getUserSelectedMicDeviceId(currentState);
+                const videoInputDeviceId = settings.cameraDeviceId ?? getUserSelectedCameraDeviceId(currentState);
 
                 devices.forEach(device => {
                     const { deviceId, kind } = device;
@@ -283,7 +286,7 @@ export function processExternalDeviceRequest( // eslint-disable-line max-params
         break;
     case 'getAvailableDevices': // @ts-ignore
         dispatch(getAvailableDevices()).then((devices: MediaDeviceInfo[]) => {
-            if (areDeviceLabelsInitialized(state)) {
+            if (areDeviceLabelsInitialized(getState())) {
                 responseCallback(groupDevicesByKind(devices));
             } else {
                 // The labels are not available if the A/V permissions are
@@ -299,8 +302,10 @@ export function processExternalDeviceRequest( // eslint-disable-line max-params
         break;
     case 'setDevice': {
         const { device } = request;
+        const sameKind = flattenAvailableDevices(state['features/base/devices'].availableDevices)
+            .filter(({ kind }) => kind === device.kind.toLowerCase());
 
-        if (!areDeviceLabelsInitialized(state)) {
+        if (!areDeviceLabelsInitialized(state) || (sameKind.length > 0 && sameKind.every(({ label }) => !label))) {
             dispatch(addPendingDeviceRequest({
                 type: 'devices',
                 name: 'setDevice',
```

</details>

## Verbatim Discussion Thread

**[Review - COMMENTED] @damencho:** *(2026-12-15T16:52:18Z)*

The fix looks correct. `getAvailableDevices()` updates the device list in Redux before it resolves, so the label check has to read the state again. The two "uses fresh state" tests fail with the old source and pass with this change.

**A related case is still not answered (it was there before this PR)**

The `UPDATE_DEVICE_LIST` handler in [`base/devices/middleware.web.ts`](https://github.com/jitsi/jitsi-meet/blob/dba1bdeb9cd5456e34feafbeaee82d27045d258c/react/features/base/devices/middleware.web.ts#L239-L244) calls `areDeviceLabelsInitialized(store.getState())` before `next(action)`. The update that first brings the labels is checked against the old list without labels, so the pending requests are not processed. Later refreshes with the same devices do not dispatch an update, so the request stays queued until the device list changes again.

I reproduced it with the real reducer, middleware and `getAvailableDevices` action: a `getAvailableDevices` request made before the permission is granted is still queued after the labels appear, and also after the local tracks are initialized and the list is refreshed.

Checking the labels after `next(action)` fixed it in my test:

```diff
     case UPDATE_DEVICE_LIST:
         logDevices(action.devices, 'Device list updated');
-        if (areDeviceLabelsInitialized(store.getState())) {
-            return _processPendingRequests(store, next, action);
-        }
-        break;
+
+        return _processPendingRequests(store, next, action);
```

```diff
-    if (!pendingRequests || pendingRequests.length === 0) {
+    if (!pendingRequests || pendingRequests.length === 0 || !areDeviceLabelsInitialized(state)) {
```

Could you add this here, with a test, or in a follow-up PR?

**Tests (optional)**

- `areDeviceLabelsInitialized` is mocked with a `labelsInitialized` field that is not in the real state. The tests show that the state is read again, but not that a list with labels is recognized.
- The `getCurrentDevices` test sets `micDeviceId` and `cameraDeviceId`, so nothing checks that `getUserSelectedMicDeviceId` and `getUserSelectedCameraDeviceId` get the new state.


---

**[PR Comment] @YugSurana:** *(2026-12-15T17:52:12Z)*

@damencho Thanks for the thorough review and for catching that related bug in `base/devices/middleware.web.ts`!

I've included it in this PR:

- Updated `UPDATE_DEVICE_LIST` in `react/features/base/devices/middleware.web.ts` to always delegate to `_processPendingRequests` and check `areDeviceLabelsInitialized(state)` after `next(action)`.
- Added unit tests in `react/features/base/devices/middleware.web.test.ts` covering both when `UPDATE_DEVICE_LIST` first brings labeled devices and when labels are still empty.
- Updated `react/features/device-selection/functions.web.test.ts` to use the real `areDeviceLabelsInitialized` / `groupDevicesByKind` with real `availableDevices`, and added a test verifying `getUserSelectedMicDeviceId` and `getUserSelectedCameraDeviceId` receive the fresh state when `settings` doesn't have `micDeviceId` / `cameraDeviceId`.

---

**[Review - COMMENTED] @damencho:** *(2026-12-15T18:01:30Z)*

Thanks for the quick update. The new tests cover the points from my review, and they fail with the old code.

The middleware change that I suggested has a side effect that I missed. A queued `setDevice` request for a camera is lost when the microphone is allowed first.

`areDeviceLabelsInitialized` returns `true` when any device has a label. The queue is now processed when only the microphone has a label, so `setDevice` with a camera label finds no device. It answers `false` and the request is removed from the queue. This can happen when a user joins with video muted, because only the microphone is requested at that point. The queued request can come from `devices.videoInput` in the URL or from an early `setVideoInputDevice()` call.

I ran this with the real reducer, middleware and actions, with simulated device lists (not in a browser):

| Scenario | Before this PR | This PR | With the change below |
|---|---|---|---|
| Microphone and camera allowed together, camera request queued | not answered | camera selected | camera selected |
| Microphone allowed first, camera later, camera request queued | camera selected | `false`, camera not selected | camera selected |

Two changes fixed it in my test:

1. In `setDevice` (`device-selection/functions.web.ts`), queue the request also when devices of that kind are listed, but none of them has a label:

```diff
         const { device } = request;
+        const sameKind = flattenAvailableDevices(state['features/base/devices'].availableDevices)
+            .filter(({ kind }) => kind === device.kind.toLowerCase());

-        if (!areDeviceLabelsInitialized(state)) {
+        if (!areDeviceLabelsInitialized(state) || (sameKind.length > 0 && sameKind.every(({ label }) => !label))) {
```

2. In `_processPendingRequests` (`base/devices/middleware.web.ts`), clear the queue before the loop. If it is cleared after the loop, a request that was queued again is removed:

```diff
+    dispatch(removePendingDeviceRequests());
     pendingRequests.forEach((request: any) => {
         processExternalDeviceRequest(
             dispatch,
             getState,
             request,
             request.responseCallback);
     });
-    dispatch(removePendingDeviceRequests());
```

Could you add these, with a test for the case where the microphone is allowed first?


---

**[PR Comment] @YugSurana:** *(2026-12-15T18:19:33Z)*

Good catch on the microphone-first case! I've pushed both changes along with tests:

- Updated `setDevice` in `react/features/device-selection/functions.web.ts` to also queue the request when devices of `device.kind` are listed in `availableDevices` without any labels yet.
- Moved `dispatch(removePendingDeviceRequests())` before the `pendingRequests.forEach(...)` loop in `react/features/base/devices/middleware.web.ts` so re-queued requests aren't cleared right after.
- Added unit tests in `react/features/device-selection/functions.web.test.ts` and `react/features/base/devices/middleware.web.test.ts` covering a queued camera `setDevice` request when the microphone is allowed first and the camera later.

Ready for another look!

---

**[Review - APPROVED] @damencho:** *(2026-12-15T18:29:48Z)*

---

**[PR Comment] @damencho:** *(2026-12-15T18:29:50Z)*

ok to test
