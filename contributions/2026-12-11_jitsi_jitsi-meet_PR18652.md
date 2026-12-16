# [jitsi/jitsi-meet] PR #18652: fix(chat): highlight multi-word and whitespace-padded search queries on web

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18652 — fix(chat): highlight multi-word and whitespace-padded search queries on web](https://github.com/jitsi/jitsi-meet/pull/18652) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-11T17:40:24Z` |
| **Branches** | `fix/chat-search-multiword-highlight` → `master` |
| **Diff Stats** | `+137` / `-19` across `2` file(s) |
| **Linked Issue(s)** | [#18642 — fix(chat): chat search does not highlight multi-word queries.](https://github.com/jitsi/jitsi-meet/issues/18642) |

## AI Summary

- **The Problem (Issue):** Chat message search on the web fails to highlight multi-word queries or queries with leading and trailing spaces. Although the search counter and border correctly indicate a match, all text highlighting disappears because the component splits messages into single-word tokens before matching.
- **The Solution (PR):** The codebase was updated to merge consecutive plain-text segments and trim the highlight query in the web message component to match search logic. This correctly highlights multi-word and whitespace-padded queries while keeping URLs, mentions, and emojis intact, supported by new unit tests.

## Code Changes

### `react/features/base/react/components/web/Message.test.tsx` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,97 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="tsx"> 1 &#124; + import React from 'react';&#10; 2 &#124; + import { renderToStaticMarkup } from 'react-dom/server';&#10; 3 &#124; + import { describe, expect, it, vi } from 'vitest';&#10; 4 &#124; + &#10; 5 &#124; + import { Message } from './Message';&#10; 6 &#124; + &#10; 7 &#124; + vi.mock('../../../../chat/components/web/GifMessage', () =&gt; {&#10; 8 &#124; +     return {&#10; 9 &#124; +         default&#58; ({ url }&#58; { url&#58; string; }) =&gt; (&#10;10 &#124; +             &lt;img&#10;11 &#124; +                 alt = 'gif'&#10;12 &#124; +                 src = { url } /&gt;&#10;13 &#124; +         )&#10;14 &#124; +     };&#10;15 &#124; + });&#10;16 &#124; + &#10;17 &#124; + /&#42;&#42;&#10;18 &#124; +  &#42; Renders the Message component to static HTML markup.&#10;19 &#124; +  &#42;&#10;20 &#124; +  &#42; &#64;param {string} text - The message text.&#10;21 &#124; +  &#42; &#64;param {string} &#91;highlightQuery&#93; - Optional search query to highlight.&#10;22 &#124; +  &#42; &#64;returns {string}&#10;23 &#124; +  &#42;/&#10;24 &#124; + function renderMessage(text&#58; string, highlightQuery?&#58; string)&#58; string {&#10;25 &#124; +     return renderToStaticMarkup(&#10;26 &#124; +         &lt;Message&#10;27 &#124; +             gifEnabled = { false }&#10;28 &#124; +             highlightQuery = { highlightQuery }&#10;29 &#124; +             text = { text } /&gt;&#10;30 &#124; +     );&#10;31 &#124; + }&#10;32 &#124; + &#10;33 &#124; + describe('Message', () =&gt; {&#10;34 &#124; +     it('renders plain text without marks when highlightQuery is omitted or whitespace-only', () =&gt; {&#10;35 &#124; +         expect(renderMessage('hello world from jitsi')).not.toContain('&lt;mark&gt;');&#10;36 &#124; +         expect(renderMessage('hello world from jitsi', '')).not.toContain('&lt;mark&gt;');&#10;37 &#124; +         expect(renderMessage('hello world from jitsi', '   ')).not.toContain('&lt;mark&gt;');&#10;38 &#124; +     });&#10;39 &#124; + &#10;40 &#124; +     it('highlights single-word queries case-insensitively while preserving original casing', () =&gt; {&#10;41 &#124; +         const html = renderMessage('Hello world, HELLO again', 'hello');&#10;42 &#124; + &#10;43 &#124; +         expect(html).toContain('&lt;mark&gt;Hello&lt;/mark&gt; world, &lt;mark&gt;HELLO&lt;/mark&gt; again');&#10;44 &#124; +     });&#10;45 &#124; + &#10;46 &#124; +     it('highlights multi-word queries across spaces', () =&gt; {&#10;47 &#124; +         const html = renderMessage('hello world from jitsi', 'hello world');&#10;48 &#124; + &#10;49 &#124; +         expect(html).toContain('&lt;mark&gt;hello world&lt;/mark&gt; from jitsi');&#10;50 &#124; +     });&#10;51 &#124; + &#10;52 &#124; +     it('highlights multiple occurrences of a multi-word query case-insensitively', () =&gt; {&#10;53 &#124; +         const html = renderMessage('Foo Bar and foo bar', 'FOO BAR');&#10;54 &#124; + &#10;55 &#124; +         expect(html).toContain('&lt;mark&gt;Foo Bar&lt;/mark&gt; and &lt;mark&gt;foo bar&lt;/mark&gt;');&#10;56 &#124; +     });&#10;57 &#124; + &#10;58 &#124; +     it('trims leading and trailing whitespace in highlightQuery', () =&gt; {&#10;59 &#124; +         expect(renderMessage('hello world from jitsi', 'hello ')).toContain('&lt;mark&gt;hello&lt;/mark&gt; world from jitsi');&#10;60 &#124; +         expect(renderMessage('hello world from jitsi', '  hello world  '))&#10;61 &#124; +             .toContain('&lt;mark&gt;hello world&lt;/mark&gt; from jitsi');&#10;62 &#124; +     });&#10;63 &#124; + &#10;64 &#124; +     it('preserves URLs without highlighting inside them while still highlighting surrounding multi-word text', () =&gt; {&#10;65 &#124; +         const html = renderMessage('check https&#58;//meet.jit.si hello world', 'hello world');&#10;66 &#124; + &#10;67 &#124; +         expect(html).toContain(&#10;68 &#124; +             '&lt;a href="https&#58;//meet.jit.si" rel="noopener noreferrer" target="&#95;blank"&gt;https&#58;//meet.jit.si/&lt;/a&gt;'&#10;69 &#124; +         );&#10;70 &#124; +         expect(html).toContain('&lt;mark&gt;hello world&lt;/mark&gt;');&#10;71 &#124; + &#10;72 &#124; +         const urlQueryHtml = renderMessage('check https&#58;//meet.jit.si hello', 'meet.jit.si');&#10;73 &#124; + &#10;74 &#124; +         expect(urlQueryHtml).toContain(&#10;75 &#124; +             '&lt;a href="https&#58;//meet.jit.si" rel="noopener noreferrer" target="&#95;blank"&gt;https&#58;//meet.jit.si/&lt;/a&gt;'&#10;76 &#124; +         );&#10;77 &#124; +         expect(urlQueryHtml).not.toContain('&lt;mark&gt;');&#10;78 &#124; +     });&#10;79 &#124; + &#10;80 &#124; +     it('preserves &#64;mentions without highlighting them while still highlighting surrounding multi-word text', () =&gt; {&#10;81 &#124; +         const html = renderMessage('ping &#64;alice hello world', 'hello world');&#10;82 &#124; + &#10;83 &#124; +         expect(html).toContain('&#64;alice');&#10;84 &#124; +         expect(html).toContain('&lt;mark&gt;hello world&lt;/mark&gt;');&#10;85 &#124; + &#10;86 &#124; +         const mentionQueryHtml = renderMessage('ping &#64;alice hello world', 'alice');&#10;87 &#124; + &#10;88 &#124; +         expect(mentionQueryHtml).not.toContain('&lt;mark&gt;');&#10;89 &#124; +     });&#10;90 &#124; + &#10;91 &#124; +     it('preserves emojis while highlighting surrounding text', () =&gt; {&#10;92 &#124; +         const html = renderMessage('hello &#58;) good morning', 'good morning');&#10;93 &#124; + &#10;94 &#124; +         expect(html).toContain('&lt;mark&gt;good morning&lt;/mark&gt;');&#10;95 &#124; +         expect(html).not.toContain('&#58;)');&#10;96 &#124; +     });&#10;97 &#124; + });</pre> |

> **Why this change was made:** A comprehensive Vitest test suite was added in `Message.test.tsx` to verify the new search query highlighting behavior for the unconnected `Message` component. Helper functions like `renderMessage` use `react-dom/server` to render component markup with specific text and `highlightQuery` props. The test cases thoroughly cover single-word, multi-word, case-insensitive, whitespace-padded, and whitespace-only queries, alongside preservation checks for URLs, `@mentions`, and emojis.

<details>
<summary>View Red/Green Color Diff for <code>react/features/base/react/components/web/Message.test.tsx</code></summary>

```diff
diff --git a/react/features/base/react/components/web/Message.test.tsx b/react/features/base/react/components/web/Message.test.tsx
new file mode 100644
index 000000000000..9684b00144f4
--- /dev/null
+++ b/react/features/base/react/components/web/Message.test.tsx
@@ -0,0 +1,97 @@
+import React from 'react';
+import { renderToStaticMarkup } from 'react-dom/server';
+import { describe, expect, it, vi } from 'vitest';
+
+import { Message } from './Message';
+
+vi.mock('../../../../chat/components/web/GifMessage', () => {
+    return {
+        default: ({ url }: { url: string; }) => (
+            <img
+                alt = 'gif'
+                src = { url } />
+        )
+    };
+});
+
+/**
+ * Renders the Message component to static HTML markup.
+ *
+ * @param {string} text - The message text.
+ * @param {string} [highlightQuery] - Optional search query to highlight.
+ * @returns {string}
+ */
+function renderMessage(text: string, highlightQuery?: string): string {
+    return renderToStaticMarkup(
+        <Message
+            gifEnabled = { false }
+            highlightQuery = { highlightQuery }
+            text = { text } />
+    );
+}
+
+describe('Message', () => {
+    it('renders plain text without marks when highlightQuery is omitted or whitespace-only', () => {
+        expect(renderMessage('hello world from jitsi')).not.toContain('<mark>');
+        expect(renderMessage('hello world from jitsi', '')).not.toContain('<mark>');
+        expect(renderMessage('hello world from jitsi', '   ')).not.toContain('<mark>');
+    });
+
+    it('highlights single-word queries case-insensitively while preserving original casing', () => {
+        const html = renderMessage('Hello world, HELLO again', 'hello');
+
+        expect(html).toContain('<mark>Hello</mark> world, <mark>HELLO</mark> again');
+    });
+
+    it('highlights multi-word queries across spaces', () => {
+        const html = renderMessage('hello world from jitsi', 'hello world');
+
+        expect(html).toContain('<mark>hello world</mark> from jitsi');
+    });
+
+    it('highlights multiple occurrences of a multi-word query case-insensitively', () => {
+        const html = renderMessage('Foo Bar and foo bar', 'FOO BAR');
+
+        expect(html).toContain('<mark>Foo Bar</mark> and <mark>foo bar</mark>');
+    });
+
+    it('trims leading and trailing whitespace in highlightQuery', () => {
+        expect(renderMessage('hello world from jitsi', 'hello ')).toContain('<mark>hello</mark> world from jitsi');
+        expect(renderMessage('hello world from jitsi', '  hello world  '))
+            .toContain('<mark>hello world</mark> from jitsi');
+    });
+
+    it('preserves URLs without highlighting inside them while still highlighting surrounding multi-word text', () => {
+        const html = renderMessage('check https://meet.jit.si hello world', 'hello world');
+
+        expect(html).toContain(
+            '<a href="https://meet.jit.si" rel="noopener noreferrer" target="_blank">https://meet.jit.si/</a>'
+        );
+        expect(html).toContain('<mark>hello world</mark>');
+
+        const urlQueryHtml = renderMessage('check https://meet.jit.si hello', 'meet.jit.si');
+
+        expect(urlQueryHtml).toContain(
+            '<a href="https://meet.jit.si" rel="noopener noreferrer" target="_blank">https://meet.jit.si/</a>'
+        );
+        expect(urlQueryHtml).not.toContain('<mark>');
+    });
+
+    it('preserves @mentions without highlighting them while still highlighting surrounding multi-word text', () => {
+        const html = renderMessage('ping @alice hello world', 'hello world');
+
+        expect(html).toContain('@alice');
+        expect(html).toContain('<mark>hello world</mark>');
+
+        const mentionQueryHtml = renderMessage('ping @alice hello world', 'alice');
+
+        expect(mentionQueryHtml).not.toContain('<mark>');
+    });
+
+    it('preserves emojis while highlighting surrounding text', () => {
+        const html = renderMessage('hello :) good morning', 'good morning');
+
+        expect(html).toContain('<mark>good morning</mark>');
+        expect(html).not.toContain(':)');
+    });
+});
```

</details>

### `react/features/base/react/components/web/Message.tsx`

#### Hunk 1 of 3 (`@@ -35,7 +35,7 @@`) — `interface IProps {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">35 &#124;   /&#42;&#42;&#10;36 &#124;    &#42; Renders the content of a chat message.&#10;37 &#124;    &#42;/&#10;38 &#124; - class Message extends Component&lt;IProps&gt; {&#10;39 &#124;       /&#42;&#42;&#10;40 &#124;        &#42; Initializes a new {&#64;code Message} instance.&#10;41 &#124;        &#42;</pre> | <pre lang="tsx">35 &#124;   /&#42;&#42;&#10;36 &#124;    &#42; Renders the content of a chat message.&#10;37 &#124;    &#42;/&#10;38 &#124; + export class Message extends Component&lt;IProps&gt; {&#10;39 &#124;       /&#42;&#42;&#10;40 &#124;        &#42; Initializes a new {&#64;code Message} instance.&#10;41 &#124;        &#42;</pre> |

> **Why this change was made:** The `Message` component class was explicitly exported to allow direct instantiation and validation within new unit test suites. This adjustment directly supports the testing requirements for verifying chat message highlighting behavior without altering any internal runtime execution flow of the component itself.

#### Hunk 2 of 3 (`@@ -59,7 +59,7 @@`) — `class Message extends Component<IProps> {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">59 &#124;        &#42;/&#10;60 &#124;       &#95;highlightMatches(token&#58; string, query&#58; string) {&#10;61 &#124;           const lowerToken = token.toLowerCase();&#10;62 &#124; -         const lowerQuery = query.toLowerCase();&#10;63 &#124;   &#10;64 &#124;           if (!lowerQuery &#124;&#124; !lowerToken.includes(lowerQuery)) {&#10;65 &#124;               return &#91; token &#93;;</pre> | <pre lang="tsx">59 &#124;        &#42;/&#10;60 &#124;       &#95;highlightMatches(token&#58; string, query&#58; string) {&#10;61 &#124;           const lowerToken = token.toLowerCase();&#10;62 &#124; +         const lowerQuery = query.trim().toLowerCase();&#10;63 &#124;   &#10;64 &#124;           if (!lowerQuery &#124;&#124; !lowerToken.includes(lowerQuery)) {&#10;65 &#124;               return &#91; token &#93;;</pre> |

> **Why this change was made:** The `_highlightMatches` method in `Message.tsx` was updated to call `.trim()` on the `query` string before converting it to lowercase and checking for inclusion. This change ensures that search queries with leading or trailing whitespace correctly match and highlight text tokens, aligning the web component's search behavior with the backend logic in `getChatSearchMatches`.

#### Hunk 3 of 3 (`@@ -110,45 +110,66 @@`) — `class Message extends Component<IProps> {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">110 &#124;   &#10;111 &#124;           // Tokenize the text in order to avoid emoji substitution for URLs&#10;112 &#124;           const tokens = text ? text.split(' ') &#58; &#91;&#93;;&#10;113 &#124; -         const content&#58; any&#91;&#93; = &#91;&#93;;&#10;114 &#124;           const { gifEnabled } = this.props;&#10;115 &#124;   &#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;116 &#124;           // Check if the message is a GIF&#10;117 &#124;           if (gifEnabled &amp;&amp; isGifMessage(text)) {&#10;118 &#124;               const url = extractGifURL(text);&#10;119 &#124;   &#10;120 &#124; -             content.push(&lt;GifMessage&#10;121 &#124; -                 key = { url }&#10;122 &#124; -                 url = { url } /&gt;);&#10;&#32;&#10;&#32;&#10;123 &#124;           } else {&#10;124 &#124;               for (const token of tokens) {&#10;125 &#124;   &#10;126 &#124;                   if (token.includes('&#58;//') &#124;&#124; token.startsWith('&#64;')) {&#10;127 &#124;   &#10;128 &#124;                       // Bypass the emojification when urls or matrix ids are involved&#10;129 &#124; -                     content.push(token);&#10;&#32;&#10;&#32;&#10;&#32;&#10;130 &#124;                   } else {&#10;131 &#124;                       const emojified = &#91; ...toArray(token, { className&#58; 'smiley' }) &#93;;&#10;132 &#124;   &#10;133 &#124; -                     content.push(&#10;134 &#124; -                         ...emojified.some(item =&gt; typeof item === 'string') ? &#91; token &#93; &#58; emojified&#10;135 &#124; -                     );&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;136 &#124;                   }&#10;137 &#124;   &#10;138 &#124; -                 content.push(' ');&#10;139 &#124;               }&#10;140 &#124;           }&#10;141 &#124;   &#10;142 &#124; -         content.forEach((token, index) =&gt; {&#10;143 &#124; -             if (typeof token === 'string' &amp;&amp; token !== ' ') {&#10;144 &#124; -                 const isLinkOrMention = token.includes('&#58;//') &#124;&#124; token.startsWith('&#64;');&#10;145 &#124; -                 const children = (highlightQuery &amp;&amp; !isLinkOrMention)&#10;146 &#124; -                     ? this.&#95;highlightMatches(token, highlightQuery)&#10;147 &#124; -                     &#58; token;&#10;&#32;&#10;148 &#124;   &#10;149 &#124; -                 message.push(&lt;Linkify key = { &#96;${token}-${index}&#96; }&gt;{ children }&lt;/Linkify&gt;);&#10;150 &#124;               } else {&#10;151 &#124; -                 message.push(token);&#10;152 &#124;               }&#10;153 &#124;           });&#10;154 &#124;   </pre> | <pre lang="tsx">110 &#124;   &#10;111 &#124;           // Tokenize the text in order to avoid emoji substitution for URLs&#10;112 &#124;           const tokens = text ? text.split(' ') &#58; &#91;&#93;;&#10;113 &#124; +         const segments&#58; Array&lt;{ isLinkOrMention?&#58; boolean; value&#58; any; }&gt; = &#91;&#93;;&#10;114 &#124;           const { gifEnabled } = this.props;&#10;115 &#124;   &#10;116 &#124; +         // Merge consecutive plain-text tokens and spaces so multi-word highlight queries can match across words.&#10;117 &#124; +         const appendPlainText = (str&#58; string) =&gt; {&#10;118 &#124; +             const last = segments&#91;segments.length - 1&#93;;&#10;119 &#124; + &#10;120 &#124; +             if (last &amp;&amp; typeof last.value === 'string' &amp;&amp; !last.isLinkOrMention) {&#10;121 &#124; +                 last.value += str;&#10;122 &#124; +             } else {&#10;123 &#124; +                 segments.push({ value&#58; str });&#10;124 &#124; +             }&#10;125 &#124; +         };&#10;126 &#124; + &#10;127 &#124;           // Check if the message is a GIF&#10;128 &#124;           if (gifEnabled &amp;&amp; isGifMessage(text)) {&#10;129 &#124;               const url = extractGifURL(text);&#10;130 &#124;   &#10;131 &#124; +             segments.push({&#10;132 &#124; +                 value&#58; &lt;GifMessage&#10;133 &#124; +                     key = { url }&#10;134 &#124; +                     url = { url } /&gt;&#10;135 &#124; +             });&#10;136 &#124;           } else {&#10;137 &#124;               for (const token of tokens) {&#10;138 &#124;   &#10;139 &#124;                   if (token.includes('&#58;//') &#124;&#124; token.startsWith('&#64;')) {&#10;140 &#124;   &#10;141 &#124;                       // Bypass the emojification when urls or matrix ids are involved&#10;142 &#124; +                     segments.push({&#10;143 &#124; +                         isLinkOrMention&#58; true,&#10;144 &#124; +                         value&#58; token&#10;145 &#124; +                     });&#10;146 &#124;                   } else {&#10;147 &#124;                       const emojified = &#91; ...toArray(token, { className&#58; 'smiley' }) &#93;;&#10;148 &#124;   &#10;149 &#124; +                     if (emojified.some(item =&gt; typeof item === 'string')) {&#10;150 &#124; +                         appendPlainText(token);&#10;151 &#124; +                     } else {&#10;152 &#124; +                         for (const item of emojified) {&#10;153 &#124; +                             segments.push({ value&#58; item });&#10;154 &#124; +                         }&#10;155 &#124; +                     }&#10;156 &#124;                   }&#10;157 &#124;   &#10;158 &#124; +                 appendPlainText(' ');&#10;159 &#124;               }&#10;160 &#124;           }&#10;161 &#124;   &#10;162 &#124; +         const trimmedQuery = highlightQuery?.trim();&#10;163 &#124; + &#10;164 &#124; +         segments.forEach(({ isLinkOrMention, value }, index) =&gt; {&#10;165 &#124; +             if (typeof value === 'string' &amp;&amp; value.trim() !== '') {&#10;166 &#124; +                 const children = (trimmedQuery &amp;&amp; !isLinkOrMention)&#10;167 &#124; +                     ? this.&#95;highlightMatches(value, trimmedQuery)&#10;168 &#124; +                     &#58; value;&#10;169 &#124;   &#10;170 &#124; +                 message.push(&lt;Linkify key = { &#96;${value}-${index}&#96; }&gt;{ children }&lt;/Linkify&gt;);&#10;171 &#124;               } else {&#10;172 &#124; +                 message.push(value);&#10;173 &#124;               }&#10;174 &#124;           });&#10;175 &#124;   </pre> |

> **Why this change was made:** In `Message._processMessage`, the tokenization logic was refactored to replace naive space-splitting with an `appendPlainText` helper that groups consecutive plain-text tokens and whitespace into contiguous string segments. This approach allows multi-word and whitespace-padded queries to match seamlessly across word boundaries, which was previously impossible because text was evaluated strictly as isolated single-word tokens. Additionally, `highlightQuery` is now explicitly trimmed before matching against the reconstructed segments to ensure parity with the backend chat search function.

<details>
<summary>View Red/Green Color Diff for <code>react/features/base/react/components/web/Message.tsx</code></summary>

```diff
diff --git a/react/features/base/react/components/web/Message.tsx b/react/features/base/react/components/web/Message.tsx
index 89c247b2dbcd..ad449e43e2e7 100644
--- a/react/features/base/react/components/web/Message.tsx
+++ b/react/features/base/react/components/web/Message.tsx
@@ -35,7 +35,7 @@ interface IProps {
 /**
  * Renders the content of a chat message.
  */
-class Message extends Component<IProps> {
+export class Message extends Component<IProps> {
     /**
      * Initializes a new {@code Message} instance.
      *
@@ -59,7 +59,7 @@ class Message extends Component<IProps> {
      */
     _highlightMatches(token: string, query: string) {
         const lowerToken = token.toLowerCase();
-        const lowerQuery = query.toLowerCase();
+        const lowerQuery = query.trim().toLowerCase();
 
         if (!lowerQuery || !lowerToken.includes(lowerQuery)) {
             return [ token ];
@@ -110,45 +110,66 @@ class Message extends Component<IProps> {
 
         // Tokenize the text in order to avoid emoji substitution for URLs
         const tokens = text ? text.split(' ') : [];
-        const content: any[] = [];
+        const segments: Array<{ isLinkOrMention?: boolean; value: any; }> = [];
         const { gifEnabled } = this.props;
 
+        // Merge consecutive plain-text tokens and spaces so multi-word highlight queries can match across words.
+        const appendPlainText = (str: string) => {
+            const last = segments[segments.length - 1];
+
+            if (last && typeof last.value === 'string' && !last.isLinkOrMention) {
+                last.value += str;
+            } else {
+                segments.push({ value: str });
+            }
+        };
+
         // Check if the message is a GIF
         if (gifEnabled && isGifMessage(text)) {
             const url = extractGifURL(text);
 
-            content.push(<GifMessage
-                key = { url }
-                url = { url } />);
+            segments.push({
+                value: <GifMessage
+                    key = { url }
+                    url = { url } />
+            });
         } else {
             for (const token of tokens) {
 
                 if (token.includes('://') || token.startsWith('@')) {
 
                     // Bypass the emojification when urls or matrix ids are involved
-                    content.push(token);
+                    segments.push({
+                        isLinkOrMention: true,
+                        value: token
+                    });
                 } else {
                     const emojified = [ ...toArray(token, { className: 'smiley' }) ];
 
-                    content.push(
-                        ...emojified.some(item => typeof item === 'string') ? [ token ] : emojified
-                    );
+                    if (emojified.some(item => typeof item === 'string')) {
+                        appendPlainText(token);
+                    } else {
+                        for (const item of emojified) {
+                            segments.push({ value: item });
+                        }
+                    }
                 }
 
-                content.push(' ');
+                appendPlainText(' ');
             }
         }
 
-        content.forEach((token, index) => {
-            if (typeof token === 'string' && token !== ' ') {
-                const isLinkOrMention = token.includes('://') || token.startsWith('@');
-                const children = (highlightQuery && !isLinkOrMention)
-                    ? this._highlightMatches(token, highlightQuery)
-                    : token;
+        const trimmedQuery = highlightQuery?.trim();
+
+        segments.forEach(({ isLinkOrMention, value }, index) => {
+            if (typeof value === 'string' && value.trim() !== '') {
+                const children = (trimmedQuery && !isLinkOrMention)
+                    ? this._highlightMatches(value, trimmedQuery)
+                    : value;
 
-                message.push(<Linkify key = { `${token}-${index}` }>{ children }</Linkify>);
+                message.push(<Linkify key = { `${value}-${index}` }>{ children }</Linkify>);
             } else {
-                message.push(token);
+                message.push(value);
             }
         });
 
```

</details>

## Verbatim Discussion Thread

**[Issue #18642] @YugSurana:** *(2026-12-08T06:13:23Z)*

https://github.com/user-attachments/assets/e67b1bff-caf6-44f1-9726-84329af418ca

---

**[Review - APPROVED] @damencho:** *(2026-12-11T14:45:09Z)*

Thanks, this looks good. I compared the rendered HTML of master and this branch over a set of messages (links with and without `://`, emails, mentions, emojis, double spaces, newlines, empty text). Without a search query the output is identical, and with one the only differences are the intended ones, e.g. `great :) job well done` with `job well` now highlights next to the emoji, and `hello  world` with a double space now highlights.

A few non-blocking notes:

1. A query that spans a link, a mention or an emoji is still counted by `getChatSearchMatches` but not highlighted, e.g. `hello @alice` in `hello @alice world` shows `1 / 1` with nothing marked. That is a rare case and fine to leave.
2. A query that covers only part of a link without `://` splits the text that react-linkify sees, so the link is lost (`example` in `visit example.com` renders `<mark>example</mark>.com` with no anchor). master already behaves this way for single words, so this is not a regression.
3. `_highlightMatches` now trims the query again, but `_processMessage` already passes `trimmedQuery`; one of the two can go.
4. `segments` is typed with `value: any`; `string | ReactNode` would avoid the `any` (the old `content: any[]` had the same issue).


---

**[PR Comment] @iamadityamaurya:** *(2026-12-11T15:59:06Z)*

Could we handle link highlighting as a small follow-up to this PR? I’d pass the search query to `Linkify` and highlight matches in the visible link text after the URL has been detected. That keeps the whole link clickable and preserves its original destination. I’d add a test that searches for `example.com` in `https://example.com/docs` and checks both the highlight and the link destination.

Would it be okay if I worked on this follow-up?

---

**[PR Comment] @YugSurana:** *(2026-12-11T16:09:05Z)*

Sure @iamadityamaurya , feel free to go ahead with that as a follow-up! I left Linkify untouched here to keep this PR focused on the multi-word/whitespace bug (and since _highlightMatches was originally meant to skip URL tokens so links stay intact). Handling highlighting inside links separately makes total sense!

---

**[PR Comment] @damencho:** *(2026-12-11T17:13:22Z)*

ok to test
