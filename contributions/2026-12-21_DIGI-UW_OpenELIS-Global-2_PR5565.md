# [DIGI-UW/OpenELIS-Global-2] PR #5565: fix(inventory): return 404 and 400 for missing or invalid IDs in inventory REST controllers

| Field | Details |
| :--- | :--- |
| **Repository** | [DIGI-UW/OpenELIS-Global-2](https://github.com/DIGI-UW/OpenELIS-Global-2) |
| **Pull Request** | [#5565 — fix(inventory): return 404 and 400 for missing or invalid IDs in inventory REST controllers](https://github.com/DIGI-UW/OpenELIS-Global-2/pull/5565) |
| **Author** | `@YugSurana` |
| **Merged At** | `2026-12-21T16:32:32Z` |
| **Branches** | `fix/inventory-not-found-bad-request` → `develop` |
| **Diff Stats** | `+283` / `-0` across `6` file(s) |
| **Linked Issue(s)** | _None linked_ |

## AI Summary

- **The Problem (Issue):** Requesting or updating inventory records with non-existent or non-numeric IDs in three Inventory REST controllers incorrectly resulted in a 500 Internal Server Error instead of 404 or 400 responses. This happened because unhandled Hibernate `ObjectNotFoundException` and Java `NumberFormatException` exceptions were caught as generic server errors.
- **The Solution (PR):** The controllers were updated to explicitly catch `NumberFormatException` and `ObjectNotFoundException` and return 400 Bad Request and 404 Not Found status codes, respectively, matching patterns used elsewhere. Additionally, fast standalone MockMvc unit tests were added to verify the proper status codes for all modified endpoints.

## Code Changes

### `src/main/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestController.java`

#### Hunk 1 of 5 (`@@ -9,6 +9,7 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java"> 9 &#124;   import java.util.Map;&#10;10 &#124;   import lombok.Getter;&#10;11 &#124;   import lombok.Setter;&#10;&#32;&#10;12 &#124;   import org.openelisglobal.common.exception.LocalizedValidationException;&#10;13 &#124;   import org.openelisglobal.common.log.LogEvent;&#10;14 &#124;   import org.openelisglobal.common.rest.BaseRestController;</pre> | <pre lang="java"> 9 &#124;   import java.util.Map;&#10;10 &#124;   import lombok.Getter;&#10;11 &#124;   import lombok.Setter;&#10;12 &#124; + import org.hibernate.ObjectNotFoundException;&#10;13 &#124;   import org.openelisglobal.common.exception.LocalizedValidationException;&#10;14 &#124;   import org.openelisglobal.common.log.LogEvent;&#10;15 &#124;   import org.openelisglobal.common.rest.BaseRestController;</pre> |

> **Why this change was made:** Imported Hibernate's ObjectNotFoundException to enable explicit handling of missing database records during identifier lookups.

#### Hunk 2 of 5 (`@@ -82,6 +83,10 @@`) — `public ResponseEntity<InventoryItem> getById(@PathVariable String id) {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">82 &#124;                   return ResponseEntity.notFound().build();&#10;83 &#124;               }&#10;84 &#124;               return ResponseEntity.ok(item);&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;85 &#124;           } catch (Exception e) {&#10;86 &#124;               LogEvent.logError(e);&#10;87 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> | <pre lang="java">83 &#124;                   return ResponseEntity.notFound().build();&#10;84 &#124;               }&#10;85 &#124;               return ResponseEntity.ok(item);&#10;86 &#124; +         } catch (NumberFormatException e) {&#10;87 &#124; +             return ResponseEntity.badRequest().build();&#10;88 &#124; +         } catch (ObjectNotFoundException e) {&#10;89 &#124; +             return ResponseEntity.notFound().build();&#10;90 &#124;           } catch (Exception e) {&#10;91 &#124;               LogEvent.logError(e);&#10;92 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> |

> **Why this change was made:** Added specific catch blocks for NumberFormatException and ObjectNotFoundException in the getById endpoint to correctly return HTTP 400 Bad Request and HTTP 404 Not Found instead of an unhandled HTTP 500 error.

#### Hunk 3 of 5 (`@@ -193,6 +198,10 @@`) — `public ResponseEntity<InventoryItem> update(@PathVariable String id, @Valid @Req`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">193 &#124;   &#10;194 &#124;               InventoryItem updatedItem = inventoryItemService.update(existingItem);&#10;195 &#124;               return ResponseEntity.ok(updatedItem);&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;196 &#124;           } catch (Exception e) {&#10;197 &#124;               LogEvent.logError(e);&#10;198 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> | <pre lang="java">198 &#124;   &#10;199 &#124;               InventoryItem updatedItem = inventoryItemService.update(existingItem);&#10;200 &#124;               return ResponseEntity.ok(updatedItem);&#10;201 &#124; +         } catch (NumberFormatException e) {&#10;202 &#124; +             return ResponseEntity.badRequest().build();&#10;203 &#124; +         } catch (ObjectNotFoundException e) {&#10;204 &#124; +             return ResponseEntity.notFound().build();&#10;205 &#124;           } catch (Exception e) {&#10;206 &#124;               LogEvent.logError(e);&#10;207 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> |

> **Why this change was made:** Updated the update method's exception handling to gracefully catch malformed and non-existent entity IDs, returning the appropriate HTTP status codes.

#### Hunk 4 of 5 (`@@ -207,6 +216,10 @@`) — `public ResponseEntity<Void> deactivate(@PathVariable String id, HttpServletReque`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">207 &#124;   &#10;208 &#124;               inventoryItemService.deactivateItem(Long.valueOf(id), sysUserId);&#10;209 &#124;               return ResponseEntity.ok().build();&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;210 &#124;           } catch (Exception e) {&#10;211 &#124;               LogEvent.logError(e);&#10;212 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> | <pre lang="java">216 &#124;   &#10;217 &#124;               inventoryItemService.deactivateItem(Long.valueOf(id), sysUserId);&#10;218 &#124;               return ResponseEntity.ok().build();&#10;219 &#124; +         } catch (NumberFormatException e) {&#10;220 &#124; +             return ResponseEntity.badRequest().build();&#10;221 &#124; +         } catch (ObjectNotFoundException e) {&#10;222 &#124; +             return ResponseEntity.notFound().build();&#10;223 &#124;           } catch (Exception e) {&#10;224 &#124;               LogEvent.logError(e);&#10;225 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> |

> **Why this change was made:** Enhanced the deactivate endpoint with explicit exception handling for invalid string identifiers to align with the controller-wide error management pattern.

#### Hunk 5 of 5 (`@@ -221,6 +234,10 @@`) — `public ResponseEntity<Void> activate(@PathVariable String id, HttpServletRequest`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">221 &#124;   &#10;222 &#124;               inventoryItemService.activateItem(Long.valueOf(id), sysUserId);&#10;223 &#124;               return ResponseEntity.ok().build();&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;224 &#124;           } catch (Exception e) {&#10;225 &#124;               LogEvent.logError(e);&#10;226 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> | <pre lang="java">234 &#124;   &#10;235 &#124;               inventoryItemService.activateItem(Long.valueOf(id), sysUserId);&#10;236 &#124;               return ResponseEntity.ok().build();&#10;237 &#124; +         } catch (NumberFormatException e) {&#10;238 &#124; +             return ResponseEntity.badRequest().build();&#10;239 &#124; +         } catch (ObjectNotFoundException e) {&#10;240 &#124; +             return ResponseEntity.notFound().build();&#10;241 &#124;           } catch (Exception e) {&#10;242 &#124;               LogEvent.logError(e);&#10;243 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> |

> **Why this change was made:** Appended matching catch blocks to the activate endpoint so that missing or invalid path variables consistently translate to clean 404 and 400 responses.

<details>
<summary>View Red/Green Color Diff for <code>src/main/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestController.java</code></summary>

```diff
diff --git a/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestController.java b/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestController.java
index 13b0fc07004..572898f0bd4 100644
--- a/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestController.java
+++ b/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestController.java
@@ -9,6 +9,7 @@
 import java.util.Map;
 import lombok.Getter;
 import lombok.Setter;
+import org.hibernate.ObjectNotFoundException;
 import org.openelisglobal.common.exception.LocalizedValidationException;
 import org.openelisglobal.common.log.LogEvent;
 import org.openelisglobal.common.rest.BaseRestController;
@@ -82,6 +83,10 @@ public ResponseEntity<InventoryItem> getById(@PathVariable String id) {
                 return ResponseEntity.notFound().build();
             }
             return ResponseEntity.ok(item);
+        } catch (NumberFormatException e) {
+            return ResponseEntity.badRequest().build();
+        } catch (ObjectNotFoundException e) {
+            return ResponseEntity.notFound().build();
         } catch (Exception e) {
             LogEvent.logError(e);
             return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
@@ -193,6 +198,10 @@ public ResponseEntity<InventoryItem> update(@PathVariable String id, @Valid @Req
 
             InventoryItem updatedItem = inventoryItemService.update(existingItem);
             return ResponseEntity.ok(updatedItem);
+        } catch (NumberFormatException e) {
+            return ResponseEntity.badRequest().build();
+        } catch (ObjectNotFoundException e) {
+            return ResponseEntity.notFound().build();
         } catch (Exception e) {
             LogEvent.logError(e);
             return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
@@ -207,6 +216,10 @@ public ResponseEntity<Void> deactivate(@PathVariable String id, HttpServletReque
 
             inventoryItemService.deactivateItem(Long.valueOf(id), sysUserId);
             return ResponseEntity.ok().build();
+        } catch (NumberFormatException e) {
+            return ResponseEntity.badRequest().build();
+        } catch (ObjectNotFoundException e) {
+            return ResponseEntity.notFound().build();
         } catch (Exception e) {
             LogEvent.logError(e);
             return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
@@ -221,6 +234,10 @@ public ResponseEntity<Void> activate(@PathVariable String id, HttpServletRequest
 
             inventoryItemService.activateItem(Long.valueOf(id), sysUserId);
             return ResponseEntity.ok().build();
+        } catch (NumberFormatException e) {
+            return ResponseEntity.badRequest().build();
+        } catch (ObjectNotFoundException e) {
+            return ResponseEntity.notFound().build();
         } catch (Exception e) {
             LogEvent.logError(e);
             return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
```

</details>

### `src/main/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestController.java`

#### Hunk 1 of 2 (`@@ -2,6 +2,7 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">2 &#124;   &#10;3 &#124;   import java.sql.Timestamp;&#10;4 &#124;   import java.util.List;&#10;&#32;&#10;5 &#124;   import org.openelisglobal.common.log.LogEvent;&#10;6 &#124;   import org.openelisglobal.common.rest.BaseRestController;&#10;7 &#124;   import org.openelisglobal.inventory.service.InventoryTransactionService;</pre> | <pre lang="java">2 &#124;   &#10;3 &#124;   import java.sql.Timestamp;&#10;4 &#124;   import java.util.List;&#10;5 &#124; + import org.hibernate.ObjectNotFoundException;&#10;6 &#124;   import org.openelisglobal.common.log.LogEvent;&#10;7 &#124;   import org.openelisglobal.common.rest.BaseRestController;&#10;8 &#124;   import org.openelisglobal.inventory.service.InventoryTransactionService;</pre> |

> **Why this change was made:** Imported Hibernate's ObjectNotFoundException to explicitly handle missing inventory transaction records instead of letting them bubble up as generic server errors.

#### Hunk 2 of 2 (`@@ -35,6 +36,10 @@`) — `public ResponseEntity<InventoryTransaction> getById(@PathVariable String id) {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">35 &#124;                   return ResponseEntity.notFound().build();&#10;36 &#124;               }&#10;37 &#124;               return ResponseEntity.ok(transaction);&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;38 &#124;           } catch (Exception e) {&#10;39 &#124;               LogEvent.logError(e);&#10;40 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> | <pre lang="java">36 &#124;                   return ResponseEntity.notFound().build();&#10;37 &#124;               }&#10;38 &#124;               return ResponseEntity.ok(transaction);&#10;39 &#124; +         } catch (NumberFormatException e) {&#10;40 &#124; +             return ResponseEntity.badRequest().build();&#10;41 &#124; +         } catch (ObjectNotFoundException e) {&#10;42 &#124; +             return ResponseEntity.notFound().build();&#10;43 &#124;           } catch (Exception e) {&#10;44 &#124;               LogEvent.logError(e);&#10;45 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> |

> **Why this change was made:** Added specific catch blocks for NumberFormatException and ObjectNotFoundException to return HTTP 400 and 404 responses respectively, aligning this controller with existing REST error-handling standards.

<details>
<summary>View Red/Green Color Diff for <code>src/main/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestController.java</code></summary>

```diff
diff --git a/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestController.java b/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestController.java
index 49be991aee5..065446c37e2 100644
--- a/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestController.java
+++ b/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestController.java
@@ -2,6 +2,7 @@
 
 import java.sql.Timestamp;
 import java.util.List;
+import org.hibernate.ObjectNotFoundException;
 import org.openelisglobal.common.log.LogEvent;
 import org.openelisglobal.common.rest.BaseRestController;
 import org.openelisglobal.inventory.service.InventoryTransactionService;
@@ -35,6 +36,10 @@ public ResponseEntity<InventoryTransaction> getById(@PathVariable String id) {
                 return ResponseEntity.notFound().build();
             }
             return ResponseEntity.ok(transaction);
+        } catch (NumberFormatException e) {
+            return ResponseEntity.badRequest().build();
+        } catch (ObjectNotFoundException e) {
+            return ResponseEntity.notFound().build();
         } catch (Exception e) {
             LogEvent.logError(e);
             return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
```

</details>

### `src/main/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestController.java`

#### Hunk 1 of 2 (`@@ -1,6 +1,7 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">1 &#124;   package org.openelisglobal.inventory.controller.rest;&#10;2 &#124;   &#10;3 &#124;   import java.util.List;&#10;&#32;&#10;4 &#124;   import org.openelisglobal.common.log.LogEvent;&#10;5 &#124;   import org.openelisglobal.common.rest.BaseRestController;&#10;6 &#124;   import org.openelisglobal.inventory.service.InventoryUsageService;</pre> | <pre lang="java">1 &#124;   package org.openelisglobal.inventory.controller.rest;&#10;2 &#124;   &#10;3 &#124;   import java.util.List;&#10;4 &#124; + import org.hibernate.ObjectNotFoundException;&#10;5 &#124;   import org.openelisglobal.common.log.LogEvent;&#10;6 &#124;   import org.openelisglobal.common.rest.BaseRestController;&#10;7 &#124;   import org.openelisglobal.inventory.service.InventoryUsageService;</pre> |

> **Why this change was made:** Imported Hibernate's ObjectNotFoundException to enable explicit handling of missing database entities during retrieval operations. This ensures that the controller can distinguish between true missing records and general internal errors.

#### Hunk 2 of 2 (`@@ -31,6 +32,10 @@`) — `public ResponseEntity<InventoryUsage> getById(@PathVariable String id) {`

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">31 &#124;                   return ResponseEntity.notFound().build();&#10;32 &#124;               }&#10;33 &#124;               return ResponseEntity.ok(usage);&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;34 &#124;           } catch (Exception e) {&#10;35 &#124;               LogEvent.logError(e);&#10;36 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> | <pre lang="java">32 &#124;                   return ResponseEntity.notFound().build();&#10;33 &#124;               }&#10;34 &#124;               return ResponseEntity.ok(usage);&#10;35 &#124; +         } catch (NumberFormatException e) {&#10;36 &#124; +             return ResponseEntity.badRequest().build();&#10;37 &#124; +         } catch (ObjectNotFoundException e) {&#10;38 &#124; +             return ResponseEntity.notFound().build();&#10;39 &#124;           } catch (Exception e) {&#10;40 &#124;               LogEvent.logError(e);&#10;41 &#124;               return ResponseEntity.status(HttpStatus.INTERNAL&#95;SERVER&#95;ERROR).build();</pre> |

> **Why this change was made:** Added specific catch blocks for NumberFormatException and ObjectNotFoundException to return HTTP 400 Bad Request and HTTP 404 Not Found responses respectively. This replaces the previous generic error handling that incorrectly resulted in a 500 Internal Server Error for invalid or missing IDs.

<details>
<summary>View Red/Green Color Diff for <code>src/main/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestController.java</code></summary>

```diff
diff --git a/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestController.java b/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestController.java
index aab1193c420..d0e6d676809 100644
--- a/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestController.java
+++ b/src/main/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestController.java
@@ -1,6 +1,7 @@
 package org.openelisglobal.inventory.controller.rest;
 
 import java.util.List;
+import org.hibernate.ObjectNotFoundException;
 import org.openelisglobal.common.log.LogEvent;
 import org.openelisglobal.common.rest.BaseRestController;
 import org.openelisglobal.inventory.service.InventoryUsageService;
@@ -31,6 +32,10 @@ public ResponseEntity<InventoryUsage> getById(@PathVariable String id) {
                 return ResponseEntity.notFound().build();
             }
             return ResponseEntity.ok(usage);
+        } catch (NumberFormatException e) {
+            return ResponseEntity.badRequest().build();
+        } catch (ObjectNotFoundException e) {
+            return ResponseEntity.notFound().build();
         } catch (Exception e) {
             LogEvent.logError(e);
             return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
```

</details>

### `src/test/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestControllerNotFoundTest.java` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,130 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="java">  1 &#124; + package org.openelisglobal.inventory.controller.rest;&#10;  2 &#124; + &#10;  3 &#124; + import static org.mockito.ArgumentMatchers.anyLong;&#10;  4 &#124; + import static org.mockito.ArgumentMatchers.anyString;&#10;  5 &#124; + import static org.mockito.Mockito.doThrow;&#10;  6 &#124; + import static org.mockito.Mockito.never;&#10;  7 &#124; + import static org.mockito.Mockito.verify;&#10;  8 &#124; + import static org.mockito.Mockito.when;&#10;  9 &#124; + import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;&#10; 10 &#124; + import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;&#10; 11 &#124; + import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;&#10; 12 &#124; + import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;&#10; 13 &#124; + &#10; 14 &#124; + import org.hibernate.ObjectNotFoundException;&#10; 15 &#124; + import org.junit.Before;&#10; 16 &#124; + import org.junit.Test;&#10; 17 &#124; + import org.junit.runner.RunWith;&#10; 18 &#124; + import org.mockito.InjectMocks;&#10; 19 &#124; + import org.mockito.Mock;&#10; 20 &#124; + import org.mockito.junit.MockitoJUnitRunner;&#10; 21 &#124; + import org.openelisglobal.common.action.IActionConstants;&#10; 22 &#124; + import org.openelisglobal.inventory.service.InventoryItemService;&#10; 23 &#124; + import org.openelisglobal.inventory.valueholder.InventoryItem;&#10; 24 &#124; + import org.openelisglobal.login.valueholder.UserSessionData;&#10; 25 &#124; + import org.springframework.http.MediaType;&#10; 26 &#124; + import org.springframework.mock.web.MockHttpSession;&#10; 27 &#124; + import org.springframework.test.web.servlet.MockMvc;&#10; 28 &#124; + import org.springframework.test.web.servlet.setup.MockMvcBuilders;&#10; 29 &#124; + &#10; 30 &#124; + &#64;RunWith(MockitoJUnitRunner.class)&#10; 31 &#124; + public class InventoryItemRestControllerNotFoundTest {&#10; 32 &#124; + &#10; 33 &#124; +     &#64;Mock&#10; 34 &#124; +     private InventoryItemService inventoryItemService;&#10; 35 &#124; + &#10; 36 &#124; +     &#64;InjectMocks&#10; 37 &#124; +     private InventoryItemRestController controller;&#10; 38 &#124; + &#10; 39 &#124; +     private MockMvc mockMvc;&#10; 40 &#124; + &#10; 41 &#124; +     &#64;Before&#10; 42 &#124; +     public void setUp() {&#10; 43 &#124; +         mockMvc = MockMvcBuilders.standaloneSetup(controller).build();&#10; 44 &#124; +     }&#10; 45 &#124; + &#10; 46 &#124; +     &#64;Test&#10; 47 &#124; +     public void getById&#95;returnsOk&#95;whenItemExists() throws Exception {&#10; 48 &#124; +         InventoryItem item = new InventoryItem();&#10; 49 &#124; +         item.setId(42L);&#10; 50 &#124; +         item.setName("Reagent A");&#10; 51 &#124; +         when(inventoryItemService.get(42L)).thenReturn(item);&#10; 52 &#124; + &#10; 53 &#124; +         mockMvc.perform(get("/rest/inventory/items/42")).andExpect(status().isOk())&#10; 54 &#124; +                 .andExpect(jsonPath("$.id").value(42)).andExpect(jsonPath("$.name").value("Reagent A"));&#10; 55 &#124; +     }&#10; 56 &#124; + &#10; 57 &#124; +     &#64;Test&#10; 58 &#124; +     public void getById&#95;returnsNotFound&#95;whenItemDoesNotExist() throws Exception {&#10; 59 &#124; +         when(inventoryItemService.get(999L))&#10; 60 &#124; +                 .thenThrow(new ObjectNotFoundException(999L, InventoryItem.class.getName()));&#10; 61 &#124; + &#10; 62 &#124; +         mockMvc.perform(get("/rest/inventory/items/999")).andExpect(status().isNotFound());&#10; 63 &#124; +     }&#10; 64 &#124; + &#10; 65 &#124; +     &#64;Test&#10; 66 &#124; +     public void getById&#95;returnsBadRequest&#95;whenIdIsNotNumeric() throws Exception {&#10; 67 &#124; +         mockMvc.perform(get("/rest/inventory/items/not-a-number")).andExpect(status().isBadRequest());&#10; 68 &#124; + &#10; 69 &#124; +         verify(inventoryItemService, never()).get(anyLong());&#10; 70 &#124; +     }&#10; 71 &#124; + &#10; 72 &#124; +     &#64;Test&#10; 73 &#124; +     public void update&#95;returnsNotFound&#95;whenItemDoesNotExist() throws Exception {&#10; 74 &#124; +         when(inventoryItemService.get(999L))&#10; 75 &#124; +                 .thenThrow(new ObjectNotFoundException(999L, InventoryItem.class.getName()));&#10; 76 &#124; + &#10; 77 &#124; +         mockMvc.perform(put("/rest/inventory/items/999").contentType(MediaType.APPLICATION&#95;JSON)&#10; 78 &#124; +                 .content("{&#92;"name&#92;"&#58;&#92;"Updated Item&#92;"}")).andExpect(status().isNotFound());&#10; 79 &#124; +     }&#10; 80 &#124; + &#10; 81 &#124; +     &#64;Test&#10; 82 &#124; +     public void update&#95;returnsBadRequest&#95;whenIdIsNotNumeric() throws Exception {&#10; 83 &#124; +         mockMvc.perform(put("/rest/inventory/items/not-a-number").contentType(MediaType.APPLICATION&#95;JSON)&#10; 84 &#124; +                 .content("{&#92;"name&#92;"&#58;&#92;"Updated Item&#92;"}")).andExpect(status().isBadRequest());&#10; 85 &#124; + &#10; 86 &#124; +         verify(inventoryItemService, never()).get(anyLong());&#10; 87 &#124; +     }&#10; 88 &#124; + &#10; 89 &#124; +     &#64;Test&#10; 90 &#124; +     public void deactivate&#95;returnsNotFound&#95;whenItemDoesNotExist() throws Exception {&#10; 91 &#124; +         doThrow(new ObjectNotFoundException(999L, InventoryItem.class.getName())).when(inventoryItemService)&#10; 92 &#124; +                 .deactivateItem(999L, "7");&#10; 93 &#124; + &#10; 94 &#124; +         mockMvc.perform(put("/rest/inventory/items/999/deactivate").session(sessionWithUser(7)))&#10; 95 &#124; +                 .andExpect(status().isNotFound());&#10; 96 &#124; +     }&#10; 97 &#124; + &#10; 98 &#124; +     &#64;Test&#10; 99 &#124; +     public void deactivate&#95;returnsBadRequest&#95;whenIdIsNotNumeric() throws Exception {&#10;100 &#124; +         mockMvc.perform(put("/rest/inventory/items/not-a-number/deactivate").session(sessionWithUser(7)))&#10;101 &#124; +                 .andExpect(status().isBadRequest());&#10;102 &#124; + &#10;103 &#124; +         verify(inventoryItemService, never()).deactivateItem(anyLong(), anyString());&#10;104 &#124; +     }&#10;105 &#124; + &#10;106 &#124; +     &#64;Test&#10;107 &#124; +     public void activate&#95;returnsNotFound&#95;whenItemDoesNotExist() throws Exception {&#10;108 &#124; +         doThrow(new ObjectNotFoundException(999L, InventoryItem.class.getName())).when(inventoryItemService)&#10;109 &#124; +                 .activateItem(999L, "7");&#10;110 &#124; + &#10;111 &#124; +         mockMvc.perform(put("/rest/inventory/items/999/activate").session(sessionWithUser(7)))&#10;112 &#124; +                 .andExpect(status().isNotFound());&#10;113 &#124; +     }&#10;114 &#124; + &#10;115 &#124; +     &#64;Test&#10;116 &#124; +     public void activate&#95;returnsBadRequest&#95;whenIdIsNotNumeric() throws Exception {&#10;117 &#124; +         mockMvc.perform(put("/rest/inventory/items/not-a-number/activate").session(sessionWithUser(7)))&#10;118 &#124; +                 .andExpect(status().isBadRequest());&#10;119 &#124; + &#10;120 &#124; +         verify(inventoryItemService, never()).activateItem(anyLong(), anyString());&#10;121 &#124; +     }&#10;122 &#124; + &#10;123 &#124; +     private static MockHttpSession sessionWithUser(int userId) {&#10;124 &#124; +         UserSessionData usd = new UserSessionData();&#10;125 &#124; +         usd.setSytemUserId(userId);&#10;126 &#124; +         MockHttpSession session = new MockHttpSession();&#10;127 &#124; +         session.setAttribute(IActionConstants.USER&#95;SESSION&#95;DATA, usd);&#10;128 &#124; +         return session;&#10;129 &#124; +     }&#10;130 &#124; + }</pre> |

> **Why this change was made:** This file introduces a new standalone MockMvc unit test suite, `InventoryItemRestControllerNotFoundTest`, to validate error-handling behavior in `InventoryItemRestController`. The test class utilizes Mockito annotations like `@Mock`, `@InjectMocks`, and `MockMvcBuilders.standaloneSetup` to mock the underlying `InventoryItemService` dependency. Concrete test methods verify that interacting with non-existent IDs correctly expects a `404 Not Found` via Hibernate's `ObjectNotFoundException`, while non-numeric IDs return `400 Bad Request` without invoking service methods.

<details>
<summary>View Red/Green Color Diff for <code>src/test/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestControllerNotFoundTest.java</code></summary>

```diff
diff --git a/src/test/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestControllerNotFoundTest.java b/src/test/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestControllerNotFoundTest.java
new file mode 100644
index 00000000000..e231522eafb
--- /dev/null
+++ b/src/test/java/org/openelisglobal/inventory/controller/rest/InventoryItemRestControllerNotFoundTest.java
@@ -0,0 +1,130 @@
+package org.openelisglobal.inventory.controller.rest;
+
+import static org.mockito.ArgumentMatchers.anyLong;
+import static org.mockito.ArgumentMatchers.anyString;
+import static org.mockito.Mockito.doThrow;
+import static org.mockito.Mockito.never;
+import static org.mockito.Mockito.verify;
+import static org.mockito.Mockito.when;
+import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
+import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
+import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
+import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
+
+import org.hibernate.ObjectNotFoundException;
+import org.junit.Before;
+import org.junit.Test;
+import org.junit.runner.RunWith;
+import org.mockito.InjectMocks;
+import org.mockito.Mock;
+import org.mockito.junit.MockitoJUnitRunner;
+import org.openelisglobal.common.action.IActionConstants;
+import org.openelisglobal.inventory.service.InventoryItemService;
+import org.openelisglobal.inventory.valueholder.InventoryItem;
+import org.openelisglobal.login.valueholder.UserSessionData;
+import org.springframework.http.MediaType;
+import org.springframework.mock.web.MockHttpSession;
+import org.springframework.test.web.servlet.MockMvc;
+import org.springframework.test.web.servlet.setup.MockMvcBuilders;
+
+@RunWith(MockitoJUnitRunner.class)
+public class InventoryItemRestControllerNotFoundTest {
+
+    @Mock
+    private InventoryItemService inventoryItemService;
+
+    @InjectMocks
+    private InventoryItemRestController controller;
+
+    private MockMvc mockMvc;
+
+    @Before
+    public void setUp() {
+        mockMvc = MockMvcBuilders.standaloneSetup(controller).build();
+    }
+
+    @Test
+    public void getById_returnsOk_whenItemExists() throws Exception {
+        InventoryItem item = new InventoryItem();
+        item.setId(42L);
+        item.setName("Reagent A");
+        when(inventoryItemService.get(42L)).thenReturn(item);
+
+        mockMvc.perform(get("/rest/inventory/items/42")).andExpect(status().isOk())
+                .andExpect(jsonPath("$.id").value(42)).andExpect(jsonPath("$.name").value("Reagent A"));
+    }
+
+    @Test
+    public void getById_returnsNotFound_whenItemDoesNotExist() throws Exception {
+        when(inventoryItemService.get(999L))
+                .thenThrow(new ObjectNotFoundException(999L, InventoryItem.class.getName()));
+
+        mockMvc.perform(get("/rest/inventory/items/999")).andExpect(status().isNotFound());
+    }
+
+    @Test
+    public void getById_returnsBadRequest_whenIdIsNotNumeric() throws Exception {
+        mockMvc.perform(get("/rest/inventory/items/not-a-number")).andExpect(status().isBadRequest());
+
+        verify(inventoryItemService, never()).get(anyLong());
+    }
+
+    @Test
+    public void update_returnsNotFound_whenItemDoesNotExist() throws Exception {
+        when(inventoryItemService.get(999L))
+                .thenThrow(new ObjectNotFoundException(999L, InventoryItem.class.getName()));
+
+        mockMvc.perform(put("/rest/inventory/items/999").contentType(MediaType.APPLICATION_JSON)
+                .content("{\"name\":\"Updated Item\"}")).andExpect(status().isNotFound());
+    }
+
+    @Test
+    public void update_returnsBadRequest_whenIdIsNotNumeric() throws Exception {
+        mockMvc.perform(put("/rest/inventory/items/not-a-number").contentType(MediaType.APPLICATION_JSON)
+                .content("{\"name\":\"Updated Item\"}")).andExpect(status().isBadRequest());
+
+        verify(inventoryItemService, never()).get(anyLong());
+    }
+
+    @Test
+    public void deactivate_returnsNotFound_whenItemDoesNotExist() throws Exception {
+        doThrow(new ObjectNotFoundException(999L, InventoryItem.class.getName())).when(inventoryItemService)
+                .deactivateItem(999L, "7");
+
+        mockMvc.perform(put("/rest/inventory/items/999/deactivate").session(sessionWithUser(7)))
+                .andExpect(status().isNotFound());
+    }
+
+    @Test
+    public void deactivate_returnsBadRequest_whenIdIsNotNumeric() throws Exception {
+        mockMvc.perform(put("/rest/inventory/items/not-a-number/deactivate").session(sessionWithUser(7)))
+                .andExpect(status().isBadRequest());
+
+        verify(inventoryItemService, never()).deactivateItem(anyLong(), anyString());
+    }
+
+    @Test
+    public void activate_returnsNotFound_whenItemDoesNotExist() throws Exception {
+        doThrow(new ObjectNotFoundException(999L, InventoryItem.class.getName())).when(inventoryItemService)
+                .activateItem(999L, "7");
+
+        mockMvc.perform(put("/rest/inventory/items/999/activate").session(sessionWithUser(7)))
+                .andExpect(status().isNotFound());
+    }
+
+    @Test
+    public void activate_returnsBadRequest_whenIdIsNotNumeric() throws Exception {
+        mockMvc.perform(put("/rest/inventory/items/not-a-number/activate").session(sessionWithUser(7)))
+                .andExpect(status().isBadRequest());
+
+        verify(inventoryItemService, never()).activateItem(anyLong(), anyString());
+    }
+
+    private static MockHttpSession sessionWithUser(int userId) {
+        UserSessionData usd = new UserSessionData();
+        usd.setSytemUserId(userId);
+        MockHttpSession session = new MockHttpSession();
+        session.setAttribute(IActionConstants.USER_SESSION_DATA, usd);
+        return session;
+    }
+}
```

</details>

### `src/test/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestControllerTest.java` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,63 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="java"> 1 &#124; + package org.openelisglobal.inventory.controller.rest;&#10; 2 &#124; + &#10; 3 &#124; + import static org.mockito.ArgumentMatchers.anyLong;&#10; 4 &#124; + import static org.mockito.Mockito.never;&#10; 5 &#124; + import static org.mockito.Mockito.verify;&#10; 6 &#124; + import static org.mockito.Mockito.when;&#10; 7 &#124; + import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;&#10; 8 &#124; + import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;&#10; 9 &#124; + import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;&#10;10 &#124; + &#10;11 &#124; + import org.hibernate.ObjectNotFoundException;&#10;12 &#124; + import org.junit.Before;&#10;13 &#124; + import org.junit.Test;&#10;14 &#124; + import org.junit.runner.RunWith;&#10;15 &#124; + import org.mockito.InjectMocks;&#10;16 &#124; + import org.mockito.Mock;&#10;17 &#124; + import org.mockito.junit.MockitoJUnitRunner;&#10;18 &#124; + import org.openelisglobal.inventory.service.InventoryTransactionService;&#10;19 &#124; + import org.openelisglobal.inventory.valueholder.InventoryTransaction;&#10;20 &#124; + import org.springframework.test.web.servlet.MockMvc;&#10;21 &#124; + import org.springframework.test.web.servlet.setup.MockMvcBuilders;&#10;22 &#124; + &#10;23 &#124; + &#64;RunWith(MockitoJUnitRunner.class)&#10;24 &#124; + public class InventoryTransactionRestControllerTest {&#10;25 &#124; + &#10;26 &#124; +     &#64;Mock&#10;27 &#124; +     private InventoryTransactionService transactionService;&#10;28 &#124; + &#10;29 &#124; +     &#64;InjectMocks&#10;30 &#124; +     private InventoryTransactionRestController controller;&#10;31 &#124; + &#10;32 &#124; +     private MockMvc mockMvc;&#10;33 &#124; + &#10;34 &#124; +     &#64;Before&#10;35 &#124; +     public void setUp() {&#10;36 &#124; +         mockMvc = MockMvcBuilders.standaloneSetup(controller).build();&#10;37 &#124; +     }&#10;38 &#124; + &#10;39 &#124; +     &#64;Test&#10;40 &#124; +     public void getById&#95;returnsOk&#95;whenTransactionExists() throws Exception {&#10;41 &#124; +         InventoryTransaction transaction = new InventoryTransaction();&#10;42 &#124; +         transaction.setId(15L);&#10;43 &#124; +         when(transactionService.get(15L)).thenReturn(transaction);&#10;44 &#124; + &#10;45 &#124; +         mockMvc.perform(get("/rest/inventory/transactions/15")).andExpect(status().isOk())&#10;46 &#124; +                 .andExpect(jsonPath("$.id").value(15));&#10;47 &#124; +     }&#10;48 &#124; + &#10;49 &#124; +     &#64;Test&#10;50 &#124; +     public void getById&#95;returnsNotFound&#95;whenTransactionDoesNotExist() throws Exception {&#10;51 &#124; +         when(transactionService.get(999L))&#10;52 &#124; +                 .thenThrow(new ObjectNotFoundException(999L, InventoryTransaction.class.getName()));&#10;53 &#124; + &#10;54 &#124; +         mockMvc.perform(get("/rest/inventory/transactions/999")).andExpect(status().isNotFound());&#10;55 &#124; +     }&#10;56 &#124; + &#10;57 &#124; +     &#64;Test&#10;58 &#124; +     public void getById&#95;returnsBadRequest&#95;whenIdIsNotNumeric() throws Exception {&#10;59 &#124; +         mockMvc.perform(get("/rest/inventory/transactions/not-a-number")).andExpect(status().isBadRequest());&#10;60 &#124; + &#10;61 &#124; +         verify(transactionService, never()).get(anyLong());&#10;62 &#124; +     }&#10;63 &#124; + }</pre> |

> **Why this change was made:** A new standalone MockMvc unit test class, `InventoryTransactionRestControllerTest`, was added to verify the proper handling of HTTP status codes in `InventoryTransactionRestController`. The test suite explicitly mocks success cases returning `200 OK`, missing records throwing Hibernate's `ObjectNotFoundException` to yield `404 Not Found`, and non-numeric ID strings triggering `400 Bad Request` without invoking the underlying service layer. This approach ensures robust regression coverage for exception handling patterns across inventory REST endpoints without requiring a full Spring container context.

<details>
<summary>View Red/Green Color Diff for <code>src/test/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestControllerTest.java</code></summary>

```diff
diff --git a/src/test/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestControllerTest.java b/src/test/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestControllerTest.java
new file mode 100644
index 00000000000..865aae45738
--- /dev/null
+++ b/src/test/java/org/openelisglobal/inventory/controller/rest/InventoryTransactionRestControllerTest.java
@@ -0,0 +1,63 @@
+package org.openelisglobal.inventory.controller.rest;
+
+import static org.mockito.ArgumentMatchers.anyLong;
+import static org.mockito.Mockito.never;
+import static org.mockito.Mockito.verify;
+import static org.mockito.Mockito.when;
+import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
+import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
+import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
+
+import org.hibernate.ObjectNotFoundException;
+import org.junit.Before;
+import org.junit.Test;
+import org.junit.runner.RunWith;
+import org.mockito.InjectMocks;
+import org.mockito.Mock;
+import org.mockito.junit.MockitoJUnitRunner;
+import org.openelisglobal.inventory.service.InventoryTransactionService;
+import org.openelisglobal.inventory.valueholder.InventoryTransaction;
+import org.springframework.test.web.servlet.MockMvc;
+import org.springframework.test.web.servlet.setup.MockMvcBuilders;
+
+@RunWith(MockitoJUnitRunner.class)
+public class InventoryTransactionRestControllerTest {
+
+    @Mock
+    private InventoryTransactionService transactionService;
+
+    @InjectMocks
+    private InventoryTransactionRestController controller;
+
+    private MockMvc mockMvc;
+
+    @Before
+    public void setUp() {
+        mockMvc = MockMvcBuilders.standaloneSetup(controller).build();
+    }
+
+    @Test
+    public void getById_returnsOk_whenTransactionExists() throws Exception {
+        InventoryTransaction transaction = new InventoryTransaction();
+        transaction.setId(15L);
+        when(transactionService.get(15L)).thenReturn(transaction);
+
+        mockMvc.perform(get("/rest/inventory/transactions/15")).andExpect(status().isOk())
+                .andExpect(jsonPath("$.id").value(15));
+    }
+
+    @Test
+    public void getById_returnsNotFound_whenTransactionDoesNotExist() throws Exception {
+        when(transactionService.get(999L))
+                .thenThrow(new ObjectNotFoundException(999L, InventoryTransaction.class.getName()));
+
+        mockMvc.perform(get("/rest/inventory/transactions/999")).andExpect(status().isNotFound());
+    }
+
+    @Test
+    public void getById_returnsBadRequest_whenIdIsNotNumeric() throws Exception {
+        mockMvc.perform(get("/rest/inventory/transactions/not-a-number")).andExpect(status().isBadRequest());
+
+        verify(transactionService, never()).get(anyLong());
+    }
+}
```

</details>

### `src/test/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestControllerTest.java` (Added)

#### Hunk 1 of 1 (`@@ -0,0 +1,63 @@`)

| Before (Base) | After (Merged) |
| :--- | :--- |
| <pre lang="java">&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;&#10;&#32;</pre> | <pre lang="java"> 1 &#124; + package org.openelisglobal.inventory.controller.rest;&#10; 2 &#124; + &#10; 3 &#124; + import static org.mockito.ArgumentMatchers.anyLong;&#10; 4 &#124; + import static org.mockito.Mockito.never;&#10; 5 &#124; + import static org.mockito.Mockito.verify;&#10; 6 &#124; + import static org.mockito.Mockito.when;&#10; 7 &#124; + import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;&#10; 8 &#124; + import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;&#10; 9 &#124; + import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;&#10;10 &#124; + &#10;11 &#124; + import org.hibernate.ObjectNotFoundException;&#10;12 &#124; + import org.junit.Before;&#10;13 &#124; + import org.junit.Test;&#10;14 &#124; + import org.junit.runner.RunWith;&#10;15 &#124; + import org.mockito.InjectMocks;&#10;16 &#124; + import org.mockito.Mock;&#10;17 &#124; + import org.mockito.junit.MockitoJUnitRunner;&#10;18 &#124; + import org.openelisglobal.inventory.service.InventoryUsageService;&#10;19 &#124; + import org.openelisglobal.inventory.valueholder.InventoryUsage;&#10;20 &#124; + import org.springframework.test.web.servlet.MockMvc;&#10;21 &#124; + import org.springframework.test.web.servlet.setup.MockMvcBuilders;&#10;22 &#124; + &#10;23 &#124; + &#64;RunWith(MockitoJUnitRunner.class)&#10;24 &#124; + public class InventoryUsageRestControllerTest {&#10;25 &#124; + &#10;26 &#124; +     &#64;Mock&#10;27 &#124; +     private InventoryUsageService usageService;&#10;28 &#124; + &#10;29 &#124; +     &#64;InjectMocks&#10;30 &#124; +     private InventoryUsageRestController controller;&#10;31 &#124; + &#10;32 &#124; +     private MockMvc mockMvc;&#10;33 &#124; + &#10;34 &#124; +     &#64;Before&#10;35 &#124; +     public void setUp() {&#10;36 &#124; +         mockMvc = MockMvcBuilders.standaloneSetup(controller).build();&#10;37 &#124; +     }&#10;38 &#124; + &#10;39 &#124; +     &#64;Test&#10;40 &#124; +     public void getById&#95;returnsOk&#95;whenUsageExists() throws Exception {&#10;41 &#124; +         InventoryUsage usage = new InventoryUsage();&#10;42 &#124; +         usage.setId(27L);&#10;43 &#124; +         when(usageService.get(27L)).thenReturn(usage);&#10;44 &#124; + &#10;45 &#124; +         mockMvc.perform(get("/rest/inventory/usage/27")).andExpect(status().isOk())&#10;46 &#124; +                 .andExpect(jsonPath("$.id").value(27));&#10;47 &#124; +     }&#10;48 &#124; + &#10;49 &#124; +     &#64;Test&#10;50 &#124; +     public void getById&#95;returnsNotFound&#95;whenUsageDoesNotExist() throws Exception {&#10;51 &#124; +         when(usageService.get(999L))&#10;52 &#124; +                 .thenThrow(new ObjectNotFoundException(999L, InventoryUsage.class.getName()));&#10;53 &#124; + &#10;54 &#124; +         mockMvc.perform(get("/rest/inventory/usage/999")).andExpect(status().isNotFound());&#10;55 &#124; +     }&#10;56 &#124; + &#10;57 &#124; +     &#64;Test&#10;58 &#124; +     public void getById&#95;returnsBadRequest&#95;whenIdIsNotNumeric() throws Exception {&#10;59 &#124; +         mockMvc.perform(get("/rest/inventory/usage/not-a-number")).andExpect(status().isBadRequest());&#10;60 &#124; + &#10;61 &#124; +         verify(usageService, never()).get(anyLong());&#10;62 &#124; +     }&#10;63 &#124; + }</pre> |

> **Why this change was made:** A new standalone MockMvc unit test class, `InventoryUsageRestControllerTest`, was added to validate HTTP status code responses for the `InventoryUsageRestController` endpoints. The tests mock `InventoryUsageService` behavior to simulate a successful lookup returning 200 OK, an `ObjectNotFoundException` throwing a 404 Not Found, and a non-numeric identifier correctly short-circuiting service calls to return a 400 Bad Request. This approach was chosen to ensure reliable coverage of edge cases and prevent regressions where invalid or missing resource IDs inadvertently triggered 500 Internal Server Errors.

<details>
<summary>View Red/Green Color Diff for <code>src/test/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestControllerTest.java</code></summary>

```diff
diff --git a/src/test/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestControllerTest.java b/src/test/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestControllerTest.java
new file mode 100644
index 00000000000..f29ee415153
--- /dev/null
+++ b/src/test/java/org/openelisglobal/inventory/controller/rest/InventoryUsageRestControllerTest.java
@@ -0,0 +1,63 @@
+package org.openelisglobal.inventory.controller.rest;
+
+import static org.mockito.ArgumentMatchers.anyLong;
+import static org.mockito.Mockito.never;
+import static org.mockito.Mockito.verify;
+import static org.mockito.Mockito.when;
+import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
+import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
+import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
+
+import org.hibernate.ObjectNotFoundException;
+import org.junit.Before;
+import org.junit.Test;
+import org.junit.runner.RunWith;
+import org.mockito.InjectMocks;
+import org.mockito.Mock;
+import org.mockito.junit.MockitoJUnitRunner;
+import org.openelisglobal.inventory.service.InventoryUsageService;
+import org.openelisglobal.inventory.valueholder.InventoryUsage;
+import org.springframework.test.web.servlet.MockMvc;
+import org.springframework.test.web.servlet.setup.MockMvcBuilders;
+
+@RunWith(MockitoJUnitRunner.class)
+public class InventoryUsageRestControllerTest {
+
+    @Mock
+    private InventoryUsageService usageService;
+
+    @InjectMocks
+    private InventoryUsageRestController controller;
+
+    private MockMvc mockMvc;
+
+    @Before
+    public void setUp() {
+        mockMvc = MockMvcBuilders.standaloneSetup(controller).build();
+    }
+
+    @Test
+    public void getById_returnsOk_whenUsageExists() throws Exception {
+        InventoryUsage usage = new InventoryUsage();
+        usage.setId(27L);
+        when(usageService.get(27L)).thenReturn(usage);
+
+        mockMvc.perform(get("/rest/inventory/usage/27")).andExpect(status().isOk())
+                .andExpect(jsonPath("$.id").value(27));
+    }
+
+    @Test
+    public void getById_returnsNotFound_whenUsageDoesNotExist() throws Exception {
+        when(usageService.get(999L))
+                .thenThrow(new ObjectNotFoundException(999L, InventoryUsage.class.getName()));
+
+        mockMvc.perform(get("/rest/inventory/usage/999")).andExpect(status().isNotFound());
+    }
+
+    @Test
+    public void getById_returnsBadRequest_whenIdIsNotNumeric() throws Exception {
+        mockMvc.perform(get("/rest/inventory/usage/not-a-number")).andExpect(status().isBadRequest());
+
+        verify(usageService, never()).get(anyLong());
+    }
+}
```

</details>

## Verbatim Discussion Thread

**[Review - COMMENTED] @kansalshivam:** *(2026-12-19T10:38:29Z)*

The 404 and 400 handling looks right, I read the code but haven't run it. `/{id}/deactivate` and `/{id}/activate` in `InventoryItemRestController` load the item the same way, so an unknown id there still returns 500. Could you add the same two catches?

---

**[PR Comment] @YugSurana:** *(2026-12-19T20:07:17Z)*

@kansalshivam Good catch — thanks! Added the same `NumberFormatException` (400) and `ObjectNotFoundException` (404) catches to `/{id}/deactivate` and `/{id}/activate` in `InventoryItemRestController`, along with unit tests for both endpoints in `InventoryItemRestControllerNotFoundTest` (in a4eb8b408). All 15 unit tests and Spotless checks pass.

---

**[Review - APPROVED] @mozzy11:** *(2026-12-19T23:27:24Z)*

Thanks @YugSurana, this matches `InventoryLotRestController.getById` and covers all three controllers.

On a stack built from this branch with develop: `GET /rest/inventory/items/abc` answered 400; `items/999999`, an update of item 999999, `transactions/999999` and `usage/999999` answered 404.

With develop's controllers under the new tests, 12 of them fail (500 where 400 or 404 is expected); here they all pass.


---

**[Review - APPROVED] @kansalshivam:** *(2026-12-20T09:27:51Z)*

Thanks @YugSurana, both endpoints now answer 404 and 400, and the service passes the missing item error through. I read the code, I haven't run it.

---

**[PR Comment] @YugSurana:** *(2026-12-20T14:51:42Z)*

@kansalshivam can we merge this then

---

**[PR Comment] @kansalshivam:** *(2026-12-21T10:42:32Z)*

i can't merge, that has to be a maintainer. it's approved and the checks are green, so nothing left on your side
