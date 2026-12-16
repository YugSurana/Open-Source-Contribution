# [jitsi/jitsi-meet] PR #18430: fix(polls): use onKeyDown for poll creation keyboard navigation

| Field | Details |
| :--- | :--- |
| **Repository** | [jitsi/jitsi-meet](https://github.com/jitsi/jitsi-meet) |
| **Pull Request** | [#18430 — fix(polls): use onKeyDown for poll creation keyboard navigation](https://github.com/jitsi/jitsi-meet/pull/18430) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-03T20:25:16Z` |
| **Branches** | `fix/polls-keyboard-navigation` → `master` |
| **Diff Stats** | `+170` / `-45` across `4` file(s) |
| **Linked Issue(s)** | [#18429 — Keyboard navigation (ArrowUp, ArrowDown, Backspace, Shift+Enter) in Poll creation form does not work](https://github.com/jitsi/jitsi-meet/issues/18429) |

## AI Summary

- **The Problem (Issue):** Keyboard navigation and shortcuts like `ArrowUp`, `ArrowDown`, `Backspace`, and `Shift+Enter` failed in the poll creation form because the shared `<Input>` component only exposed `onKeyPress` instead of `onKeyDown`. Additionally, modifier key guards in `checkModifiers` returned `undefined` instead of `true`, and repeated focus requests to the same index failed to re-trigger the focus effect.
- **The Solution (PR):** The web `<Input>` component was updated to expose an optional `onKeyDown` prop, allowing poll input handlers to correctly bind to `onKeyDown` instead of `onKeyPress`. The PR also fixed modifier key handling in `checkModifiers`, updated `useCallback` dependencies, and reset `lastFocus` to `null` to ensure consecutive focus requests function reliably.

## Code Changes

### `react/features/base/ui/components/web/Input.tsx`

#### Hunk 1 of 4 (`@@ -44,6 +44,7 @@`) — `interface IProps extends IInputProps {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">44 &#124;       name?&#58; string;&#10;45 &#124;       onBlur?&#58; (e&#58; any) =&gt; void;&#10;46 &#124;       onFocus?&#58; (event&#58; React.FocusEvent) =&gt; void;&#10;&#32;&#10;47 &#124;       onKeyPress?&#58; (e&#58; React.KeyboardEvent) =&gt; void;&#10;48 &#124;       readOnly?&#58; boolean;&#10;49 &#124;       required?&#58; boolean;</pre> | <pre lang="tsx">44 &#124;       name?&#58; string;&#10;45 &#124;       onBlur?&#58; (e&#58; any) =&gt; void;&#10;46 &#124;       onFocus?&#58; (event&#58; React.FocusEvent) =&gt; void;&#10;47 &#124; +     onKeyDown?&#58; (e&#58; React.KeyboardEvent) =&gt; void;&#10;48 &#124;       onKeyPress?&#58; (e&#58; React.KeyboardEvent) =&gt; void;&#10;49 &#124;       readOnly?&#58; boolean;&#10;50 &#124;       required?&#58; boolean;</pre> |

> **Why this change was made:** The `IProps` interface in `react/features/base/ui/components/web/Input.tsx` was updated to include an optional `onKeyDown` callback type. This addition was necessary because the underlying `<Input>` component previously only exposed `onKeyPress`, which fails to fire for non-character navigation keys like `Backspace`, `ArrowUp`, or `ArrowDown`. Exposing `onKeyDown` bridges this gap so that higher-level components like poll creation forms can properly capture and handle complex keyboard navigation events.

#### Hunk 2 of 4 (`@@ -194,6 +195,7 @@`) — `const Input = React.forwardRef<any, IProps>(({`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">194 &#124;       onBlur,&#10;195 &#124;       onChange,&#10;196 &#124;       onFocus,&#10;&#32;&#10;197 &#124;       onKeyPress,&#10;198 &#124;       placeholder,&#10;199 &#124;       readOnly = false,</pre> | <pre lang="tsx">195 &#124;       onBlur,&#10;196 &#124;       onChange,&#10;197 &#124;       onFocus,&#10;198 &#124; +     onKeyDown,&#10;199 &#124;       onKeyPress,&#10;200 &#124;       placeholder,&#10;201 &#124;       readOnly = false,</pre> |

> **Why this change was made:** The web `Input` component was updated to accept and destructure an optional `onKeyDown` prop, which is then forwarded down to the underlying `TextareaAutosize` and native `input` elements. This addition was necessary because the component previously only exposed `onKeyPress`, which prevented non-character keys like arrow keys and `Backspace` from registering in consumers like the poll creation form. Exposing this prop bridges the gap between the shared UI wrapper and native DOM event handling to restore expected keyboard navigation.

#### Hunk 3 of 4 (`@@ -273,6 +275,7 @@`) — `const Input = React.forwardRef<any, IProps>(({`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">273 &#124;                           minRows = { minRows }&#10;274 &#124;                           name = { name }&#10;275 &#124;                           onChange = { handleChange }&#10;&#32;&#10;276 &#124;                           onKeyPress = { onKeyPress }&#10;277 &#124;                           placeholder = { placeholder }&#10;278 &#124;                           readOnly = { readOnly }</pre> | <pre lang="tsx">275 &#124;                           minRows = { minRows }&#10;276 &#124;                           name = { name }&#10;277 &#124;                           onChange = { handleChange }&#10;278 &#124; +                         onKeyDown = { onKeyDown }&#10;279 &#124;                           onKeyPress = { onKeyPress }&#10;280 &#124;                           placeholder = { placeholder }&#10;281 &#124;                           readOnly = { readOnly }</pre> |

> **Why this change was made:** The Input component was updated to accept and pass an optional `onKeyDown` callback down to the underlying `TextareaAutosize` element. This change was necessary because the shared input wrapper previously only exposed `onKeyPress`, which prevented non-character keys like arrow keys and backspace from firing navigation events in the poll creation form.

#### Hunk 4 of 4 (`@@ -300,6 +303,7 @@`) — `const Input = React.forwardRef<any, IProps>(({`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">300 &#124;                           onBlur = { onBlur }&#10;301 &#124;                           onChange = { handleChange }&#10;302 &#124;                           onFocus = { onFocus }&#10;&#32;&#10;303 &#124;                           onKeyPress = { onKeyPress }&#10;304 &#124;                           placeholder = { placeholder }&#10;305 &#124;                           readOnly = { readOnly }</pre> | <pre lang="tsx">303 &#124;                           onBlur = { onBlur }&#10;304 &#124;                           onChange = { handleChange }&#10;305 &#124;                           onFocus = { onFocus }&#10;306 &#124; +                         onKeyDown = { onKeyDown }&#10;307 &#124;                           onKeyPress = { onKeyPress }&#10;308 &#124;                           placeholder = { placeholder }&#10;309 &#124;                           readOnly = { readOnly }</pre> |

> **Why this change was made:** The web Input component was updated to accept and forward an optional `onKeyDown` prop directly to the underlying `TextareaAutosize` element. This addition enables components utilizing the shared Input wrapper to capture non-character keyboard events like arrows and backspace. Consequently, this allows poll creation forms to properly bind keyboard navigation handlers that previously failed because they were restricted to character-only `onKeyPress` events.

<details>
<summary>View Red/Green Color Diff for <code>react/features/base/ui/components/web/Input.tsx</code></summary>

```diff
diff --git a/react/features/base/ui/components/web/Input.tsx b/react/features/base/ui/components/web/Input.tsx
index fc065629dc2f..5eb083c96641 100644
--- a/react/features/base/ui/components/web/Input.tsx
+++ b/react/features/base/ui/components/web/Input.tsx
@@ -44,6 +44,7 @@ interface IProps extends IInputProps {
     name?: string;
     onBlur?: (e: any) => void;
     onFocus?: (event: React.FocusEvent) => void;
+    onKeyDown?: (e: React.KeyboardEvent) => void;
     onKeyPress?: (e: React.KeyboardEvent) => void;
     readOnly?: boolean;
     required?: boolean;
@@ -194,6 +195,7 @@ const Input = React.forwardRef<any, IProps>(({
     onBlur,
     onChange,
     onFocus,
+    onKeyDown,
     onKeyPress,
     placeholder,
     readOnly = false,
@@ -273,6 +275,7 @@ const Input = React.forwardRef<any, IProps>(({
                         minRows = { minRows }
                         name = { name }
                         onChange = { handleChange }
+                        onKeyDown = { onKeyDown }
                         onKeyPress = { onKeyPress }
                         placeholder = { placeholder }
                         readOnly = { readOnly }
@@ -300,6 +303,7 @@ const Input = React.forwardRef<any, IProps>(({
                         onBlur = { onBlur }
                         onChange = { handleChange }
                         onFocus = { onFocus }
+                        onKeyDown = { onKeyDown }
                         onKeyPress = { onKeyPress }
                         placeholder = { placeholder }
                         readOnly = { readOnly }
```

</details>

### `react/features/polls/components/AbstractPollCreate.tsx`

#### Hunk 1 of 4 (`@@ -10,7 +10,7 @@`) — `import { IReduxState } from '../../app/types';`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">10 &#124;   import { isServerFeatureSupported } from '../../base/connection/functions';&#10;11 &#124;   import { getLocalParticipant } from '../../base/participants/functions';&#10;12 &#124;   import { savePoll } from '../actions';&#10;13 &#124; - import { POLLS&#95;SINGLE&#95;ANSWER&#95;FEATURE } from '../constants';&#10;14 &#124;   import { hasIdenticalAnswers } from '../functions';&#10;15 &#124;   import { IAnswerData, IPollData } from '../types';&#10;16 &#124;   </pre> | <pre lang="tsx">10 &#124;   import { isServerFeatureSupported } from '../../base/connection/functions';&#10;11 &#124;   import { getLocalParticipant } from '../../base/participants/functions';&#10;12 &#124;   import { savePoll } from '../actions';&#10;13 &#124; + import { ANSWERS&#95;LIMIT, POLLS&#95;SINGLE&#95;ANSWER&#95;FEATURE } from '../constants';&#10;14 &#124;   import { hasIdenticalAnswers } from '../functions';&#10;15 &#124;   import { IAnswerData, IPollData } from '../types';&#10;16 &#124;   </pre> |

> **Why this change was made:** The import statement in `AbstractPollCreate.tsx` was updated to include `ANSWERS_LIMIT` alongside `POLLS_SINGLE_ANSWER_FEATURE` from the constants module. This constant was required to support the updated keyboard navigation and option management logic in the shared poll creation abstraction.

#### Hunk 2 of 4 (`@@ -108,6 +108,9 @@`) — `const AbstractPollCreate = (Component: ComponentType<AbstractProps>) => (props:`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">108 &#124;       }, &#91; answers &#93;);&#10;109 &#124;   &#10;110 &#124;       const addAnswer = useCallback((i?&#58; number) =&gt; {&#10;&#32;&#10;&#32;&#10;&#32;&#10;111 &#124;           const newAnswers&#58; Array&lt;IAnswerData&gt; = &#91; ...answers &#93;;&#10;112 &#124;   &#10;113 &#124;           sendAnalytics(createPollEvent('option.added'));</pre> | <pre lang="tsx">108 &#124;       }, &#91; answers &#93;);&#10;109 &#124;   &#10;110 &#124;       const addAnswer = useCallback((i?&#58; number) =&gt; {&#10;111 &#124; +         if (answers.length &gt;= ANSWERS&#95;LIMIT) {&#10;112 &#124; +             return;&#10;113 &#124; +         }&#10;114 &#124;           const newAnswers&#58; Array&lt;IAnswerData&gt; = &#91; ...answers &#93;;&#10;115 &#124;   &#10;116 &#124;           sendAnalytics(createPollEvent('option.added'));</pre> |

> **Why this change was made:** The `addAnswer` callback in `AbstractPollCreate.tsx` was updated to check if the total number of options has reached `ANSWERS_LIMIT` before appending a new entry. This guard prevents exceeding the maximum allowable poll answers when programmatically inserting options via keyboard navigation shortcuts.

#### Hunk 3 of 4 (`@@ -137,17 +140,23 @@`) — `const AbstractPollCreate = (Component: ComponentType<AbstractProps>) => (props:`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">137 &#124;   &#10;138 &#124;       const localParticipant = useSelector(getLocalParticipant);&#10;139 &#124;   &#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;140 &#124;       const onSubmit = useCallback(ev =&gt; {&#10;141 &#124;           if (ev) {&#10;142 &#124;               ev.preventDefault();&#10;143 &#124;           }&#10;144 &#124;   &#10;145 &#124; -         const filteredAnswers = answers.filter(answer =&gt; answer.name.trim().length &gt; 0);&#10;146 &#124; - &#10;147 &#124; -         if (filteredAnswers.length &lt; 2) {&#10;148 &#124;               return;&#10;149 &#124;           }&#10;150 &#124;   &#10;&#32;&#10;&#32;&#10;151 &#124;           dispatch(savePoll({&#10;152 &#124;               changingVote&#58; false,&#10;153 &#124;               senderId&#58; localParticipant?.id,</pre> | <pre lang="tsx">140 &#124;   &#10;141 &#124;       const localParticipant = useSelector(getLocalParticipant);&#10;142 &#124;   &#10;143 &#124; +     // Check if the poll create form can be submitted i.e. if the send button should be disabled.&#10;144 &#124; +     const isSubmitDisabled&#10;145 &#124; +         = question.trim().length &lt;= 0 // If no question is provided&#10;146 &#124; +         &#124;&#124; answers.filter(answer =&gt; answer.name.trim().length &gt; 0).length &lt; 2 // If not enough options are provided&#10;147 &#124; +         &#124;&#124; hasIdenticalAnswers(answers); // If duplicate options are provided&#10;148 &#124; + &#10;149 &#124;       const onSubmit = useCallback(ev =&gt; {&#10;150 &#124;           if (ev) {&#10;151 &#124;               ev.preventDefault();&#10;152 &#124;           }&#10;153 &#124;   &#10;154 &#124; +         if (isSubmitDisabled) {&#10;&#32;&#10;&#32;&#10;155 &#124;               return;&#10;156 &#124;           }&#10;157 &#124;   &#10;158 &#124; +         const filteredAnswers = answers.filter(answer =&gt; answer.name.trim().length &gt; 0);&#10;159 &#124; + &#10;160 &#124;           dispatch(savePoll({&#10;161 &#124;               changingVote&#58; false,&#10;162 &#124;               senderId&#58; localParticipant?.id,</pre> |

> **Why this change was made:** AbstractPollCreate refactored the submission validation logic into a new memoized `isSubmitDisabled` variable to keep the form validation DRY. The `onSubmit` callback was updated to leverage this `isSubmitDisabled` check directly, short-circuiting execution early if the question is empty, if there are fewer than two valid answers, or if duplicate answers exist.

#### Hunk 4 of 4 (`@@ -165,13 +174,7 @@`) — `const AbstractPollCreate = (Component: ComponentType<AbstractProps>) => (props:`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">165 &#124;   &#10;166 &#124;           setCreateMode(false);&#10;167 &#124;   &#10;168 &#124; -     }, &#91; conference, question, answers, singleAnswer &#93;);&#10;169 &#124; - &#10;170 &#124; -     // Check if the poll create form can be submitted i.e. if the send button should be disabled.&#10;171 &#124; -     const isSubmitDisabled&#10;172 &#124; -         = question.trim().length &lt;= 0 // If no question is provided&#10;173 &#124; -         &#124;&#124; answers.filter(answer =&gt; answer.name.trim().length &gt; 0).length &lt; 2 // If not enough options are provided&#10;174 &#124; -         &#124;&#124; hasIdenticalAnswers(answers); // If duplicate options are provided&#10;175 &#124;   &#10;176 &#124;       const { t } = useTranslation();&#10;177 &#124;   </pre> | <pre lang="tsx">174 &#124;   &#10;175 &#124;           setCreateMode(false);&#10;176 &#124;   &#10;177 &#124; +     }, &#91; conference, isSubmitDisabled, question, answers, singleAnswer &#93;);&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;178 &#124;   &#10;179 &#124;       const { t } = useTranslation();&#10;180 &#124;   </pre> |

> **Why this change was made:** The `isSubmitDisabled` boolean calculation was extracted from the body of `AbstractPollCreate` and added to the dependency array of the `onSubmit` callback. This change ensures that the memoized `onSubmit` function evaluates the latest form validation state rather than closing over stale values when triggered via keyboard shortcuts.

<details>
<summary>View Red/Green Color Diff for <code>react/features/polls/components/AbstractPollCreate.tsx</code></summary>

```diff
diff --git a/react/features/polls/components/AbstractPollCreate.tsx b/react/features/polls/components/AbstractPollCreate.tsx
index d075237873c4..940b6aba6475 100644
--- a/react/features/polls/components/AbstractPollCreate.tsx
+++ b/react/features/polls/components/AbstractPollCreate.tsx
@@ -10,7 +10,7 @@ import { IReduxState } from '../../app/types';
 import { isServerFeatureSupported } from '../../base/connection/functions';
 import { getLocalParticipant } from '../../base/participants/functions';
 import { savePoll } from '../actions';
-import { POLLS_SINGLE_ANSWER_FEATURE } from '../constants';
+import { ANSWERS_LIMIT, POLLS_SINGLE_ANSWER_FEATURE } from '../constants';
 import { hasIdenticalAnswers } from '../functions';
 import { IAnswerData, IPollData } from '../types';
 
@@ -108,6 +108,9 @@ const AbstractPollCreate = (Component: ComponentType<AbstractProps>) => (props:
     }, [ answers ]);
 
     const addAnswer = useCallback((i?: number) => {
+        if (answers.length >= ANSWERS_LIMIT) {
+            return;
+        }
         const newAnswers: Array<IAnswerData> = [ ...answers ];
 
         sendAnalytics(createPollEvent('option.added'));
@@ -137,17 +140,23 @@ const AbstractPollCreate = (Component: ComponentType<AbstractProps>) => (props:
 
     const localParticipant = useSelector(getLocalParticipant);
 
+    // Check if the poll create form can be submitted i.e. if the send button should be disabled.
+    const isSubmitDisabled
+        = question.trim().length <= 0 // If no question is provided
+        || answers.filter(answer => answer.name.trim().length > 0).length < 2 // If not enough options are provided
+        || hasIdenticalAnswers(answers); // If duplicate options are provided
+
     const onSubmit = useCallback(ev => {
         if (ev) {
             ev.preventDefault();
         }
 
-        const filteredAnswers = answers.filter(answer => answer.name.trim().length > 0);
-
-        if (filteredAnswers.length < 2) {
+        if (isSubmitDisabled) {
             return;
         }
 
+        const filteredAnswers = answers.filter(answer => answer.name.trim().length > 0);
+
         dispatch(savePoll({
             changingVote: false,
             senderId: localParticipant?.id,
@@ -165,13 +174,7 @@ const AbstractPollCreate = (Component: ComponentType<AbstractProps>) => (props:
 
         setCreateMode(false);
 
-    }, [ conference, question, answers, singleAnswer ]);
-
-    // Check if the poll create form can be submitted i.e. if the send button should be disabled.
-    const isSubmitDisabled
-        = question.trim().length <= 0 // If no question is provided
-        || answers.filter(answer => answer.name.trim().length > 0).length < 2 // If not enough options are provided
-        || hasIdenticalAnswers(answers); // If duplicate options are provided
+    }, [ conference, isSubmitDisabled, question, answers, singleAnswer ]);
 
     const { t } = useTranslation();
 
```

</details>

### `react/features/polls/components/web/PollCreate.tsx`

#### Hunk 1 of 5 (`@@ -86,11 +86,13 @@`) — `const PollCreate = ({`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">86 &#124;       const { classes } = useStyles();&#10;87 &#124;       const dispatch = useDispatch();&#10;88 &#124;   &#10;&#32;&#10;&#32;&#10;89 &#124;       /&#42;&#10;90 &#124;        &#42; This ref stores the Array of answer input fields, allowing us to focus on them.&#10;91 &#124;        &#42; This array is maintained by registerfieldRef and the useEffect below.&#10;92 &#124;        &#42;/&#10;93 &#124; -     const answerInputs = useRef&lt;Array&lt;HTMLInputElement&gt;&gt;(&#91;&#93;);&#10;94 &#124;       const registerFieldRef = useCallback((i, r) =&gt; {&#10;95 &#124;           if (r === null) {&#10;96 &#124;               return;</pre> | <pre lang="tsx">86 &#124;       const { classes } = useStyles();&#10;87 &#124;       const dispatch = useDispatch();&#10;88 &#124;   &#10;89 &#124; +     const questionInputRef = useRef&lt;HTMLTextAreaElement&gt;(null);&#10;90 &#124; + &#10;91 &#124;       /&#42;&#10;92 &#124;        &#42; This ref stores the Array of answer input fields, allowing us to focus on them.&#10;93 &#124;        &#42; This array is maintained by registerfieldRef and the useEffect below.&#10;94 &#124;        &#42;/&#10;95 &#124; +     const answerInputs = useRef&lt;Array&lt;HTMLTextAreaElement&gt;&gt;(&#91;&#93;);&#10;96 &#124;       const registerFieldRef = useCallback((i, r) =&gt; {&#10;97 &#124;           if (r === null) {&#10;98 &#124;               return;</pre> |

> **Why this change was made:** The answerInputs ref type was changed from HTMLInputElement to HTMLTextAreaElement to match the underlying textarea elements rendered by the shared Input component. A new questionInputRef of type HTMLTextAreaElement was introduced to properly reference and manage focus for the question textarea. These type alignments ensure that the keyboard navigation and focus management logic can correctly interact with the ref objects.

#### Hunk 2 of 5 (`@@ -118,7 +120,8 @@`) — `const PollCreate = ({`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">118 &#124;               return;&#10;119 &#124;           }&#10;120 &#124;           input.focus();&#10;121 &#124; -     }, &#91; lastFocus &#93;);&#10;&#32;&#10;122 &#124;   &#10;123 &#124;       const checkModifiers = useCallback(ev =&gt; {&#10;124 &#124;           // Composition events used to add accents to characters</pre> | <pre lang="tsx">120 &#124;               return;&#10;121 &#124;           }&#10;122 &#124;           input.focus();&#10;123 &#124; +         requestFocus(null);&#10;124 &#124; +     }, &#91; answers, lastFocus &#93;);&#10;125 &#124;   &#10;126 &#124;       const checkModifiers = useCallback(ev =&gt; {&#10;127 &#124;           // Composition events used to add accents to characters</pre> |

> **Why this change was made:** The `useEffect` handling focus requests in `PollCreate.tsx` was updated to depend on `answers` and explicitly reset `lastFocus` to `null` via `requestFocus(null)` immediately after executing `input.focus()`. This ensures that consecutive focus operations targeting the same index—such as navigating from the first option back up to a newly inserted option at index zero—re-trigger the effect and apply focus reliably.

#### Hunk 3 of 5 (`@@ -133,63 +136,91 @@`) — `const PollCreate = ({`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">133 &#124;               return true;&#10;134 &#124;           }&#10;135 &#124;   &#10;136 &#124; -         // Because this isn't done automatically on MacOS&#10;137 &#124; -         if (ev.key === 'Enter' &amp;&amp; ev.metaKey) {&#10;138 &#124;               ev.preventDefault();&#10;139 &#124; -             onSubmit();&#10;140 &#124;   &#10;141 &#124; -             return;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;142 &#124;           }&#10;143 &#124;           if (ev.ctrlKey &#124;&#124; ev.metaKey &#124;&#124; ev.altKey &#124;&#124; ev.shiftKey) {&#10;144 &#124; -             return;&#10;145 &#124;           }&#10;146 &#124; -     }, &#91;&#93;);&#10;147 &#124;   &#10;148 &#124;       const onQuestionKeyDown = useCallback(ev =&gt; {&#10;149 &#124;           if (checkModifiers(ev)) {&#10;150 &#124;               return;&#10;151 &#124;           }&#10;152 &#124;   &#10;&#32;&#10;&#32;&#10;153 &#124;           if (ev.key === 'Enter') {&#10;154 &#124;               requestFocus(0);&#10;155 &#124;               ev.preventDefault();&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;156 &#124;           }&#10;157 &#124; -     }, &#91;&#93;);&#10;158 &#124;   &#10;159 &#124; -     // Called on keypress in answer fields&#10;160 &#124;       const onAnswerKeyDown = useCallback((i, ev) =&gt; {&#10;161 &#124;           if (checkModifiers(ev)) {&#10;162 &#124;               return;&#10;163 &#124;           }&#10;164 &#124;   &#10;&#32;&#10;&#32;&#10;165 &#124;           if (ev.key === 'Enter') {&#10;166 &#124; -             // We add a new option input&#10;167 &#124; -             // only if we are on the last option input&#10;&#32;&#10;168 &#124;               if (i === answers.length - 1) {&#10;169 &#124; -                 addAnswer(i + 1);&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;170 &#124;               }&#10;171 &#124; -             requestFocus(i + 1);&#10;172 &#124; -             ev.preventDefault();&#10;173 &#124; -         } else if (ev.key === 'Backspace' &amp;&amp; ev.target.value === '' &amp;&amp; answers.length &gt; 1) {&#10;174 &#124;               removeAnswer(i);&#10;175 &#124;               requestFocus(i &gt; 0 ? i - 1 &#58; 0);&#10;176 &#124;               ev.preventDefault();&#10;177 &#124; -         } else if (ev.key === 'ArrowDown') {&#10;&#32;&#10;&#32;&#10;178 &#124;               if (i === answers.length - 1) {&#10;179 &#124; -                 addAnswer();&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;180 &#124;               }&#10;181 &#124; -             requestFocus(i + 1);&#10;182 &#124; -             ev.preventDefault();&#10;183 &#124; -         } else if (ev.key === 'ArrowUp') {&#10;184 &#124;               if (i === 0) {&#10;185 &#124; -                 addAnswer(0);&#10;186 &#124; -                 requestFocus(0);&#10;187 &#124;               } else {&#10;188 &#124;                   requestFocus(i - 1);&#10;189 &#124;               }&#10;190 &#124;               ev.preventDefault();&#10;191 &#124;           }&#10;192 &#124; -     }, &#91; answers, addAnswer, removeAnswer, requestFocus &#93;);&#10;193 &#124;   &#10;194 &#124;       /&#42; eslint-disable react/jsx-no-bind &#42;/&#10;195 &#124;       return (&lt;form</pre> | <pre lang="tsx">136 &#124;               return true;&#10;137 &#124;           }&#10;138 &#124;   &#10;139 &#124; +         if (ev.key === 'Enter' &amp;&amp; (ev.metaKey &#124;&#124; ev.ctrlKey)) {&#10;&#32;&#10;140 &#124;               ev.preventDefault();&#10;&#32;&#10;141 &#124;   &#10;142 &#124; +             if (!isSubmitDisabled) {&#10;143 &#124; +                 onSubmit();&#10;144 &#124; +             }&#10;145 &#124; + &#10;146 &#124; +             return true;&#10;147 &#124; +         }&#10;148 &#124; +         if (ev.key === 'Enter' &amp;&amp; ev.shiftKey) {&#10;149 &#124; +             ev.preventDefault();&#10;150 &#124; + &#10;151 &#124; +             return true;&#10;152 &#124;           }&#10;153 &#124;           if (ev.ctrlKey &#124;&#124; ev.metaKey &#124;&#124; ev.altKey &#124;&#124; ev.shiftKey) {&#10;154 &#124; +             return true;&#10;155 &#124;           }&#10;156 &#124; +     }, &#91; isSubmitDisabled, onSubmit &#93;);&#10;157 &#124;   &#10;158 &#124;       const onQuestionKeyDown = useCallback(ev =&gt; {&#10;159 &#124;           if (checkModifiers(ev)) {&#10;160 &#124;               return;&#10;161 &#124;           }&#10;162 &#124;   &#10;163 &#124; +         const { selectionEnd, selectionStart, value } = ev.target;&#10;164 &#124; + &#10;165 &#124;           if (ev.key === 'Enter') {&#10;166 &#124;               requestFocus(0);&#10;167 &#124;               ev.preventDefault();&#10;168 &#124; +         } else if (ev.key === 'ArrowDown'&#10;169 &#124; +             &amp;&amp; selectionStart === value.length&#10;170 &#124; +             &amp;&amp; selectionEnd === value.length) {&#10;171 &#124; +             requestFocus(0);&#10;172 &#124; +             ev.preventDefault();&#10;173 &#124;           }&#10;174 &#124; +     }, &#91; checkModifiers &#93;);&#10;175 &#124;   &#10;176 &#124; +     // Called on keydown in answer fields&#10;177 &#124;       const onAnswerKeyDown = useCallback((i, ev) =&gt; {&#10;178 &#124;           if (checkModifiers(ev)) {&#10;179 &#124;               return;&#10;180 &#124;           }&#10;181 &#124;   &#10;182 &#124; +         const { selectionEnd, selectionStart, value } = ev.target;&#10;183 &#124; + &#10;184 &#124;           if (ev.key === 'Enter') {&#10;185 &#124; +             ev.preventDefault();&#10;186 &#124; + &#10;187 &#124; +             // We add a new option input only if we are on the last option input and below the limit.&#10;188 &#124;               if (i === answers.length - 1) {&#10;189 &#124; +                 if (answers.length &lt; ANSWERS&#95;LIMIT) {&#10;190 &#124; +                     addAnswer(i + 1);&#10;191 &#124; +                     requestFocus(i + 1);&#10;192 &#124; +                 }&#10;193 &#124; +             } else {&#10;194 &#124; +                 requestFocus(i + 1);&#10;195 &#124;               }&#10;196 &#124; +         } else if (ev.key === 'Backspace' &amp;&amp; value === '' &amp;&amp; answers.length &gt; 2) {&#10;&#32;&#10;&#32;&#10;197 &#124;               removeAnswer(i);&#10;198 &#124;               requestFocus(i &gt; 0 ? i - 1 &#58; 0);&#10;199 &#124;               ev.preventDefault();&#10;200 &#124; +         } else if (ev.key === 'ArrowDown'&#10;201 &#124; +             &amp;&amp; selectionStart === value.length&#10;202 &#124; +             &amp;&amp; selectionEnd === value.length) {&#10;203 &#124;               if (i === answers.length - 1) {&#10;204 &#124; +                 if (answers.length &lt; ANSWERS&#95;LIMIT) {&#10;205 &#124; +                     addAnswer();&#10;206 &#124; +                     requestFocus(i + 1);&#10;207 &#124; +                     ev.preventDefault();&#10;208 &#124; +                 }&#10;209 &#124; +             } else {&#10;210 &#124; +                 requestFocus(i + 1);&#10;211 &#124; +                 ev.preventDefault();&#10;212 &#124;               }&#10;213 &#124; +         } else if (ev.key === 'ArrowUp'&#10;214 &#124; +             &amp;&amp; selectionStart === 0&#10;215 &#124; +             &amp;&amp; selectionEnd === 0) {&#10;216 &#124;               if (i === 0) {&#10;217 &#124; +                 questionInputRef.current?.focus();&#10;&#32;&#10;218 &#124;               } else {&#10;219 &#124;                   requestFocus(i - 1);&#10;220 &#124;               }&#10;221 &#124;               ev.preventDefault();&#10;222 &#124;           }&#10;223 &#124; +     }, &#91; answers, addAnswer, checkModifiers, removeAnswer, requestFocus &#93;);&#10;224 &#124;   &#10;225 &#124;       /&#42; eslint-disable react/jsx-no-bind &#42;/&#10;226 &#124;       return (&lt;form</pre> |

> **Why this change was made:** The `checkModifiers` helper was updated to return explicit boolean values and include `isSubmitDisabled` and `onSubmit` in its dependency array, ensuring modifier combinations like `Shift+Enter` are correctly ignored or handled rather than falling through. The `onQuestionKeyDown` and `onAnswerKeyDown` callbacks now check cursor selection boundaries via `selectionStart` and `selectionEnd` before executing directional navigation like `ArrowUp` or `ArrowDown`, preventing unwanted jumps when navigating multiline text. Additionally, boundary checks against `ANSWERS_LIMIT` were added to prevent creating excess options beyond the maximum allowed limit during keyboard interactions.

#### Hunk 4 of 5 (`@@ -206,8 +237,9 @@`) — `const PollCreate = ({`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">206 &#124;                       label = { t('polls.create.pollQuestion') }&#10;207 &#124;                       maxLength = { CHAR&#95;LIMIT }&#10;208 &#124;                       onChange = { setQuestion }&#10;209 &#124; -                     onKeyPress = { onQuestionKeyDown }&#10;210 &#124;                       placeholder = { t('polls.create.questionPlaceholder') }&#10;&#32;&#10;211 &#124;                       textarea = { true }&#10;212 &#124;                       value = { question } /&gt;&#10;213 &#124;               &lt;/div&gt;</pre> | <pre lang="tsx">237 &#124;                       label = { t('polls.create.pollQuestion') }&#10;238 &#124;                       maxLength = { CHAR&#95;LIMIT }&#10;239 &#124;                       onChange = { setQuestion }&#10;240 &#124; +                     onKeyDown = { onQuestionKeyDown }&#10;241 &#124;                       placeholder = { t('polls.create.questionPlaceholder') }&#10;242 &#124; +                     ref = { questionInputRef }&#10;243 &#124;                       textarea = { true }&#10;244 &#124;                       value = { question } /&gt;&#10;245 &#124;               &lt;/div&gt;</pre> |

> **Why this change was made:** In `PollCreate.tsx`, the question input component was updated to bind `onQuestionKeyDown` to the newly exposed `onKeyDown` prop instead of `onKeyPress`, ensuring non-character navigation keys like arrows and backspace are properly captured. Additionally, a `questionInputRef` was added to the `<Input>` element to support programmatic focus management during keyboard navigation. This change resolves the root cause where browser limitations prevented keypress events from firing for functional keys in the poll creation form.

#### Hunk 5 of 5 (`@@ -232,20 +264,20 @@`) — `const PollCreate = ({`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="tsx">232 &#124;                               onChange = { name =&gt; setAnswer(i, {&#10;233 &#124;                                   name&#10;234 &#124;                               }) }&#10;235 &#124; -                             onKeyPress = { ev =&gt; onAnswerKeyDown(i, ev) }&#10;236 &#124;                               placeholder = { t('polls.create.answerPlaceholder', { index&#58; i + 1 }) }&#10;237 &#124;                               ref = { r =&gt; registerFieldRef(i, r) }&#10;238 &#124;                               textarea = { true }&#10;239 &#124;                               value = { answer.name } /&gt;&#10;240 &#124;   &#10;241 &#124; -                         { answers.length &gt; 2&#10;242 &#124; -                         &amp;&amp; &lt;button&#10;243 &#124; -                             className = { classes.removeOption }&#10;244 &#124; -                             data-testid = { &#96;remove-polls-answer-input-${i}&#96; }&#10;245 &#124; -                             onClick = { () =&gt; removeAnswer(i) }&#10;246 &#124; -                             type = 'button'&gt;&#10;247 &#124; -                             { t('polls.create.removeOption') }&#10;248 &#124; -                         &lt;/button&gt;}&#10;249 &#124;                       &lt;/li&gt;);&#10;250 &#124;                   }&#10;251 &#124;                   )}</pre> | <pre lang="tsx">264 &#124;                               onChange = { name =&gt; setAnswer(i, {&#10;265 &#124;                                   name&#10;266 &#124;                               }) }&#10;267 &#124; +                             onKeyDown = { ev =&gt; onAnswerKeyDown(i, ev) }&#10;268 &#124;                               placeholder = { t('polls.create.answerPlaceholder', { index&#58; i + 1 }) }&#10;269 &#124;                               ref = { r =&gt; registerFieldRef(i, r) }&#10;270 &#124;                               textarea = { true }&#10;271 &#124;                               value = { answer.name } /&gt;&#10;272 &#124;   &#10;273 &#124; +                         {answers.length &gt; 2&#10;274 &#124; +                             &amp;&amp; &lt;button&#10;275 &#124; +                                 className = { classes.removeOption }&#10;276 &#124; +                                 data-testid = { &#96;remove-polls-answer-input-${i}&#96; }&#10;277 &#124; +                                 onClick = { () =&gt; removeAnswer(i) }&#10;278 &#124; +                                 type = 'button'&gt;&#10;279 &#124; +                                 {t('polls.create.removeOption')}&#10;280 &#124; +                             &lt;/button&gt;}&#10;281 &#124;                       &lt;/li&gt;);&#10;282 &#124;                   }&#10;283 &#124;                   )}</pre> |

> **Why this change was made:** The poll creation form changed the answer input mapping from the `onKeyPress` prop to the newly exposed `onKeyDown` prop, which is necessary because browsers do not fire `keypress` events for non-character control keys like arrow keys, backspace, or enter. This direct prop substitution ensures that `onAnswerKeyDown` receives actual keydown events for navigation logic, while the adjacent JSX formatting cleanup simply standardizes spacing around the conditional remove button.

<details>
<summary>View Red/Green Color Diff for <code>react/features/polls/components/web/PollCreate.tsx</code></summary>

```diff
diff --git a/react/features/polls/components/web/PollCreate.tsx b/react/features/polls/components/web/PollCreate.tsx
index b1f6ab228a36..6d13b6f9b6f0 100644
--- a/react/features/polls/components/web/PollCreate.tsx
+++ b/react/features/polls/components/web/PollCreate.tsx
@@ -86,11 +86,13 @@ const PollCreate = ({
     const { classes } = useStyles();
     const dispatch = useDispatch();
 
+    const questionInputRef = useRef<HTMLTextAreaElement>(null);
+
     /*
      * This ref stores the Array of answer input fields, allowing us to focus on them.
      * This array is maintained by registerfieldRef and the useEffect below.
      */
-    const answerInputs = useRef<Array<HTMLInputElement>>([]);
+    const answerInputs = useRef<Array<HTMLTextAreaElement>>([]);
     const registerFieldRef = useCallback((i, r) => {
         if (r === null) {
             return;
@@ -118,7 +120,8 @@ const PollCreate = ({
             return;
         }
         input.focus();
-    }, [ lastFocus ]);
+        requestFocus(null);
+    }, [ answers, lastFocus ]);
 
     const checkModifiers = useCallback(ev => {
         // Composition events used to add accents to characters
@@ -133,63 +136,91 @@ const PollCreate = ({
             return true;
         }
 
-        // Because this isn't done automatically on MacOS
-        if (ev.key === 'Enter' && ev.metaKey) {
+        if (ev.key === 'Enter' && (ev.metaKey || ev.ctrlKey)) {
             ev.preventDefault();
-            onSubmit();
 
-            return;
+            if (!isSubmitDisabled) {
+                onSubmit();
+            }
+
+            return true;
+        }
+        if (ev.key === 'Enter' && ev.shiftKey) {
+            ev.preventDefault();
+
+            return true;
         }
         if (ev.ctrlKey || ev.metaKey || ev.altKey || ev.shiftKey) {
-            return;
+            return true;
         }
-    }, []);
+    }, [ isSubmitDisabled, onSubmit ]);
 
     const onQuestionKeyDown = useCallback(ev => {
         if (checkModifiers(ev)) {
             return;
         }
 
+        const { selectionEnd, selectionStart, value } = ev.target;
+
         if (ev.key === 'Enter') {
             requestFocus(0);
             ev.preventDefault();
+        } else if (ev.key === 'ArrowDown'
+            && selectionStart === value.length
+            && selectionEnd === value.length) {
+            requestFocus(0);
+            ev.preventDefault();
         }
-    }, []);
+    }, [ checkModifiers ]);
 
-    // Called on keypress in answer fields
+    // Called on keydown in answer fields
     const onAnswerKeyDown = useCallback((i, ev) => {
         if (checkModifiers(ev)) {
             return;
         }
 
+        const { selectionEnd, selectionStart, value } = ev.target;
+
         if (ev.key === 'Enter') {
-            // We add a new option input
-            // only if we are on the last option input
+            ev.preventDefault();
+
+            // We add a new option input only if we are on the last option input and below the limit.
             if (i === answers.length - 1) {
-                addAnswer(i + 1);
+                if (answers.length < ANSWERS_LIMIT) {
+                    addAnswer(i + 1);
+                    requestFocus(i + 1);
+                }
+            } else {
+                requestFocus(i + 1);
             }
-            requestFocus(i + 1);
-            ev.preventDefault();
-        } else if (ev.key === 'Backspace' && ev.target.value === '' && answers.length > 1) {
+        } else if (ev.key === 'Backspace' && value === '' && answers.length > 2) {
             removeAnswer(i);
             requestFocus(i > 0 ? i - 1 : 0);
             ev.preventDefault();
-        } else if (ev.key === 'ArrowDown') {
+        } else if (ev.key === 'ArrowDown'
+            && selectionStart === value.length
+            && selectionEnd === value.length) {
             if (i === answers.length - 1) {
-                addAnswer();
+                if (answers.length < ANSWERS_LIMIT) {
+                    addAnswer();
+                    requestFocus(i + 1);
+                    ev.preventDefault();
+                }
+            } else {
+                requestFocus(i + 1);
+                ev.preventDefault();
             }
-            requestFocus(i + 1);
-            ev.preventDefault();
-        } else if (ev.key === 'ArrowUp') {
+        } else if (ev.key === 'ArrowUp'
+            && selectionStart === 0
+            && selectionEnd === 0) {
             if (i === 0) {
-                addAnswer(0);
-                requestFocus(0);
+                questionInputRef.current?.focus();
             } else {
                 requestFocus(i - 1);
             }
             ev.preventDefault();
         }
-    }, [ answers, addAnswer, removeAnswer, requestFocus ]);
+    }, [ answers, addAnswer, checkModifiers, removeAnswer, requestFocus ]);
 
     /* eslint-disable react/jsx-no-bind */
     return (<form
@@ -206,8 +237,9 @@ const PollCreate = ({
                     label = { t('polls.create.pollQuestion') }
                     maxLength = { CHAR_LIMIT }
                     onChange = { setQuestion }
-                    onKeyPress = { onQuestionKeyDown }
+                    onKeyDown = { onQuestionKeyDown }
                     placeholder = { t('polls.create.questionPlaceholder') }
+                    ref = { questionInputRef }
                     textarea = { true }
                     value = { question } />
             </div>
@@ -232,20 +264,20 @@ const PollCreate = ({
                             onChange = { name => setAnswer(i, {
                                 name
                             }) }
-                            onKeyPress = { ev => onAnswerKeyDown(i, ev) }
+                            onKeyDown = { ev => onAnswerKeyDown(i, ev) }
                             placeholder = { t('polls.create.answerPlaceholder', { index: i + 1 }) }
                             ref = { r => registerFieldRef(i, r) }
                             textarea = { true }
                             value = { answer.name } />
 
-                        { answers.length > 2
-                        && <button
-                            className = { classes.removeOption }
-                            data-testid = { `remove-polls-answer-input-${i}` }
-                            onClick = { () => removeAnswer(i) }
-                            type = 'button'>
-                            { t('polls.create.removeOption') }
-                        </button>}
+                        {answers.length > 2
+                            && <button
+                                className = { classes.removeOption }
+                                data-testid = { `remove-polls-answer-input-${i}` }
+                                onClick = { () => removeAnswer(i) }
+                                type = 'button'>
+                                {t('polls.create.removeOption')}
+                            </button>}
                     </li>);
                 }
                 )}
```

</details>

### `tests/specs/misc/polls.spec.ts`

#### Hunk 1 of 2 (`@@ -1,3 +1,5 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">&#32;&#10;&#32;&#10;1 &#124;   import { setTestProperties } from '../../helpers/TestProperties';&#10;2 &#124;   import { ensureTwoParticipants } from '../../helpers/participants';&#10;3 &#124;   </pre> | <pre lang="typescript">1 &#124; + import { Key } from 'webdriverio';&#10;2 &#124; + &#10;3 &#124;   import { setTestProperties } from '../../helpers/TestProperties';&#10;4 &#124;   import { ensureTwoParticipants } from '../../helpers/participants';&#10;5 &#124;   </pre> |

> **Why this change was made:** The test suite imports the `Key` enum from `webdriverio` to support testing specific keyboard navigation interactions within the poll creation form. This addition provides the necessary key definitions (such as arrow keys, backspace, and enter) to programmatically simulate and verify the newly fixed `onKeyDown` event handling for polls.

#### Hunk 2 of 2 (`@@ -237,4 +239,88 @@`) — `describe('Polls', () => {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="typescript">237 &#124;               timeoutMsg&#58; 'Poll Alpha deletion was not persisted to localStorage'&#10;238 &#124;           });&#10;239 &#124;       });&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;240 &#124;   });</pre> | <pre lang="typescript">239 &#124;               timeoutMsg&#58; 'Poll Alpha deletion was not persisted to localStorage'&#10;240 &#124;           });&#10;241 &#124;       });&#10;242 &#124; + &#10;243 &#124; +     it('keyboard navigation when creating poll', async () =&gt; {&#10;244 &#124; +         const { p1 } = ctx;&#10;245 &#124; + &#10;246 &#124; +         if (!await p1.getChatPanel().isOpen()) {&#10;247 &#124; +             await p1.getToolbar().clickChatButton();&#10;248 &#124; +         }&#10;249 &#124; +         if (!await p1.getChatPanel().isPollsTabVisible()) {&#10;250 &#124; +             await p1.getChatPanel().openPollsTab();&#10;251 &#124; +         }&#10;252 &#124; + &#10;253 &#124; +         const getActiveElementId = () =&gt; p1.execute(() =&gt; document.activeElement?.id);&#10;254 &#124; + &#10;255 &#124; +         await p1.getChatPanel().clickCreatePollButton();&#10;256 &#124; +         await p1.getChatPanel().waitForNewPollInput();&#10;257 &#124; +         await p1.driver.$('#polls-create-input').click();&#10;258 &#124; + &#10;259 &#124; +         // Shift+Enter should not insert a newline or move focus.&#10;260 &#124; +         await p1.driver.keys(&#91; Key.Shift, Key.Return &#93;);&#10;261 &#124; +         expect(await getActiveElementId()).toBe('polls-create-input');&#10;262 &#124; +         expect(await p1.driver.$('#polls-create-input').getValue()).toBe('');&#10;263 &#124; + &#10;264 &#124; +         // Enter in question moves focus to the first option.&#10;265 &#124; +         await p1.driver.keys(Key.Return);&#10;266 &#124; +         expect(await getActiveElementId()).toBe('polls-answer-input-0');&#10;267 &#124; + &#10;268 &#124; +         // ArrowUp at the start of Option 1 moves focus back to question without adding an option.&#10;269 &#124; +         await p1.driver.keys(Key.ArrowUp);&#10;270 &#124; +         expect(await getActiveElementId()).toBe('polls-create-input');&#10;271 &#124; +         expect(await p1.driver.$('#polls-answer-input-2').isExisting()).toBe(false);&#10;272 &#124; + &#10;273 &#124; +         // ArrowDown at the end of question moves focus to Option 1.&#10;274 &#124; +         await p1.driver.keys(Key.ArrowDown);&#10;275 &#124; +         expect(await getActiveElementId()).toBe('polls-answer-input-0');&#10;276 &#124; + &#10;277 &#124; +         // ArrowDown in the middle of an option keeps focus in the same field; at the end moves to Option 2.&#10;278 &#124; +         await p1.driver.keys('Opt 1');&#10;279 &#124; +         await p1.driver.keys(Key.ArrowLeft);&#10;280 &#124; +         await p1.driver.keys(Key.ArrowDown);&#10;281 &#124; +         expect(await getActiveElementId()).toBe('polls-answer-input-0');&#10;282 &#124; +         await p1.driver.keys(Key.ArrowRight);&#10;283 &#124; +         await p1.driver.keys(Key.ArrowDown);&#10;284 &#124; +         expect(await getActiveElementId()).toBe('polls-answer-input-1');&#10;285 &#124; + &#10;286 &#124; +         // Backspace in an empty option with only 2 options does not remove or move focus.&#10;287 &#124; +         await p1.driver.keys(Key.Backspace);&#10;288 &#124; +         expect(await getActiveElementId()).toBe('polls-answer-input-1');&#10;289 &#124; + &#10;290 &#124; +         // ArrowDown at the end of the last option adds and focuses a new option.&#10;291 &#124; +         await p1.driver.keys('Opt 2');&#10;292 &#124; +         await p1.driver.keys(Key.ArrowDown);&#10;293 &#124; +         await p1.getChatPanel().waitForOptionInput(2);&#10;294 &#124; +         expect(await getActiveElementId()).toBe('polls-answer-input-2');&#10;295 &#124; + &#10;296 &#124; +         // Backspace in an empty option when &gt; 2 options exist removes it and focuses the previous option.&#10;297 &#124; +         await p1.driver.keys(Key.Backspace);&#10;298 &#124; +         await p1.getChatPanel().waitForOptionInputNonExisting(2);&#10;299 &#124; +         expect(await getActiveElementId()).toBe('polls-answer-input-1');&#10;300 &#124; + &#10;301 &#124; +         // Ctrl+Enter with an empty question must not submit while Save is disabled.&#10;302 &#124; +         await p1.driver.keys(&#91; Key.Control, Key.Return &#93;);&#10;303 &#124; +         expect(await p1.driver.$('#polls-create-input').isExisting()).toBe(true);&#10;304 &#124; + &#10;305 &#124; +         // Filling the question and pressing Ctrl+Enter saves the poll.&#10;306 &#124; +         await p1.getChatPanel().fillPollQuestion('Keyboard poll?');&#10;307 &#124; +         await p1.driver.keys(&#91; Key.Control, Key.Return &#93;);&#10;308 &#124; +         await p1.getChatPanel().waitForNewPollInputNonExisting();&#10;309 &#124; + &#10;310 &#124; +         const savedPollId&#58; string = await p1.driver.waitUntil(async () =&gt; {&#10;311 &#124; +             const id&#58; string &#124; undefined = await p1.driver.execute(() =&gt; {&#10;312 &#124; +                 const polls = APP.store.getState()&#91;'features/polls'&#93;?.polls &#124;&#124; {};&#10;313 &#124; +                 const match = Object.values(polls).find((p&#58; any) =&gt; p.question === 'Keyboard poll?');&#10;314 &#124; + &#10;315 &#124; +                 return match?.pollId;&#10;316 &#124; +             });&#10;317 &#124; + &#10;318 &#124; +             return id &#124;&#124; false;&#10;319 &#124; +         }, {&#10;320 &#124; +             timeout&#58; 3000,&#10;321 &#124; +             timeoutMsg&#58; 'Poll submitted via Ctrl+Enter was not saved'&#10;322 &#124; +         });&#10;323 &#124; + &#10;324 &#124; +         expect(savedPollId).toBeDefined();&#10;325 &#124; +     });&#10;326 &#124;   });</pre> |

> **Why this change was made:** A new integration test suite was added to verify keyboard navigation workflows within the poll creation form using WebDriverIO commands. The test asserts that key combinations like `Shift+Enter`, arrow keys, `Backspace`, and `Ctrl+Enter` correctly manage focus states, dynamically add or remove poll option inputs, and successfully submit the form. This ensures regression coverage for the newly fixed `onKeyDown` event handling logic across both the question and answer input fields.

<details>
<summary>View Red/Green Color Diff for <code>tests/specs/misc/polls.spec.ts</code></summary>

```diff
diff --git a/tests/specs/misc/polls.spec.ts b/tests/specs/misc/polls.spec.ts
index 7b758a97df71..b2a14d0ccd47 100644
--- a/tests/specs/misc/polls.spec.ts
+++ b/tests/specs/misc/polls.spec.ts
@@ -1,3 +1,5 @@
+import { Key } from 'webdriverio';
+
 import { setTestProperties } from '../../helpers/TestProperties';
 import { ensureTwoParticipants } from '../../helpers/participants';
 
@@ -237,4 +239,88 @@ describe('Polls', () => {
             timeoutMsg: 'Poll Alpha deletion was not persisted to localStorage'
         });
     });
+
+    it('keyboard navigation when creating poll', async () => {
+        const { p1 } = ctx;
+
+        if (!await p1.getChatPanel().isOpen()) {
+            await p1.getToolbar().clickChatButton();
+        }
+        if (!await p1.getChatPanel().isPollsTabVisible()) {
+            await p1.getChatPanel().openPollsTab();
+        }
+
+        const getActiveElementId = () => p1.execute(() => document.activeElement?.id);
+
+        await p1.getChatPanel().clickCreatePollButton();
+        await p1.getChatPanel().waitForNewPollInput();
+        await p1.driver.$('#polls-create-input').click();
+
+        // Shift+Enter should not insert a newline or move focus.
+        await p1.driver.keys([ Key.Shift, Key.Return ]);
+        expect(await getActiveElementId()).toBe('polls-create-input');
+        expect(await p1.driver.$('#polls-create-input').getValue()).toBe('');
+
+        // Enter in question moves focus to the first option.
+        await p1.driver.keys(Key.Return);
+        expect(await getActiveElementId()).toBe('polls-answer-input-0');
+
+        // ArrowUp at the start of Option 1 moves focus back to question without adding an option.
+        await p1.driver.keys(Key.ArrowUp);
+        expect(await getActiveElementId()).toBe('polls-create-input');
+        expect(await p1.driver.$('#polls-answer-input-2').isExisting()).toBe(false);
+
+        // ArrowDown at the end of question moves focus to Option 1.
+        await p1.driver.keys(Key.ArrowDown);
+        expect(await getActiveElementId()).toBe('polls-answer-input-0');
+
+        // ArrowDown in the middle of an option keeps focus in the same field; at the end moves to Option 2.
+        await p1.driver.keys('Opt 1');
+        await p1.driver.keys(Key.ArrowLeft);
+        await p1.driver.keys(Key.ArrowDown);
+        expect(await getActiveElementId()).toBe('polls-answer-input-0');
+        await p1.driver.keys(Key.ArrowRight);
+        await p1.driver.keys(Key.ArrowDown);
+        expect(await getActiveElementId()).toBe('polls-answer-input-1');
+
+        // Backspace in an empty option with only 2 options does not remove or move focus.
+        await p1.driver.keys(Key.Backspace);
+        expect(await getActiveElementId()).toBe('polls-answer-input-1');
+
+        // ArrowDown at the end of the last option adds and focuses a new option.
+        await p1.driver.keys('Opt 2');
+        await p1.driver.keys(Key.ArrowDown);
+        await p1.getChatPanel().waitForOptionInput(2);
+        expect(await getActiveElementId()).toBe('polls-answer-input-2');
+
+        // Backspace in an empty option when > 2 options exist removes it and focuses the previous option.
+        await p1.driver.keys(Key.Backspace);
+        await p1.getChatPanel().waitForOptionInputNonExisting(2);
+        expect(await getActiveElementId()).toBe('polls-answer-input-1');
+
+        // Ctrl+Enter with an empty question must not submit while Save is disabled.
+        await p1.driver.keys([ Key.Control, Key.Return ]);
+        expect(await p1.driver.$('#polls-create-input').isExisting()).toBe(true);
+
+        // Filling the question and pressing Ctrl+Enter saves the poll.
+        await p1.getChatPanel().fillPollQuestion('Keyboard poll?');
+        await p1.driver.keys([ Key.Control, Key.Return ]);
+        await p1.getChatPanel().waitForNewPollInputNonExisting();
+
+        const savedPollId: string = await p1.driver.waitUntil(async () => {
+            const id: string | undefined = await p1.driver.execute(() => {
+                const polls = APP.store.getState()['features/polls']?.polls || {};
+                const match = Object.values(polls).find((p: any) => p.question === 'Keyboard poll?');
+
+                return match?.pollId;
+            });
+
+            return id || false;
+        }, {
+            timeout: 3000,
+            timeoutMsg: 'Poll submitted via Ctrl+Enter was not saved'
+        });
+
+        expect(savedPollId).toBeDefined();
+    });
 });
```

</details>

## Verbatim Discussion Thread

**[Issue #18429] @YugSurana:** *(2026-11-24T18:27:47Z)*

Hi @damencho, Could you share some context on this issue whenever you get a chance? I would like to confirm whether the missing of keyboard navigation was intentional. 

---

**[Review - COMMENTED] @damencho:** *(2026-12-01T19:05:27Z)*

Thanks for this. Switching to `onKeyDown` makes the Backspace and Arrow handlers in `onAnswerKeyDown` run for the first time (keypress never fired for those keys), and they have a few problems that become visible now. These lines are outside the diff, so they are here instead of inline:

1. **ArrowUp in the first option inserts a blank option** ([L184-L187](https://github.com/YugSurana/jitsi-meet/blob/e5a770e07d32e10361b7b4a1dbfad7dd01ab2d48/react/features/polls/components/web/PollCreate.tsx#L184-L187)). `addAnswer(0)` runs on every press, so pressing ArrowUp three times in Option 1 adds three empty options above it, and holding the key adds many. Moving focus to the question, or doing nothing, seems more expected.

2. **Arrow keys take over caret movement and skip `ANSWERS_LIMIT`** ([L178-L183](https://github.com/YugSurana/jitsi-meet/blob/e5a770e07d32e10361b7b4a1dbfad7dd01ab2d48/react/features/polls/components/web/PollCreate.tsx#L178-L183)). The fields are autosizing textareas, so in an option that wraps over several lines ArrowUp/ArrowDown jump to another field instead of moving between lines. ArrowDown on the last option also calls `addAnswer()` with no limit check, so holding it goes past the limit the Add button enforces. Maybe only switch fields when the caret is on the first/last line (or at the start/end of the value), and skip `addAnswer` when `answers.length >= ANSWERS_LIMIT`.

3. **Backspace guard does not match `removeAnswer`** ([L174](https://github.com/YugSurana/jitsi-meet/blob/e5a770e07d32e10361b7b4a1dbfad7dd01ab2d48/react/features/polls/components/web/PollCreate.tsx#L174)). The guard is `answers.length > 1`, but `removeAnswer` returns early unless there are more than 2 options. With the default 2 options, Backspace in an empty Option 2 moves focus to Option 1 and removes nothing. `answers.length > 2` would match `removeAnswer` and the "Remove option" button.

Also, `tests/specs/misc/polls.spec.ts` sends no keys, so a test case that drives Enter/Backspace/Arrow/Cmd+Enter would help keep this working.

---

**[Inline Review on `react/features/polls/components/web/PollCreate.tsx`] @damencho:** *(2026-12-01T19:05:27Z)*

With keydown, Cmd+Enter now reliably reaches this `onSubmit()` call (on Mac keypress mostly didn't fire for Cmd combos). `onSubmit` only checks for 2+ non-empty answers, not the question, so with an empty question and two options filled Cmd+Enter sends a poll with `question: ''` while the Send button is disabled. Maybe return early here when `isSubmitDisabled`, or add the question check to `onSubmit`.

---

**[Inline Review on `react/features/polls/components/web/PollCreate.tsx`] @damencho:** *(2026-12-01T19:05:27Z)*

Returning `true` here changes modifier+Enter: Shift+Enter now inserts a newline into the question/option (before, it moved to the next field), and Ctrl+Enter on Windows/Linux does nothing, while Cmd+Enter on Mac submits. Is that intended? Treating Ctrl+Enter like Cmd+Enter, and preventing the default on Shift+Enter, would keep it consistent.

---

**[Inline Review on `react/features/polls/components/web/PollCreate.tsx`] @damencho:** *(2026-12-01T19:05:27Z)*

nit: this is now called on keydown, not keypress.

---

**[PR Comment] @YugSurana:** *(2026-12-03T14:36:13Z)*

Hey @damencho, thanks for reviewing and catching all of those! Since the old handlers werent running before I completely missed those edge cases. I pushed a commit addressing your points:

- **ArrowUp on Option 1:** added a ref on the question input so pressing ArrowUp at the start of Option 1 moves focus back to question instead of adding empty options above it (and ArrowDown at the end of question moves down to Option 1).
- **Caret position & `ANSWERS_LIMIT`:** ArrowUp/ArrowDown only switches fields when the cursor is at the start (`0`) or end (`value.length`) of the textarea so multiline options doesnt break, and added `answers.length < ANSWERS_LIMIT` checks in both `PollCreate` and `AbstractPollCreate` (`addAnswer`).
- **Backspace guard:** changed `answers.length > 1` to `answers.length > 2` so it matches `removeAnswer` and the remove button.
- **Submit & modifier keys:** guarded `onSubmit` and `checkModifiers` with `isSubmitDisabled` so it wont submit empty questions or duplicate options, made `Ctrl+Enter` work the same as `Cmd+Enter`, and prevented default on `Shift+Enter` to keep it consistent.
- **Nit & test:** updated the comment to say `keydown` and added a test case in `tests/specs/misc/polls.spec.ts` covering Enter, Shift+Enter, ArrowUp/ArrowDown, Backspace, and Ctrl+Enter.

Let me know if anything else needs tweaking!

---

**[PR Comment] @damencho:** *(2026-12-03T14:50:18Z)*

It has conflicts and needs rebase

---

**[Review - APPROVED] @damencho:** *(2026-12-03T16:24:00Z)*

---

**[PR Comment] @damencho:** *(2026-12-03T16:24:03Z)*

ok to test
