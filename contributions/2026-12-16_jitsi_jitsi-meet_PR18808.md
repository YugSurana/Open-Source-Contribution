# [jitsi/jitsi-meet] PR #18808: fix(prosody): return 400 when room query param is missing or empty

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18808 — fix(prosody): return 400 when room query param is missing or empty](https://github.com/jitsi/jitsi-meet/pull/18808) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-16T22:11:14Z` |
| **Branches** | `fix/prosody-missing-room-param` → `master` |
| **Diff Stats** | `+54` / `-2` across `4` file(s) |
| **Linked Issue(s)** | _None linked_ |

## AI Summary

- **The Problem (Issue):** In the Prosody MUC plugins, room parameters evaluated via `urlencode(params.room) or ""` resulted in an empty string which is truthy in Lua. Consequently, `if not room_name` checks failed to trigger, allowing requests with missing or empty room query parameters to bypass `400 Bad Request` validation.
- **The Solution (PR):** Updated both `mod_muc_password_check.lua` and `mod_muc_kick_participant.lua` to explicitly check `if not room_name or room_name == ""`. Additionally, corresponding test suites were added to verify that a `400` status is correctly returned for omitted or empty room parameters.

## Code Changes

### `resources/prosody-plugins/mod_muc_kick_participant.lua`

#### Hunk 1 of 1 (`@@ -106,7 +106,7 @@`) — `local function validate_and_get_room(request)`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="lua">106 &#124;       local room&#95;name = urlencode(params.room) or "";&#10;107 &#124;       local subdomain = urlencode(params.prefix) or "";&#10;108 &#124;   &#10;109 &#124; -     if not room&#95;name then&#10;110 &#124;           module&#58;log("warn", "Missing room param for %s", room&#95;name);&#10;111 &#124;           return 400, nil;&#10;112 &#124;       end</pre> | <pre lang="lua">106 &#124;       local room&#95;name = urlencode(params.room) or "";&#10;107 &#124;       local subdomain = urlencode(params.prefix) or "";&#10;108 &#124;   &#10;109 &#124; +     if not room&#95;name or room&#95;name == "" then&#10;110 &#124;           module&#58;log("warn", "Missing room param for %s", room&#95;name);&#10;111 &#124;           return 400, nil;&#10;112 &#124;       end</pre> |

> **Why this change was made:** The `validate_and_get_room` helper function in `mod_muc_kick_participant.lua` was updated to explicitly check `if not room_name or room_name == ""` instead of relying solely on `if not room_name`. This adjustment was necessary because `urlencode(params.room) or ""` evaluates to an empty string when the query parameter is missing or blank, which is truthy in Lua and previously bypassed the `400 Bad Request` guard. Adding the explicit empty-string condition ensures that requests lacking a valid `room` parameter correctly terminate early with a 400 status code rather than proceeding to JID construction.

<details>
<summary>View Red/Green Color Diff for <code>resources/prosody-plugins/mod_muc_kick_participant.lua</code></summary>

```diff
diff --git a/resources/prosody-plugins/mod_muc_kick_participant.lua b/resources/prosody-plugins/mod_muc_kick_participant.lua
index 0638ce4c2b6b..6443e5d71fd7 100644
--- a/resources/prosody-plugins/mod_muc_kick_participant.lua
+++ b/resources/prosody-plugins/mod_muc_kick_participant.lua
@@ -106,7 +106,7 @@ local function validate_and_get_room(request)
     local room_name = urlencode(params.room) or "";
     local subdomain = urlencode(params.prefix) or "";
 
-    if not room_name then
+    if not room_name or room_name == "" then
         module:log("warn", "Missing room param for %s", room_name);
         return 400, nil;
     end
```

</details>

### `resources/prosody-plugins/mod_muc_password_check.lua`

#### Hunk 1 of 1 (`@@ -118,7 +118,7 @@`) — `local function validate_and_get_room(request)`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="lua">118 &#124;       local room&#95;name = urlencode(params.room) or "";&#10;119 &#124;       local subdomain = urlencode(params.prefix) or "";&#10;120 &#124;   &#10;121 &#124; -     if not room&#95;name then&#10;122 &#124;           module&#58;log("warn", "Missing room param for %s", room&#95;name);&#10;123 &#124;           return 400, nil;&#10;124 &#124;       end</pre> | <pre lang="lua">118 &#124;       local room&#95;name = urlencode(params.room) or "";&#10;119 &#124;       local subdomain = urlencode(params.prefix) or "";&#10;120 &#124;   &#10;121 &#124; +     if not room&#95;name or room&#95;name == "" then&#10;122 &#124;           module&#58;log("warn", "Missing room param for %s", room&#95;name);&#10;123 &#124;           return 400, nil;&#10;124 &#124;       end</pre> |

> **Why this change was made:** The conditional check in `validate_and_get_room` was updated to explicitly evaluate `room_name == ""` alongside `not room_name`. Because Lua treats empty strings as truthy values, the previous fallback of `urlencode(params.room) or ""` caused empty or omitted room parameters to bypass the validation guard. This change ensures that malformed requests lacking a valid room parameter are correctly intercepted and rejected with a `400 Bad Request` status.

<details>
<summary>View Red/Green Color Diff for <code>resources/prosody-plugins/mod_muc_password_check.lua</code></summary>

```diff
diff --git a/resources/prosody-plugins/mod_muc_password_check.lua b/resources/prosody-plugins/mod_muc_password_check.lua
index 618648e5946f..d8615ba5e182 100644
--- a/resources/prosody-plugins/mod_muc_password_check.lua
+++ b/resources/prosody-plugins/mod_muc_password_check.lua
@@ -118,7 +118,7 @@ local function validate_and_get_room(request)
     local room_name = urlencode(params.room) or "";
     local subdomain = urlencode(params.prefix) or "";
 
-    if not room_name then
+    if not room_name or room_name == "" then
         module:log("warn", "Missing room param for %s", room_name);
         return 400, nil;
     end
```

</details>

### `tests/prosody/mod_muc_kick_participant_spec.js`

#### Hunk 1 of 1 (`@@ -159,6 +159,40 @@`) — `describe('mod_muc_kick_participant', () => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="javascript">159 &#124;   &#10;160 &#124;       describe('parameter validation', () =&gt; {&#10;161 &#124;   &#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;162 &#124;           it('returns 400 when Content-Type is not application/json', async () =&gt; {&#10;163 &#124;               const token = mintSystemToken();&#10;164 &#124;               const res = await fetch(</pre> | <pre lang="javascript">159 &#124;   &#10;160 &#124;       describe('parameter validation', () =&gt; {&#10;161 &#124;   &#10;162 &#124; +         it('returns 400 when query string omits room param', async () =&gt; {&#10;163 &#124; +             const token = mintSystemToken();&#10;164 &#124; +             const res = await fetch(&#10;165 &#124; +                 'http&#58;//localhost&#58;5280/kick-participant?prefix=mytenant',&#10;166 &#124; +                 {&#10;167 &#124; +                     method&#58; 'PUT',&#10;168 &#124; +                     headers&#58; {&#10;169 &#124; +                         'Content-Type'&#58; 'application/json',&#10;170 &#124; +                         Authorization&#58; &#96;Bearer ${token}&#96;&#10;171 &#124; +                     },&#10;172 &#124; +                     body&#58; JSON.stringify({ participant&#58; 'focus' })&#10;173 &#124; +                 }&#10;174 &#124; +             );&#10;175 &#124; + &#10;176 &#124; +             assert.strictEqual(res.status, 400);&#10;177 &#124; +         });&#10;178 &#124; + &#10;179 &#124; +         it('returns 400 when room query param is empty', async () =&gt; {&#10;180 &#124; +             const token = mintSystemToken();&#10;181 &#124; +             const res = await fetch(&#10;182 &#124; +                 'http&#58;//localhost&#58;5280/kick-participant?room=',&#10;183 &#124; +                 {&#10;184 &#124; +                     method&#58; 'PUT',&#10;185 &#124; +                     headers&#58; {&#10;186 &#124; +                         'Content-Type'&#58; 'application/json',&#10;187 &#124; +                         Authorization&#58; &#96;Bearer ${token}&#96;&#10;188 &#124; +                     },&#10;189 &#124; +                     body&#58; JSON.stringify({ participant&#58; 'focus' })&#10;190 &#124; +                 }&#10;191 &#124; +             );&#10;192 &#124; + &#10;193 &#124; +             assert.strictEqual(res.status, 400);&#10;194 &#124; +         });&#10;195 &#124; + &#10;196 &#124;           it('returns 400 when Content-Type is not application/json', async () =&gt; {&#10;197 &#124;               const token = mintSystemToken();&#10;198 &#124;               const res = await fetch(</pre> |

> **Why this change was made:** The test suite was updated to add integration test cases in `mod_muc_kick_participant_spec.js` that explicitly verify a `400` status code response under missing and empty room parameter conditions. Specifically, the first new test case executes a `PUT` request omitting the `room` parameter entirely while passing a `prefix` query, and the second test case supplies an explicitly empty `room=` query parameter. These additions ensure robust regression coverage for the corresponding Lua backend validation fixes where empty string falsiness in Lua previously bypassed error handling.

<details>
<summary>View Red/Green Color Diff for <code>tests/prosody/mod_muc_kick_participant_spec.js</code></summary>

```diff
diff --git a/tests/prosody/mod_muc_kick_participant_spec.js b/tests/prosody/mod_muc_kick_participant_spec.js
index caed4c114ada..0dac30e13bfd 100644
--- a/tests/prosody/mod_muc_kick_participant_spec.js
+++ b/tests/prosody/mod_muc_kick_participant_spec.js
@@ -159,6 +159,40 @@ describe('mod_muc_kick_participant', () => {
 
     describe('parameter validation', () => {
 
+        it('returns 400 when query string omits room param', async () => {
+            const token = mintSystemToken();
+            const res = await fetch(
+                'http://localhost:5280/kick-participant?prefix=mytenant',
+                {
+                    method: 'PUT',
+                    headers: {
+                        'Content-Type': 'application/json',
+                        Authorization: `Bearer ${token}`
+                    },
+                    body: JSON.stringify({ participant: 'focus' })
+                }
+            );
+
+            assert.strictEqual(res.status, 400);
+        });
+
+        it('returns 400 when room query param is empty', async () => {
+            const token = mintSystemToken();
+            const res = await fetch(
+                'http://localhost:5280/kick-participant?room=',
+                {
+                    method: 'PUT',
+                    headers: {
+                        'Content-Type': 'application/json',
+                        Authorization: `Bearer ${token}`
+                    },
+                    body: JSON.stringify({ participant: 'focus' })
+                }
+            );
+
+            assert.strictEqual(res.status, 400);
+        });
+
         it('returns 400 when Content-Type is not application/json', async () => {
             const token = mintSystemToken();
             const res = await fetch(
```

</details>

### `tests/prosody/mod_muc_password_check_spec.js`

#### Hunk 1 of 1 (`@@ -153,6 +153,24 @@`) — `describe('mod_muc_password_check', () => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="javascript">153 &#124;               assert.strictEqual(res.status, 400);&#10;154 &#124;           });&#10;155 &#124;   &#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;156 &#124;           it('PUT returns 400 when Content-Type is not application/json', async () =&gt; {&#10;157 &#124;               const token = mintAsapToken({ room&#58; '&#42;' });&#10;158 &#124;               const res = await fetch(&#96;${BASE&#95;URL}?room=someroom&#96;, {</pre> | <pre lang="javascript">153 &#124;               assert.strictEqual(res.status, 400);&#10;154 &#124;           });&#10;155 &#124;   &#10;156 &#124; +         it('GET returns 400 when query string omits room param', async () =&gt; {&#10;157 &#124; +             const token = mintAsapToken({ room&#58; '&#42;' });&#10;158 &#124; +             const res = await fetch(&#96;${BASE&#95;URL}?prefix=mytenant&#96;, {&#10;159 &#124; +                 headers&#58; { Authorization&#58; &#96;Bearer ${token}&#96; }&#10;160 &#124; +             });&#10;161 &#124; + &#10;162 &#124; +             assert.strictEqual(res.status, 400);&#10;163 &#124; +         });&#10;164 &#124; + &#10;165 &#124; +         it('GET returns 400 when room query param is empty', async () =&gt; {&#10;166 &#124; +             const token = mintAsapToken({ room&#58; '&#42;' });&#10;167 &#124; +             const res = await fetch(&#96;${BASE&#95;URL}?room=&#96;, {&#10;168 &#124; +                 headers&#58; { Authorization&#58; &#96;Bearer ${token}&#96; }&#10;169 &#124; +             });&#10;170 &#124; + &#10;171 &#124; +             assert.strictEqual(res.status, 400);&#10;172 &#124; +         });&#10;173 &#124; + &#10;174 &#124;           it('PUT returns 400 when Content-Type is not application/json', async () =&gt; {&#10;175 &#124;               const token = mintAsapToken({ room&#58; '&#42;' });&#10;176 &#124;               const res = await fetch(&#96;${BASE&#95;URL}?room=someroom&#96;, {</pre> |

> **Why this change was made:** New integration tests were added to `mod_muc_password_check_spec.js` to ensure that HTTP requests omitting the `room` query parameter entirely (via `?prefix=mytenant`) or providing an empty value (`?room=`) correctly receive a `400 Bad Request` status code. These tests validate the corresponding Lua plugin updates where the truthiness check for `room_name` was expanded to explicitly catch empty strings. This prevents malformed requests from bypassing validation and proceeding to JID construction or token verification.

<details>
<summary>View Red/Green Color Diff for <code>tests/prosody/mod_muc_password_check_spec.js</code></summary>

```diff
diff --git a/tests/prosody/mod_muc_password_check_spec.js b/tests/prosody/mod_muc_password_check_spec.js
index ad11dcc91be5..a1cde1b6ca87 100644
--- a/tests/prosody/mod_muc_password_check_spec.js
+++ b/tests/prosody/mod_muc_password_check_spec.js
@@ -153,6 +153,24 @@ describe('mod_muc_password_check', () => {
             assert.strictEqual(res.status, 400);
         });
 
+        it('GET returns 400 when query string omits room param', async () => {
+            const token = mintAsapToken({ room: '*' });
+            const res = await fetch(`${BASE_URL}?prefix=mytenant`, {
+                headers: { Authorization: `Bearer ${token}` }
+            });
+
+            assert.strictEqual(res.status, 400);
+        });
+
+        it('GET returns 400 when room query param is empty', async () => {
+            const token = mintAsapToken({ room: '*' });
+            const res = await fetch(`${BASE_URL}?room=`, {
+                headers: { Authorization: `Bearer ${token}` }
+            });
+
+            assert.strictEqual(res.status, 400);
+        });
+
         it('PUT returns 400 when Content-Type is not application/json', async () => {
             const token = mintAsapToken({ room: '*' });
             const res = await fetch(`${BASE_URL}?room=someroom`, {
```

</details>

## Verbatim Discussion Thread

**[Review - APPROVED] @damencho:** *(2026-12-16T17:52:42Z)*
