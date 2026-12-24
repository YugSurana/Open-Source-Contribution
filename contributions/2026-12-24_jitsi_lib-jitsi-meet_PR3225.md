# [jitsi/lib-jitsi-meet] PR #3225: feat(xmpp): retry join with backoff on wait/resource-constraint error

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/lib-jitsi-meet](https://github.com/jitsi/lib-jitsi-meet) |
| **Pull Request** | [#3225 — feat(xmpp): retry join with backoff on wait/resource-constraint error](https://github.com/jitsi/lib-jitsi-meet/pull/3225) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-24T00:00:49Z` |
| **Branches** | `feat/retry-join-on-resource-constraint` → `master` |
| **Diff Stats** | `+126` / `-2` across `3` file(s) |
| **Linked Issue(s)** | _None linked_ |

## AI Summary

- **The Problem (Issue):** When Prosody rejects a MUC join due to a temporary `wait` and `resource-constraint` error, `ChatRoom.onPresenceError` immediately falls through to surface a generic connection error to the user. This premature failure occurs because the system lacks a retry mechanism for handling rate-limited or full join queues.
- **The Solution (PR):** Updated `ChatRoom.onPresenceError` to automatically retry joining the room up to three times using jittered exponential backoff when encountering this specific error. Added logic to clear pending retry timers on successful joins or when leaving, and introduced unit tests to verify the new retry and cancellation behavior.

## Code Changes

### `modules/util/Retry.ts`

#### Hunk 1 of 1 (`@@ -6,9 +6,15 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript"> 6 &#124;    &#42; &#64;param {number} retry - The retry number.&#10; 7 &#124;    &#42; &#64;param {number} minDelay - The minimal delay in milliseconds.&#10; 8 &#124;    &#42; &#64;param {number} base - The exponent base.&#10;&#32;&#10; 9 &#124;    &#42; &#64;returns {number} - The amount of waiting before trying another time given in milliseconds.&#10;10 &#124;    &#42; &#64;private&#10;11 &#124;    &#42;/&#10;12 &#124; - export function getJitterDelay(retry&#58; number, minDelay&#58; number = 500, base&#58; number = 2)&#58; number {&#10;13 &#124; -     return Math.floor((Math.random() &#42; ((Math.pow(base, retry) &#42; 1000) - minDelay)) + minDelay);&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;14 &#124;   }</pre> | <pre lang="typescript"> 6 &#124;    &#42; &#64;param {number} retry - The retry number.&#10; 7 &#124;    &#42; &#64;param {number} minDelay - The minimal delay in milliseconds.&#10; 8 &#124;    &#42; &#64;param {number} base - The exponent base.&#10; 9 &#124; +  &#42; &#64;param {number} &#91;maxDelay&#93; - Optional maximum delay cap in milliseconds.&#10;10 &#124;    &#42; &#64;returns {number} - The amount of waiting before trying another time given in milliseconds.&#10;11 &#124;    &#42; &#64;private&#10;12 &#124;    &#42;/&#10;13 &#124; + // eslint-disable-next-line max-params&#10;14 &#124; + export function getJitterDelay(retry&#58; number, minDelay&#58; number = 500, base&#58; number = 2, maxDelay?&#58; number)&#58; number {&#10;15 &#124; +     const upperBound = maxDelay !== undefined&#10;16 &#124; +         ? Math.min(Math.pow(base, retry) &#42; 1000, maxDelay)&#10;17 &#124; +         &#58; Math.pow(base, retry) &#42; 1000;&#10;18 &#124; + &#10;19 &#124; +     return Math.floor((Math.random() &#42; (upperBound - minDelay)) + minDelay);&#10;20 &#124;   }</pre> |

> **Why this change was made:** The `getJitterDelay` utility function in `modules/util/Retry.ts` was updated to accept an optional `maxDelay` parameter, which caps the upper bound of the calculated exponential backoff window via `Math.min`. This addition allows callers to safely restrict maximum retry intervals when implementing backoff logic for transient MUC join failures.

<details>
<summary>View Red/Green Color Diff for <code>modules/util/Retry.ts</code></summary>

```diff
diff --git a/modules/util/Retry.ts b/modules/util/Retry.ts
index ac54b1523a..316df30f65 100644
--- a/modules/util/Retry.ts
+++ b/modules/util/Retry.ts
@@ -6,9 +6,15 @@
  * @param {number} retry - The retry number.
  * @param {number} minDelay - The minimal delay in milliseconds.
  * @param {number} base - The exponent base.
+ * @param {number} [maxDelay] - Optional maximum delay cap in milliseconds.
  * @returns {number} - The amount of waiting before trying another time given in milliseconds.
  * @private
  */
-export function getJitterDelay(retry: number, minDelay: number = 500, base: number = 2): number {
-    return Math.floor((Math.random() * ((Math.pow(base, retry) * 1000) - minDelay)) + minDelay);
+// eslint-disable-next-line max-params
+export function getJitterDelay(retry: number, minDelay: number = 500, base: number = 2, maxDelay?: number): number {
+    const upperBound = maxDelay !== undefined
+        ? Math.min(Math.pow(base, retry) * 1000, maxDelay)
+        : Math.pow(base, retry) * 1000;
+
+    return Math.floor((Math.random() * (upperBound - minDelay)) + minDelay);
 }
```

</details>

### `modules/xmpp/ChatRoom.spec.ts`

#### Hunk 1 of 1 (`@@ -1656,6 +1656,88 @@`) — `describe('ChatRoom', () => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">1656 &#124;           });&#10;1657 &#124;       });&#10;1658 &#124;   &#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;1659 &#124;       describe('onMessage - json-message sender identity', () =&gt; {&#10;1660 &#124;           const ROOM&#95;JID = 'someroom&#64;muc.example.com';&#10;1661 &#124;           const OCCUPANT&#95;JID = &#96;${ROOM&#95;JID}/abc123&#96;;</pre> | <pre lang="typescript">1656 &#124;           });&#10;1657 &#124;       });&#10;1658 &#124;   &#10;1659 &#124; +     describe('onPresenceError - resource constraint wait', () =&gt; {&#10;1660 &#124; +         const ROOM&#95;JID = 'someroom&#64;muc.example.com';&#10;1661 &#124; +         const OCCUPANT&#95;JID = &#96;${ROOM&#95;JID}/me&#96;;&#10;1662 &#124; +         let room&#58; ChatRoom;&#10;1663 &#124; +         let emitterSpy&#58; jasmine.Spy;&#10;1664 &#124; +         let joinSpy&#58; jasmine.Spy;&#10;1665 &#124; + &#10;1666 &#124; +         const waitResourceConstraintPresence = () =&gt; {&#10;1667 &#124; +             const presStr = ''&#10;1668 &#124; +                 + &#96;&lt;presence to="user&#64;example.com/res" from="${OCCUPANT&#95;JID}" type="error"&gt;&#96;&#10;1669 &#124; +                     + '&lt;error type="wait" by="muc.example.com"&gt;'&#10;1670 &#124; +                         + '&lt;resource-constraint xmlns="urn&#58;ietf&#58;params&#58;xml&#58;ns&#58;xmpp-stanzas"/&gt;'&#10;1671 &#124; +                         + '&lt;text xmlns="urn&#58;ietf&#58;params&#58;xml&#58;ns&#58;xmpp-stanzas"&gt;Join queue is full&lt;/text&gt;'&#10;1672 &#124; +                     + '&lt;/error&gt;'&#10;1673 &#124; +                 + '&lt;/presence&gt;';&#10;1674 &#124; + &#10;1675 &#124; +             return new DOMParser().parseFromString(presStr, 'text/xml').documentElement;&#10;1676 &#124; +         };&#10;1677 &#124; + &#10;1678 &#124; +         beforeEach(() =&gt; {&#10;1679 &#124; +             jasmine.clock().install();&#10;1680 &#124; +             const xmpp = {&#10;1681 &#124; +                 moderator&#58; new Moderator({&#10;1682 &#124; +                     options&#58; {}&#10;1683 &#124; +                 } as any),&#10;1684 &#124; +                 options&#58; { hosts&#58; {} },&#10;1685 &#124; +                 addListener&#58; () =&gt; {}, // eslint-disable-line no-empty-function&#10;1686 &#124; +                 removeListener&#58; () =&gt; {} // eslint-disable-line no-empty-function&#10;1687 &#124; +             };&#10;1688 &#124; +             const connection = {&#10;1689 &#124; +                 emuc&#58; {&#10;1690 &#124; +                     doLeave&#58; () =&gt; {} // eslint-disable-line no-empty-function&#10;1691 &#124; +                 }&#10;1692 &#124; +             };&#10;1693 &#124; + &#10;1694 &#124; +             room = new ChatRoom(&#10;1695 &#124; +                 connection as unknown as XmppConnection,&#10;1696 &#124; +                 ROOM&#95;JID,&#10;1697 &#124; +                 'password',&#10;1698 &#124; +                 xmpp as any,&#10;1699 &#124; +                 {} /&#42; options &#42;/);&#10;1700 &#124; +             room.myroomjid = OCCUPANT&#95;JID;&#10;1701 &#124; +             emitterSpy = spyOn(room.eventEmitter, 'emit');&#10;1702 &#124; +             joinSpy = spyOn(room, 'join');&#10;1703 &#124; +         });&#10;1704 &#124; + &#10;1705 &#124; +         afterEach(() =&gt; {&#10;1706 &#124; +             jasmine.clock().uninstall();&#10;1707 &#124; +         });&#10;1708 &#124; + &#10;1709 &#124; +         it('retries join up to 8 times with backoff capped at 30s and then emits ROOM&#95;CONNECT&#95;ERROR', () =&gt; {&#10;1710 &#124; +             spyOn(Math, 'random').and.returnValue(0.9999);&#10;1711 &#124; + &#10;1712 &#124; +             for (let i = 1; i &lt;= 8; i++) {&#10;1713 &#124; +                 room.onPresenceError(waitResourceConstraintPresence(), OCCUPANT&#95;JID);&#10;1714 &#124; +                 expect(emitterSpy).not.toHaveBeenCalled();&#10;1715 &#124; + &#10;1716 &#124; +                 jasmine.clock().tick(30000);&#10;1717 &#124; +                 expect(joinSpy).toHaveBeenCalledTimes(i);&#10;1718 &#124; +                 expect(joinSpy).toHaveBeenCalledWith('password', false);&#10;1719 &#124; +             }&#10;1720 &#124; + &#10;1721 &#124; +             // 9th error exhausts retries and surfaces ROOM&#95;CONNECT&#95;ERROR.&#10;1722 &#124; +             room.onPresenceError(waitResourceConstraintPresence(), OCCUPANT&#95;JID);&#10;1723 &#124; +             jasmine.clock().tick(30000);&#10;1724 &#124; + &#10;1725 &#124; +             expect(joinSpy).toHaveBeenCalledTimes(8);&#10;1726 &#124; +             expect(emitterSpy).toHaveBeenCalledWith(XMPPEvents.ROOM&#95;CONNECT&#95;ERROR);&#10;1727 &#124; +             expect(emitterSpy).not.toHaveBeenCalledWith(XMPPEvents.ROOM&#95;TIME&#95;LIMIT&#95;ERROR);&#10;1728 &#124; +         });&#10;1729 &#124; + &#10;1730 &#124; +         it('cancels a pending retry if leave is called', () =&gt; {&#10;1731 &#124; +             room.onPresenceError(waitResourceConstraintPresence(), OCCUPANT&#95;JID);&#10;1732 &#124; +             room.leave();&#10;1733 &#124; + &#10;1734 &#124; +             jasmine.clock().tick(30000);&#10;1735 &#124; + &#10;1736 &#124; +             expect(joinSpy).not.toHaveBeenCalled();&#10;1737 &#124; +             expect(emitterSpy).not.toHaveBeenCalled();&#10;1738 &#124; +         });&#10;1739 &#124; +     });&#10;1740 &#124; + &#10;1741 &#124;       describe('onMessage - json-message sender identity', () =&gt; {&#10;1742 &#124;           const ROOM&#95;JID = 'someroom&#64;muc.example.com';&#10;1743 &#124;           const OCCUPANT&#95;JID = &#96;${ROOM&#95;JID}/abc123&#96;;</pre> |

> **Why this change was made:** The hunk introduces comprehensive unit tests in `ChatRoom.spec.ts` to validate the new resilient join behavior when facing transient MUC rate-limiting errors. It uses Jasmine's mock clock and spies to verify that `ChatRoom.onPresenceError` successfully triggers up to eight exponential backoff retries via `room.join` when receiving a `wait`/`resource-constraint` presence error before finally emitting `XMPPEvents.ROOM_CONNECT_ERROR`. Additionally, it confirms that calling `room.leave()` properly cleans up any pending retry timers to prevent unwanted reconnection attempts after a user exits the room.

<details>
<summary>View Red/Green Color Diff for <code>modules/xmpp/ChatRoom.spec.ts</code></summary>

```diff
diff --git a/modules/xmpp/ChatRoom.spec.ts b/modules/xmpp/ChatRoom.spec.ts
index 9cacd49a4c..f3006d8b3c 100644
--- a/modules/xmpp/ChatRoom.spec.ts
+++ b/modules/xmpp/ChatRoom.spec.ts
@@ -1656,6 +1656,88 @@ describe('ChatRoom', () => {
         });
     });
 
+    describe('onPresenceError - resource constraint wait', () => {
+        const ROOM_JID = 'someroom@muc.example.com';
+        const OCCUPANT_JID = `${ROOM_JID}/me`;
+        let room: ChatRoom;
+        let emitterSpy: jasmine.Spy;
+        let joinSpy: jasmine.Spy;
+
+        const waitResourceConstraintPresence = () => {
+            const presStr = ''
+                + `<presence to="user@example.com/res" from="${OCCUPANT_JID}" type="error">`
+                    + '<error type="wait" by="muc.example.com">'
+                        + '<resource-constraint xmlns="urn:ietf:params:xml:ns:xmpp-stanzas"/>'
+                        + '<text xmlns="urn:ietf:params:xml:ns:xmpp-stanzas">Join queue is full</text>'
+                    + '</error>'
+                + '</presence>';
+
+            return new DOMParser().parseFromString(presStr, 'text/xml').documentElement;
+        };
+
+        beforeEach(() => {
+            jasmine.clock().install();
+            const xmpp = {
+                moderator: new Moderator({
+                    options: {}
+                } as any),
+                options: { hosts: {} },
+                addListener: () => {}, // eslint-disable-line no-empty-function
+                removeListener: () => {} // eslint-disable-line no-empty-function
+            };
+            const connection = {
+                emuc: {
+                    doLeave: () => {} // eslint-disable-line no-empty-function
+                }
+            };
+
+            room = new ChatRoom(
+                connection as unknown as XmppConnection,
+                ROOM_JID,
+                'password',
+                xmpp as any,
+                {} /* options */);
+            room.myroomjid = OCCUPANT_JID;
+            emitterSpy = spyOn(room.eventEmitter, 'emit');
+            joinSpy = spyOn(room, 'join');
+        });
+
+        afterEach(() => {
+            jasmine.clock().uninstall();
+        });
+
+        it('retries join up to 8 times with backoff capped at 30s and then emits ROOM_CONNECT_ERROR', () => {
+            spyOn(Math, 'random').and.returnValue(0.9999);
+
+            for (let i = 1; i <= 8; i++) {
+                room.onPresenceError(waitResourceConstraintPresence(), OCCUPANT_JID);
+                expect(emitterSpy).not.toHaveBeenCalled();
+
+                jasmine.clock().tick(30000);
+                expect(joinSpy).toHaveBeenCalledTimes(i);
+                expect(joinSpy).toHaveBeenCalledWith('password', false);
+            }
+
+            // 9th error exhausts retries and surfaces ROOM_CONNECT_ERROR.
+            room.onPresenceError(waitResourceConstraintPresence(), OCCUPANT_JID);
+            jasmine.clock().tick(30000);
+
+            expect(joinSpy).toHaveBeenCalledTimes(8);
+            expect(emitterSpy).toHaveBeenCalledWith(XMPPEvents.ROOM_CONNECT_ERROR);
+            expect(emitterSpy).not.toHaveBeenCalledWith(XMPPEvents.ROOM_TIME_LIMIT_ERROR);
+        });
+
+        it('cancels a pending retry if leave is called', () => {
+            room.onPresenceError(waitResourceConstraintPresence(), OCCUPANT_JID);
+            room.leave();
+
+            jasmine.clock().tick(30000);
+
+            expect(joinSpy).not.toHaveBeenCalled();
+            expect(emitterSpy).not.toHaveBeenCalled();
+        });
+    });
+
     describe('onMessage - json-message sender identity', () => {
         const ROOM_JID = 'someroom@muc.example.com';
         const OCCUPANT_JID = `${ROOM_JID}/abc123`;
```

</details>

### `modules/xmpp/ChatRoom.ts`

#### Hunk 1 of 4 (`@@ -374,6 +374,8 @@`) — `export default class ChatRoom extends Listenable {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">374 &#124;       private focusFeatures?&#58; Set&lt;string&gt;;&#10;375 &#124;       private subject?&#58; string;&#10;376 &#124;       private &#95;roomCreationRetries?&#58; number;&#10;&#32;&#10;&#32;&#10;377 &#124;       private cachedShortTermCredentials?&#58; Record&lt;string, string&gt;;&#10;378 &#124;       public xmpp&#58; XMPP;&#10;379 &#124;       public connection&#58; XmppConnection;</pre> | <pre lang="typescript">374 &#124;       private focusFeatures?&#58; Set&lt;string&gt;;&#10;375 &#124;       private subject?&#58; string;&#10;376 &#124;       private &#95;roomCreationRetries?&#58; number;&#10;377 &#124; +     private &#95;resourceConstraintRetries?&#58; number;&#10;378 &#124; +     private &#95;resourceConstraintRetryTimeout?&#58; ReturnType&lt;typeof setTimeout&gt;;&#10;379 &#124;       private cachedShortTermCredentials?&#58; Record&lt;string, string&gt;;&#10;380 &#124;       public xmpp&#58; XMPP;&#10;381 &#124;       public connection&#58; XmppConnection;</pre> |

> **Why this change was made:** Added new private member variables `_resourceConstraintRetries` and `_resourceConstraintRetryTimeout` to track the state of connection retry attempts when encountering rate-limiting errors, mirroring existing retry tracking patterns.

#### Hunk 2 of 4 (`@@ -986,6 +988,9 @@`) — `export default class ChatRoom extends Listenable {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">986 &#124;   &#10;987 &#124;               if (!this.joined) {&#10;988 &#124;                   this.joined = true;&#10;&#32;&#10;&#32;&#10;&#32;&#10;989 &#124;                   const now = this.connectionTimes&#91;'muc.joined'&#93;&#10;990 &#124;                       = window.performance.now();&#10;991 &#124;   </pre> | <pre lang="typescript">988 &#124;   &#10;989 &#124;               if (!this.joined) {&#10;990 &#124;                   this.joined = true;&#10;991 &#124; +                 clearTimeout(this.&#95;resourceConstraintRetryTimeout);&#10;992 &#124; +                 this.&#95;resourceConstraintRetryTimeout = undefined;&#10;993 &#124; +                 this.&#95;resourceConstraintRetries = 0;&#10;994 &#124;                   const now = this.connectionTimes&#91;'muc.joined'&#93;&#10;995 &#124;                       = window.performance.now();&#10;996 &#124;   </pre> |

> **Why this change was made:** Cleared any active retry timeout and reset the resource constraint retry counter upon successfully joining the chat room to ensure a clean state for future errors.

#### Hunk 3 of 4 (`@@ -2013,6 +2018,34 @@`) — `export default class ChatRoom extends Listenable {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">2013 &#124;               // there is nothing to retry and no credentials that would help.&#10;2014 &#124;               logger.warn('Room time limit reached', pres);&#10;2015 &#124;               this.eventEmitter.emit(XMPPEvents.ROOM&#95;TIME&#95;LIMIT&#95;ERROR);&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;2016 &#124;           } else if (exists(pres, '&#58;scope&gt;error&gt;service-unavailable')) {&#10;2017 &#124;               logger.warn('Maximum users limit for the room has been reached',&#10;2018 &#124;                   pres);</pre> | <pre lang="typescript">2018 &#124;               // there is nothing to retry and no credentials that would help.&#10;2019 &#124;               logger.warn('Room time limit reached', pres);&#10;2020 &#124;               this.eventEmitter.emit(XMPPEvents.ROOM&#95;TIME&#95;LIMIT&#95;ERROR);&#10;2021 &#124; +         } else if (exists(pres,&#10;2022 &#124; +             '&#58;scope&gt;error&#91;type="wait"&#93;&gt;resource-constraint&#91;&#42;&#124;xmlns="urn&#58;ietf&#58;params&#58;xml&#58;ns&#58;xmpp-stanzas"&#93;')) {&#10;2023 &#124; +             // The server temporarily rejected the join (e.g. mod&#95;muc&#95;rate&#95;limit join queue is full).&#10;2024 &#124; +             // Retry with backoff before surfacing a connection error.&#10;2025 &#124; +             if (!this.&#95;resourceConstraintRetries) {&#10;2026 &#124; +                 this.&#95;resourceConstraintRetries = 0;&#10;2027 &#124; +             }&#10;2028 &#124; +             this.&#95;resourceConstraintRetries++;&#10;2029 &#124; + &#10;2030 &#124; +             if (this.&#95;resourceConstraintRetries &lt;= 8) {&#10;2031 &#124; +                 const retryDelay = getJitterDelay(&#10;2032 &#124; +                     /&#42; retry &#42;/ this.&#95;resourceConstraintRetries,&#10;2033 &#124; +                     /&#42; minDelay &#42;/ 500,&#10;2034 &#124; +                     /&#42; base &#42;/ 2,&#10;2035 &#124; +                     /&#42; maxDelay &#42;/ 30000);&#10;2036 &#124; + &#10;2037 &#124; +                 logger.warn(&#96;Join rejected with wait/resource-constraint, retrying in ${retryDelay}ms&#96;, pres);&#10;2038 &#124; +                 clearTimeout(this.&#95;resourceConstraintRetryTimeout);&#10;2039 &#124; +                 this.&#95;resourceConstraintRetryTimeout = setTimeout(() =&gt; {&#10;2040 &#124; +                     this.&#95;resourceConstraintRetryTimeout = undefined;&#10;2041 &#124; +                     this.join(this.password, this.replaceParticipant);&#10;2042 &#124; +                 }, retryDelay);&#10;2043 &#124; + &#10;2044 &#124; +                 return;&#10;2045 &#124; +             }&#10;2046 &#124; + &#10;2047 &#124; +             logger.warn('Join rejected with wait/resource-constraint after max retries', pres);&#10;2048 &#124; +             this.eventEmitter.emit(XMPPEvents.ROOM&#95;CONNECT&#95;ERROR);&#10;2049 &#124;           } else if (exists(pres, '&#58;scope&gt;error&gt;service-unavailable')) {&#10;2050 &#124;               logger.warn('Maximum users limit for the room has been reached',&#10;2051 &#124;                   pres);</pre> |

> **Why this change was made:** Implemented a check for XMPP wait error stanzas containing resource-constraint elements, triggering up to 8 exponential backoff retries via `getJitterDelay` before finally emitting a `ROOM_CONNECT_ERROR` event to avoid premature failures.

#### Hunk 4 of 4 (`@@ -2775,6 +2808,9 @@`) — `export default class ChatRoom extends Listenable {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">2775 &#124;        &#42; rejected.&#10;2776 &#124;        &#42;/&#10;2777 &#124;       public leave(reason?&#58; string)&#58; Promise&lt;any&gt; {&#10;&#32;&#10;&#32;&#10;&#32;&#10;2778 &#124;           this.avModeration.dispose();&#10;2779 &#124;           this.breakoutRooms.dispose();&#10;2780 &#124;           this.fileSharing.dispose();</pre> | <pre lang="typescript">2808 &#124;        &#42; rejected.&#10;2809 &#124;        &#42;/&#10;2810 &#124;       public leave(reason?&#58; string)&#58; Promise&lt;any&gt; {&#10;2811 &#124; +         clearTimeout(this.&#95;resourceConstraintRetryTimeout);&#10;2812 &#124; +         this.&#95;resourceConstraintRetryTimeout = undefined;&#10;2813 &#124; +         this.&#95;resourceConstraintRetries = 0;&#10;2814 &#124;           this.avModeration.dispose();&#10;2815 &#124;           this.breakoutRooms.dispose();&#10;2816 &#124;           this.fileSharing.dispose();</pre> |

> **Why this change was made:** Cleared any pending resource constraint retry timeouts and reset the retry counter when leaving the room to prevent dangling asynchronous join attempts after disconnection.

<details>
<summary>View Red/Green Color Diff for <code>modules/xmpp/ChatRoom.ts</code></summary>

```diff
diff --git a/modules/xmpp/ChatRoom.ts b/modules/xmpp/ChatRoom.ts
index b54d4a95ca..ac8f4167b9 100644
--- a/modules/xmpp/ChatRoom.ts
+++ b/modules/xmpp/ChatRoom.ts
@@ -374,6 +374,8 @@ export default class ChatRoom extends Listenable {
     private focusFeatures?: Set<string>;
     private subject?: string;
     private _roomCreationRetries?: number;
+    private _resourceConstraintRetries?: number;
+    private _resourceConstraintRetryTimeout?: ReturnType<typeof setTimeout>;
     private cachedShortTermCredentials?: Record<string, string>;
     public xmpp: XMPP;
     public connection: XmppConnection;
@@ -986,6 +988,9 @@ export default class ChatRoom extends Listenable {
 
             if (!this.joined) {
                 this.joined = true;
+                clearTimeout(this._resourceConstraintRetryTimeout);
+                this._resourceConstraintRetryTimeout = undefined;
+                this._resourceConstraintRetries = 0;
                 const now = this.connectionTimes['muc.joined']
                     = window.performance.now();
 
@@ -2013,6 +2018,34 @@ export default class ChatRoom extends Listenable {
             // there is nothing to retry and no credentials that would help.
             logger.warn('Room time limit reached', pres);
             this.eventEmitter.emit(XMPPEvents.ROOM_TIME_LIMIT_ERROR);
+        } else if (exists(pres,
+            ':scope>error[type="wait"]>resource-constraint[*|xmlns="urn:ietf:params:xml:ns:xmpp-stanzas"]')) {
+            // The server temporarily rejected the join (e.g. mod_muc_rate_limit join queue is full).
+            // Retry with backoff before surfacing a connection error.
+            if (!this._resourceConstraintRetries) {
+                this._resourceConstraintRetries = 0;
+            }
+            this._resourceConstraintRetries++;
+
+            if (this._resourceConstraintRetries <= 8) {
+                const retryDelay = getJitterDelay(
+                    /* retry */ this._resourceConstraintRetries,
+                    /* minDelay */ 500,
+                    /* base */ 2,
+                    /* maxDelay */ 30000);
+
+                logger.warn(`Join rejected with wait/resource-constraint, retrying in ${retryDelay}ms`, pres);
+                clearTimeout(this._resourceConstraintRetryTimeout);
+                this._resourceConstraintRetryTimeout = setTimeout(() => {
+                    this._resourceConstraintRetryTimeout = undefined;
+                    this.join(this.password, this.replaceParticipant);
+                }, retryDelay);
+
+                return;
+            }
+
+            logger.warn('Join rejected with wait/resource-constraint after max retries', pres);
+            this.eventEmitter.emit(XMPPEvents.ROOM_CONNECT_ERROR);
         } else if (exists(pres, ':scope>error>service-unavailable')) {
             logger.warn('Maximum users limit for the room has been reached',
                 pres);
@@ -2775,6 +2808,9 @@ export default class ChatRoom extends Listenable {
      * rejected.
      */
     public leave(reason?: string): Promise<any> {
+        clearTimeout(this._resourceConstraintRetryTimeout);
+        this._resourceConstraintRetryTimeout = undefined;
+        this._resourceConstraintRetries = 0;
         this.avModeration.dispose();
         this.breakoutRooms.dispose();
         this.fileSharing.dispose();
```

</details>

## Verbatim Discussion Thread

**[PR Comment] @damencho:** *(2026-12-23T18:25:49Z)*

Thanks, the logic looks good. The backoff is too short for this case, though. I pointed to the room creation retry as an example, but its limits do not fit here: three attempts with base 1.5 end within about 7 seconds. The server accepts 3 joins per second by default, so only about 20 places in the queue open in that time, and when more clients than that are refused, most of them still get the connection error.

Could you use more attempts and a larger base, with a cap on the delay? For example 8 attempts, base 2, and at most 30 seconds between attempts. Please update the test for the new limits too.


---

**[PR Comment] @YugSurana:** *(2026-12-23T19:10:07Z)*

Thanks for the review! I've pushed an update with the new backoff limits:

- Added an optional `maxDelay` parameter to `getJitterDelay` in `modules/util/Retry.ts` so the upper bound is capped before applying jitter (preserving uniform spread across `[500ms, 30s]` on later retries).
- Updated `ChatRoom.onPresenceError` to retry up to **8 attempts** with **base `2`** and a **30-second** cap (`maxDelay = 30000`).
- Updated `modules/xmpp/ChatRoom.spec.ts` to verify all 8 retries fire within the 30s cap and emit `ROOM_CONNECT_ERROR` on the 9th failure.

---

**[Review - APPROVED] @damencho:** *(2026-12-23T19:13:37Z)*

Thanks, the new limits look good. One small thing before the merge: the description still says "up to 3 times" and "3 backoff retries", please update it to 8.

---

**[PR Comment] @damencho:** *(2026-12-23T19:14:06Z)*

ok to test
