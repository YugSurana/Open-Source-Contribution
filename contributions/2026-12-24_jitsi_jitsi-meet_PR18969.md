# [jitsi/jitsi-meet] PR #18969: fix(prosody): return resource-constraint error when join rate queue is full

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18969 — fix(prosody): return resource-constraint error when join rate queue is full](https://github.com/jitsi/jitsi-meet/pull/18969) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-24T00:10:28Z` |
| **Branches** | `fix/prosody-rate-limit-full-queue-return-nil` → `master` |
| **Diff Stats** | `+198` / `-6` across `2` file(s) |
| **Linked Issue(s)** | _None linked_ |

## AI Summary

- **The Problem (Issue):** The Prosody MUC rate limit plugin inconsistently handled full join queues, allowing throttled joins to either bypass the queue entirely or continue without completing remaining pre-join checks. Consequently, when the join queue reached its capacity limit, users could still join instead of being properly blocked by the server.
- **The Solution (PR):** Both full-queue branches in the `muc-occupant-pre-join` hook were updated to respond with an XMPP `resource-constraint` error and halt processing when the queue is full. Additionally, new Busted unit tests were added to verify correct error responses and queuing behavior under various rate-limit and timer conditions.

## Code Changes

### `resources/prosody-plugins/mod_muc_rate_limit.lua`

#### Hunk 1 of 3 (`@@ -113,7 +113,7 @@`) — `end`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="lua">113 &#124;   -- that will run every second processing the events passing them to the room handling function handle&#95;normal&#95;presence&#10;114 &#124;   -- from where those arrived, this way we keep a maximum rate of joining&#10;115 &#124;   module&#58;hook("muc-occupant-pre-join", function (event)&#10;116 &#124; -     local room, stanza = event.room, event.stanza;&#10;117 &#124;   &#10;118 &#124;       -- skipping events we had produced and clear our flag&#10;119 &#124;       if stanza.delayed&#95;join&#95;skip == true then</pre> | <pre lang="lua">113 &#124;   -- that will run every second processing the events passing them to the room handling function handle&#95;normal&#95;presence&#10;114 &#124;   -- from where those arrived, this way we keep a maximum rate of joining&#10;115 &#124;   module&#58;hook("muc-occupant-pre-join", function (event)&#10;116 &#124; +     local origin, room, stanza = event.origin, event.room, event.stanza;&#10;117 &#124;   &#10;118 &#124;       -- skipping events we had produced and clear our flag&#10;119 &#124;       if stanza.delayed&#95;join&#95;skip == true then</pre> |

> **Why this change was made:** Extracted the event origin alongside the room and stanza variables from the event table to enable sending direct error stanzas back to the client. This provides the necessary reference to reply to the specific connection when rejecting a join due to capacity limits.

#### Hunk 2 of 3 (`@@ -135,8 +135,8 @@`) — `module:hook("muc-occupant-pre-join", function (event)`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="lua">135 &#124;           end&#10;136 &#124;   &#10;137 &#124;           if not add&#95;item&#95;to&#95;queue(room.join&#95;rate&#95;presence&#95;queue, event, room, stanza.attr.from, true) then&#10;138 &#124; -             -- let's not stop processing the event&#10;139 &#124; -             return nil;&#10;140 &#124;           end&#10;141 &#124;   &#10;142 &#124;           if not room.join&#95;rate&#95;queue&#95;timer then</pre> | <pre lang="lua">135 &#124;           end&#10;136 &#124;   &#10;137 &#124;           if not add&#95;item&#95;to&#95;queue(room.join&#95;rate&#95;presence&#95;queue, event, room, stanza.attr.from, true) then&#10;138 &#124; +             origin.send(st.error&#95;reply(stanza, 'wait', 'resource-constraint', 'Join queue is full'));&#10;139 &#124; +             return true;&#10;140 &#124;           end&#10;141 &#124;   &#10;142 &#124;           if not room.join&#95;rate&#95;queue&#95;timer then</pre> |

> **Why this change was made:** Replaced the previous fallback of returning nil when the throttle-based queue addition fails with a definitive XMPP resource-constraint error response. Returning true immediately halts further hook processing and prevents the overloaded join from bypassing the rate limit queue.

#### Hunk 3 of 3 (`@@ -182,10 +182,11 @@`) — `module:hook("muc-occupant-pre-join", function (event)`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="lua">182 &#124;   &#10;183 &#124;       if room.join&#95;rate&#95;queue&#95;timer then&#10;184 &#124;           -- there is timer so we need to order the presences, put it in the queue&#10;&#32;&#10;&#32;&#10;&#32;&#10;185 &#124;   &#10;186 &#124; -         -- if add fails as queue is full we return false and the event will continue processing, we risk re-order&#10;187 &#124; -         -- but not losing it&#10;188 &#124; -         return add&#95;item&#95;to&#95;queue(room.join&#95;rate&#95;presence&#95;queue, event, room, stanza.attr.from, true);&#10;189 &#124;       end&#10;190 &#124;   &#10;191 &#124;   end, 9); -- as we will rate limit joins we need to be the first to execute</pre> | <pre lang="lua">182 &#124;   &#10;183 &#124;       if room.join&#95;rate&#95;queue&#95;timer then&#10;184 &#124;           -- there is timer so we need to order the presences, put it in the queue&#10;185 &#124; +         if not add&#95;item&#95;to&#95;queue(room.join&#95;rate&#95;presence&#95;queue, event, room, stanza.attr.from, true) then&#10;186 &#124; +             origin.send(st.error&#95;reply(stanza, 'wait', 'resource-constraint', 'Join queue is full'));&#10;187 &#124; +         end&#10;188 &#124;   &#10;189 &#124; +         return true;&#10;&#32;&#10;&#32;&#10;190 &#124;       end&#10;191 &#124;   &#10;192 &#124;   end, 9); -- as we will rate limit joins we need to be the first to execute</pre> |

> **Why this change was made:** Updated the active timer branch to safely check queue insertion results and uniformly reply with a resource-constraint error if the queue is full. Returning true consistently stops subsequent hook execution, avoiding potential presence re-ordering or unthrottled joins under heavy load.

<details>
<summary>View Red/Green Color Diff for <code>resources/prosody-plugins/mod_muc_rate_limit.lua</code></summary>

```diff
diff --git a/resources/prosody-plugins/mod_muc_rate_limit.lua b/resources/prosody-plugins/mod_muc_rate_limit.lua
index 714458a61c69..21de5e525229 100644
--- a/resources/prosody-plugins/mod_muc_rate_limit.lua
+++ b/resources/prosody-plugins/mod_muc_rate_limit.lua
@@ -113,7 +113,7 @@ end
 -- that will run every second processing the events passing them to the room handling function handle_normal_presence
 -- from where those arrived, this way we keep a maximum rate of joining
 module:hook("muc-occupant-pre-join", function (event)
-    local room, stanza = event.room, event.stanza;
+    local origin, room, stanza = event.origin, event.room, event.stanza;
 
     -- skipping events we had produced and clear our flag
     if stanza.delayed_join_skip == true then
@@ -135,8 +135,8 @@ module:hook("muc-occupant-pre-join", function (event)
         end
 
         if not add_item_to_queue(room.join_rate_presence_queue, event, room, stanza.attr.from, true) then
-            -- let's not stop processing the event
-            return nil;
+            origin.send(st.error_reply(stanza, 'wait', 'resource-constraint', 'Join queue is full'));
+            return true;
         end
 
         if not room.join_rate_queue_timer then
@@ -182,10 +182,11 @@ module:hook("muc-occupant-pre-join", function (event)
 
     if room.join_rate_queue_timer then
         -- there is timer so we need to order the presences, put it in the queue
+        if not add_item_to_queue(room.join_rate_presence_queue, event, room, stanza.attr.from, true) then
+            origin.send(st.error_reply(stanza, 'wait', 'resource-constraint', 'Join queue is full'));
+        end
 
-        -- if add fails as queue is full we return false and the event will continue processing, we risk re-order
-        -- but not losing it
-        return add_item_to_queue(room.join_rate_presence_queue, event, room, stanza.attr.from, true);
+        return true;
     end
 
 end, 9); -- as we will rate limit joins we need to be the first to execute
```

</details>

### `tests/prosody/lua/mod_muc_rate_limit_spec.lua` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,191 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="lua">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="lua">  1 &#124; + -- Unit tests for mod&#95;muc&#95;rate&#95;limit.lua&#10;  2 &#124; + -- Run with busted from resources/prosody-plugins/&#58;&#10;  3 &#124; + --   busted ../../tests/prosody/lua/mod&#95;muc&#95;rate&#95;limit&#95;spec.lua&#10;  4 &#124; + --&#10;  5 &#124; + -- Stubs Prosody dependencies so no Prosody installation is needed.&#10;  6 &#124; + &#10;  7 &#124; + local function new&#95;queue(max&#95;size)&#10;  8 &#124; +     local items = {};&#10;  9 &#124; +     local head = 1;&#10; 10 &#124; +     local tail = 0;&#10; 11 &#124; + &#10; 12 &#124; +     return {&#10; 13 &#124; +         push = function (&#95;, item)&#10; 14 &#124; +             if (tail - head + 1) &gt;= max&#95;size then&#10; 15 &#124; +                 return false;&#10; 16 &#124; +             end&#10; 17 &#124; +             tail = tail + 1;&#10; 18 &#124; +             items&#91;tail&#93; = item;&#10; 19 &#124; +             return true;&#10; 20 &#124; +         end;&#10; 21 &#124; +         pop = function ()&#10; 22 &#124; +             if head &gt; tail then&#10; 23 &#124; +                 return nil;&#10; 24 &#124; +             end&#10; 25 &#124; +             local item = items&#91;head&#93;;&#10; 26 &#124; +             items&#91;head&#93; = nil;&#10; 27 &#124; +             head = head + 1;&#10; 28 &#124; +             return item;&#10; 29 &#124; +         end;&#10; 30 &#124; +         count = function ()&#10; 31 &#124; +             return tail - head + 1;&#10; 32 &#124; +         end;&#10; 33 &#124; +     };&#10; 34 &#124; + end&#10; 35 &#124; + &#10; 36 &#124; + local function new&#95;throttle(max)&#10; 37 &#124; +     local balance = max;&#10; 38 &#124; + &#10; 39 &#124; +     return {&#10; 40 &#124; +         poll = function (&#95;, amount)&#10; 41 &#124; +             if balance &gt;= amount then&#10; 42 &#124; +                 balance = balance - amount;&#10; 43 &#124; +                 return true;&#10; 44 &#124; +             end&#10; 45 &#124; +             return false;&#10; 46 &#124; +         end;&#10; 47 &#124; +         refill = function (&#95;, amount)&#10; 48 &#124; +             balance = amount;&#10; 49 &#124; +         end;&#10; 50 &#124; +     };&#10; 51 &#124; + end&#10; 52 &#124; + &#10; 53 &#124; + local function load&#95;module(queue&#95;max&#95;size)&#10; 54 &#124; +     local hooks = {};&#10; 55 &#124; +     local full&#95;queue&#95;hits = 0;&#10; 56 &#124; + &#10; 57 &#124; +     package.loaded&#91;'util.queue'&#93; = {&#10; 58 &#124; +         new = function (size)&#10; 59 &#124; +             return new&#95;queue(queue&#95;max&#95;size or size);&#10; 60 &#124; +         end;&#10; 61 &#124; +     };&#10; 62 &#124; +     package.loaded&#91;'util.throttle'&#93; = {&#10; 63 &#124; +         create = function (rate)&#10; 64 &#124; +             return new&#95;throttle(rate);&#10; 65 &#124; +         end;&#10; 66 &#124; +     };&#10; 67 &#124; +     package.loaded&#91;'util.timer'&#93; = {&#10; 68 &#124; +         add&#95;task = function () end;&#10; 69 &#124; +     };&#10; 70 &#124; +     package.loaded&#91;'util.stanza'&#93; = {&#10; 71 &#124; +         error&#95;reply = function (stanza, err&#95;type, err&#95;condition, text)&#10; 72 &#124; +             return {&#10; 73 &#124; +                 condition = err&#95;condition;&#10; 74 &#124; +                 original = stanza;&#10; 75 &#124; +                 text = text;&#10; 76 &#124; +                 type = err&#95;type;&#10; 77 &#124; +             };&#10; 78 &#124; +         end;&#10; 79 &#124; +     };&#10; 80 &#124; +     package.loaded&#91;'core.statsmanager'&#93; = {&#10; 81 &#124; +         measure = function (&#95;, name)&#10; 82 &#124; +             return function ()&#10; 83 &#124; +                 if name&#58;find('full&#95;queue', 1, true) then&#10; 84 &#124; +                     full&#95;queue&#95;hits = full&#95;queue&#95;hits + 1;&#10; 85 &#124; +                 end&#10; 86 &#124; +             end;&#10; 87 &#124; +         end;&#10; 88 &#124; +     };&#10; 89 &#124; + &#10; 90 &#124; +     &#95;G.module = {&#10; 91 &#124; +         name = 'muc&#95;rate&#95;limit';&#10; 92 &#124; +         log = function () end;&#10; 93 &#124; +         get&#95;option&#95;number = function (&#95;, name, default)&#10; 94 &#124; +             if name == 'muc&#95;rate&#95;joins' then&#10; 95 &#124; +                 return 1;&#10; 96 &#124; +             end&#10; 97 &#124; +             return default;&#10; 98 &#124; +         end;&#10; 99 &#124; +         hook = function (&#95;, event&#95;name, handler)&#10;100 &#124; +             hooks&#91;event&#95;name&#93; = handler;&#10;101 &#124; +         end;&#10;102 &#124; +     };&#10;103 &#124; + &#10;104 &#124; +     dofile('mod&#95;muc&#95;rate&#95;limit.lua');&#10;105 &#124; + &#10;106 &#124; +     return {&#10;107 &#124; +         get&#95;full&#95;queue&#95;hits = function ()&#10;108 &#124; +             return full&#95;queue&#95;hits;&#10;109 &#124; +         end;&#10;110 &#124; +         pre&#95;join = hooks&#91;'muc-occupant-pre-join'&#93;;&#10;111 &#124; +     };&#10;112 &#124; + end&#10;113 &#124; + &#10;114 &#124; + local function make&#95;event(room, from)&#10;115 &#124; +     local sent = {};&#10;116 &#124; +     local origin = {&#10;117 &#124; +         conn = {};&#10;118 &#124; +         send = function (stanza)&#10;119 &#124; +             table.insert(sent, stanza);&#10;120 &#124; +         end;&#10;121 &#124; +     };&#10;122 &#124; +     local stanza = {&#10;123 &#124; +         attr = { from = from };&#10;124 &#124; +     };&#10;125 &#124; + &#10;126 &#124; +     return {&#10;127 &#124; +         origin = origin;&#10;128 &#124; +         room = room;&#10;129 &#124; +         stanza = stanza;&#10;130 &#124; +     }, sent;&#10;131 &#124; + end&#10;132 &#124; + &#10;133 &#124; + describe('mod&#95;muc&#95;rate&#95;limit', function ()&#10;134 &#124; +     it('replies with resource-constraint error when throttle is exhausted and join queue is full', function ()&#10;135 &#124; +         local env = load&#95;module(1);&#10;136 &#124; +         local room = { jid = 'test&#64;conference.localhost' };&#10;137 &#124; + &#10;138 &#124; +         -- 1st join consumes the single throttle token and proceeds normally.&#10;139 &#124; +         local ev1, sent1 = make&#95;event(room, 'u1&#64;localhost/1');&#10;140 &#124; +         assert.is&#95;nil(env.pre&#95;join(ev1));&#10;141 &#124; +         assert.equal(0, #sent1);&#10;142 &#124; + &#10;143 &#124; +         -- 2nd join exceeds throttle and fills the 1-slot queue.&#10;144 &#124; +         local ev2, sent2 = make&#95;event(room, 'u2&#64;localhost/1');&#10;145 &#124; +         assert.is&#95;true(env.pre&#95;join(ev2));&#10;146 &#124; +         assert.equal(0, #sent2);&#10;147 &#124; + &#10;148 &#124; +         -- 3rd join hits a full queue while throttle is still exhausted.&#10;149 &#124; +         local ev3, sent3 = make&#95;event(room, 'u3&#64;localhost/1');&#10;150 &#124; +         assert.is&#95;true(env.pre&#95;join(ev3));&#10;151 &#124; +         assert.equal(1, #sent3);&#10;152 &#124; +         assert.equal('wait', sent3&#91;1&#93;.type);&#10;153 &#124; +         assert.equal('resource-constraint', sent3&#91;1&#93;.condition);&#10;154 &#124; +         assert.equal(1, env.get&#95;full&#95;queue&#95;hits());&#10;155 &#124; +     end);&#10;156 &#124; + &#10;157 &#124; +     it('replies with resource-constraint error when timer is active and join queue is full', function ()&#10;158 &#124; +         local env = load&#95;module(1);&#10;159 &#124; +         local room = { jid = 'test&#64;conference.localhost' };&#10;160 &#124; + &#10;161 &#124; +         -- 1st join consumes throttle; 2nd join fills the 1-slot queue and starts timer.&#10;162 &#124; +         assert.is&#95;nil(env.pre&#95;join(make&#95;event(room, 'u1&#64;localhost/1')));&#10;163 &#124; +         assert.is&#95;true(env.pre&#95;join(make&#95;event(room, 'u2&#64;localhost/1')));&#10;164 &#124; +         assert.is&#95;true(room.join&#95;rate&#95;queue&#95;timer);&#10;165 &#124; + &#10;166 &#124; +         -- Refill throttle so the 3rd join enters the &#96;if room.join&#95;rate&#95;queue&#95;timer&#96; branch.&#10;167 &#124; +         room.join&#95;rate&#95;throttle&#58;refill(1);&#10;168 &#124; + &#10;169 &#124; +         local ev3, sent3 = make&#95;event(room, 'u3&#64;localhost/1');&#10;170 &#124; +         assert.is&#95;true(env.pre&#95;join(ev3));&#10;171 &#124; +         assert.equal(1, #sent3);&#10;172 &#124; +         assert.equal('wait', sent3&#91;1&#93;.type);&#10;173 &#124; +         assert.equal('resource-constraint', sent3&#91;1&#93;.condition);&#10;174 &#124; +         assert.equal(1, env.get&#95;full&#95;queue&#95;hits());&#10;175 &#124; +     end);&#10;176 &#124; + &#10;177 &#124; +     it('queues join without error when timer is active and queue has space', function ()&#10;178 &#124; +         local env = load&#95;module(2);&#10;179 &#124; +         local room = { jid = 'test&#64;conference.localhost' };&#10;180 &#124; + &#10;181 &#124; +         assert.is&#95;nil(env.pre&#95;join(make&#95;event(room, 'u1&#64;localhost/1')));&#10;182 &#124; +         assert.is&#95;true(env.pre&#95;join(make&#95;event(room, 'u2&#64;localhost/1')));&#10;183 &#124; + &#10;184 &#124; +         room.join&#95;rate&#95;throttle&#58;refill(1);&#10;185 &#124; + &#10;186 &#124; +         local ev3, sent3 = make&#95;event(room, 'u3&#64;localhost/1');&#10;187 &#124; +         assert.is&#95;true(env.pre&#95;join(ev3));&#10;188 &#124; +         assert.equal(0, #sent3);&#10;189 &#124; +         assert.equal(2, room.join&#95;rate&#95;presence&#95;queue&#58;count());&#10;190 &#124; +     end);&#10;191 &#124; + end);</pre> |

> **Why this change was made:** This hunk introduces a complete test suite using the Busted framework to validate the behavior of the `mod_muc_rate_limit.lua` Prosody plugin without requiring a live Prosody environment. It mocks necessary Prosody utility packages such as `util.queue`, `util.throttle`, `util.timer`, and `util.stanza`, as well as environment globals like `module`. The tests specifically verify that when a room's join rate queue reaches its maximum capacity—either via exhausted throttling or an active drain timer—occupant pre-join attempts correctly trigger a `resource-constraint` error reply and increment the full queue metric.

<details>
<summary>View Red/Green Color Diff for <code>tests/prosody/lua/mod_muc_rate_limit_spec.lua</code></summary>

```diff
diff --git a/tests/prosody/lua/mod_muc_rate_limit_spec.lua b/tests/prosody/lua/mod_muc_rate_limit_spec.lua
new file mode 100644
index 000000000000..052ff56aa099
--- /dev/null
+++ b/tests/prosody/lua/mod_muc_rate_limit_spec.lua
@@ -0,0 +1,191 @@
+-- Unit tests for mod_muc_rate_limit.lua
+-- Run with busted from resources/prosody-plugins/:
+--   busted ../../tests/prosody/lua/mod_muc_rate_limit_spec.lua
+--
+-- Stubs Prosody dependencies so no Prosody installation is needed.
+
+local function new_queue(max_size)
+    local items = {};
+    local head = 1;
+    local tail = 0;
+
+    return {
+        push = function (_, item)
+            if (tail - head + 1) >= max_size then
+                return false;
+            end
+            tail = tail + 1;
+            items[tail] = item;
+            return true;
+        end;
+        pop = function ()
+            if head > tail then
+                return nil;
+            end
+            local item = items[head];
+            items[head] = nil;
+            head = head + 1;
+            return item;
+        end;
+        count = function ()
+            return tail - head + 1;
+        end;
+    };
+end
+
+local function new_throttle(max)
+    local balance = max;
+
+    return {
+        poll = function (_, amount)
+            if balance >= amount then
+                balance = balance - amount;
+                return true;
+            end
+            return false;
+        end;
+        refill = function (_, amount)
+            balance = amount;
+        end;
+    };
+end
+
+local function load_module(queue_max_size)
+    local hooks = {};
+    local full_queue_hits = 0;
+
+    package.loaded['util.queue'] = {
+        new = function (size)
+            return new_queue(queue_max_size or size);
+        end;
+    };
+    package.loaded['util.throttle'] = {
+        create = function (rate)
+            return new_throttle(rate);
+        end;
+    };
+    package.loaded['util.timer'] = {
+        add_task = function () end;
+    };
+    package.loaded['util.stanza'] = {
+        error_reply = function (stanza, err_type, err_condition, text)
+            return {
+                condition = err_condition;
+                original = stanza;
+                text = text;
+                type = err_type;
+            };
+        end;
+    };
+    package.loaded['core.statsmanager'] = {
+        measure = function (_, name)
+            return function ()
+                if name:find('full_queue', 1, true) then
+                    full_queue_hits = full_queue_hits + 1;
+                end
+            end;
+        end;
+    };
+
+    _G.module = {
+        name = 'muc_rate_limit';
+        log = function () end;
+        get_option_number = function (_, name, default)
+            if name == 'muc_rate_joins' then
+                return 1;
+            end
+            return default;
+        end;
+        hook = function (_, event_name, handler)
+            hooks[event_name] = handler;
+        end;
+    };
+
+    dofile('mod_muc_rate_limit.lua');
+
+    return {
+        get_full_queue_hits = function ()
+            return full_queue_hits;
+        end;
+        pre_join = hooks['muc-occupant-pre-join'];
+    };
+end
+
+local function make_event(room, from)
+    local sent = {};
+    local origin = {
+        conn = {};
+        send = function (stanza)
+            table.insert(sent, stanza);
+        end;
+    };
+    local stanza = {
+        attr = { from = from };
+    };
+
+    return {
+        origin = origin;
+        room = room;
+        stanza = stanza;
+    }, sent;
+end
+
+describe('mod_muc_rate_limit', function ()
+    it('replies with resource-constraint error when throttle is exhausted and join queue is full', function ()
+        local env = load_module(1);
+        local room = { jid = 'test@conference.localhost' };
+
+        -- 1st join consumes the single throttle token and proceeds normally.
+        local ev1, sent1 = make_event(room, 'u1@localhost/1');
+        assert.is_nil(env.pre_join(ev1));
+        assert.equal(0, #sent1);
+
+        -- 2nd join exceeds throttle and fills the 1-slot queue.
+        local ev2, sent2 = make_event(room, 'u2@localhost/1');
+        assert.is_true(env.pre_join(ev2));
+        assert.equal(0, #sent2);
+
+        -- 3rd join hits a full queue while throttle is still exhausted.
+        local ev3, sent3 = make_event(room, 'u3@localhost/1');
+        assert.is_true(env.pre_join(ev3));
+        assert.equal(1, #sent3);
+        assert.equal('wait', sent3[1].type);
+        assert.equal('resource-constraint', sent3[1].condition);
+        assert.equal(1, env.get_full_queue_hits());
+    end);
+
+    it('replies with resource-constraint error when timer is active and join queue is full', function ()
+        local env = load_module(1);
+        local room = { jid = 'test@conference.localhost' };
+
+        -- 1st join consumes throttle; 2nd join fills the 1-slot queue and starts timer.
+        assert.is_nil(env.pre_join(make_event(room, 'u1@localhost/1')));
+        assert.is_true(env.pre_join(make_event(room, 'u2@localhost/1')));
+        assert.is_true(room.join_rate_queue_timer);
+
+        -- Refill throttle so the 3rd join enters the `if room.join_rate_queue_timer` branch.
+        room.join_rate_throttle:refill(1);
+
+        local ev3, sent3 = make_event(room, 'u3@localhost/1');
+        assert.is_true(env.pre_join(ev3));
+        assert.equal(1, #sent3);
+        assert.equal('wait', sent3[1].type);
+        assert.equal('resource-constraint', sent3[1].condition);
+        assert.equal(1, env.get_full_queue_hits());
+    end);
+
+    it('queues join without error when timer is active and queue has space', function ()
+        local env = load_module(2);
+        local room = { jid = 'test@conference.localhost' };
+
+        assert.is_nil(env.pre_join(make_event(room, 'u1@localhost/1')));
+        assert.is_true(env.pre_join(make_event(room, 'u2@localhost/1')));
+
+        room.join_rate_throttle:refill(1);
+
+        local ev3, sent3 = make_event(room, 'u3@localhost/1');
+        assert.is_true(env.pre_join(ev3));
+        assert.equal(0, #sent3);
+        assert.equal(2, room.join_rate_presence_queue:count());
+    end);
+end);
```

</details>

## Verbatim Discussion Thread

**[PR Comment] @damencho:** *(2026-12-22T22:00:41Z)*

The change looks good. Could you correct the description? Returning `false` does not drop the join. `fire_event` stops at the first non-nil result, so the remaining `muc-occupant-pre-join` handlers are skipped, but `muc.lib.lua` only stops on a truthy value, so the join continues without those checks. Returning `true` with an error reply is the right fix. Please describe it that way, so the reason is clear in the history.


---

**[PR Comment] @damencho:** *(2026-12-22T22:01:40Z)*

With this change the client should retry the join with a backoff when it gets this error. At the moment lib-jitsi-meet does not handle `resource-constraint` with type `wait`: `onPresenceError` in `modules/xmpp/ChatRoom.ts` falls through to `ROOM_CONNECT_ERROR`, and the user sees a generic connection error. The same function already retries the join with `getJitterDelay` when room creation is restricted, so that can be used as an example.

Will you add that as a follow-up PR in lib-jitsi-meet?


---

**[PR Comment] @YugSurana:** *(2026-12-23T18:22:03Z)*

@damencho I've opened the follow-up PR in `lib-jitsi-meet` here: https://github.com/jitsi/lib-jitsi-meet/pull/3225

It handles `type="wait"` / `resource-constraint` in `ChatRoom.onPresenceError` by retrying `join()` up to 3 times with `getJitterDelay` backoff (clearing the timer on join/`leave`), along with Jasmine unit tests in `ChatRoom.spec.ts`.

---

**[PR Comment] @damencho:** *(2026-12-23T18:27:26Z)*

@YugSurana Thanks for the follow-up PR. One thing is still open here: could you please correct the description, as in my first comment above? It still says that returning `false` silently drops the join, but the join continues and the remaining `muc-occupant-pre-join` checks are skipped.


---

**[PR Comment] @YugSurana:** *(2026-12-23T19:11:58Z)*

Updated the PR description to accurately reflect that returning `false` lets the join continue while skipping the remaining `muc-occupant-pre-join` checks. Thanks!

---

**[Review - APPROVED] @damencho:** *(2026-12-23T19:13:36Z)*

Thanks for correcting the description. Looks good.

---

**[PR Comment] @damencho:** *(2026-12-23T19:14:48Z)*

ok to test
