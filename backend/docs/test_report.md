# ContentFlow API - test report

Cases recorded: **168**  |  Passed: **167**  |  Failed: **1**

Each case lists the request that was sent, what we expected and what the API actually returned.

## Cases where actual output differed from expected

- **TC-024** GET /api/v1/me - ES256 token signed with the project's signing key is accepted (JWKS verification)

## All cases

### TC-001 - The piece log lists generation, edit and approval with user, action and version  `PASS`
- **API:** `GET /api/v1/content/{piece_id}/activity`  |  **User story:** US13
- **Input:** as Dave BrandManager (dave); path /api/v1/content/1/activity
- **Expected:** HTTP 200; 0.action = "generated"; 0.user_name = "Bob Creator"; 0.version_no = 1; 1.action = "edited"; 1.version_no = 2; 1.user_name = "Bob Creator"; 2.action = "approved"; 2.user_name = "Carol Reviewer"; 2.version_no = 2; 2.created_at = <present>
- **Actual:** HTTP 200 [{"id": 8, "campaign_id": 1, "piece_id": 1, "user_id": "380791df-e749-4a4c-b3e8-e53b605f856b", "user_name": "Bob Creator", "action": "generated", "version_no": 1, "detail": {"platform": "blog", "job_id": 1}, "created_at": "2026-11-27T18:52:15.278783"}, {"id": 12, "campaign_id": 1, "piece_id": 1, "user_id": "380791df-e749-4a4c-b3e8-e53b605f856b", "user_name": "Bob Creator", "action": "edited", "version_no": 2, "detail ...(truncated)

### TC-002 - Change-request notes and regenerations are logged  `PASS`
- **API:** `GET /api/v1/content/{piece_id}/activity`  |  **User story:** US13, US9
- **Input:** as Bob Creator (bob); path /api/v1/content/3/activity
- **Expected:** HTTP 200; 1.action = "changes_requested"; 1.detail.feedback = "Stronger CTA please."; 1.version_no = 1; 2.action = "regenerated"; 2.version_no = 2
- **Actual:** HTTP 200 [{"id": 10, "campaign_id": 1, "piece_id": 3, "user_id": "c4c78c32-1011-4414-9d8b-4fa27eab245b", "user_name": "Bob Creator", "action": "generated", "version_no": 1, "detail": {"platform": "facebook", "job_id": 1}, "created_at": "2026-11-27T18:52:15.419900"}, {"id": 12, "campaign_id": 1, "piece_id": 3, "user_id": "0b1484c7-940f-4a15-b250-7f5d0fe10cad", "user_name": "Carol Reviewer", "action": "changes_requested", "vers ...(truncated)

### TC-003 - The rejection and its reason are logged  `PASS`
- **API:** `GET /api/v1/content/{piece_id}/activity`  |  **User story:** US13, US8
- **Input:** as Bob Creator (bob); path /api/v1/content/1/activity
- **Expected:** HTTP 200; 1.action = "rejected"; 1.detail.reason = "Not suitable for our audience."
- **Actual:** HTTP 200 [{"id": 8, "campaign_id": 1, "piece_id": 1, "user_id": "f2574a13-2ad9-4485-a100-923a236c1670", "user_name": "Bob Creator", "action": "generated", "version_no": 1, "detail": {"platform": "blog", "job_id": 1}, "created_at": "2026-11-27T18:52:15.493745"}, {"id": 12, "campaign_id": 1, "piece_id": 1, "user_id": "1dc9eb6f-9c4f-4c7c-af23-b3ac955e7cbb", "user_name": "Carol Reviewer", "action": "rejected", "version_no": 1, "d ...(truncated)

### TC-004 - Outsider gets 404 for a piece's log  `PASS`
- **API:** `GET /api/v1/content/{piece_id}/activity`  |  **User story:** US13
- **Input:** as Eve Outsider (eve); path /api/v1/content/1/activity
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Content piece not found.", "code": "NOT_FOUND"}

### TC-005 - Owner sees the campaign log, newest first  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/activity`  |  **User story:** US13
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/activity
- **Expected:** HTTP 200; 0.action = "approved"; 0.user_name = "Carol Reviewer"
- **Actual:** HTTP 200 [{"id": 12, "campaign_id": 1, "piece_id": 1, "user_id": "0b81f113-8231-4ce2-b853-cada2438e89c", "user_name": "Carol Reviewer", "action": "approved", "version_no": 1, "detail": null, "created_at": "2026-11-27T18:52:15.693219"}, {"id": 11, "campaign_id": 1, "piece_id": 4, "user_id": "6c1c7cef-76aa-4052-b6f4-de69531719ff", "user_name": "Bob Creator", "action": "generated", "version_no": 1, "detail": {"platform": "instag ...(truncated)

### TC-006 - Creators cannot read the campaign-wide log  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/activity`  |  **User story:** US13
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/activity
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: owner.", "code": "FORBIDDEN"}

### TC-007 - A global admin can read any campaign's log  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/activity`  |  **User story:** US13
- **Input:** as Eve Outsider (eve); path /api/v1/campaigns/1/activity
- **Expected:** HTTP 200; 0.action = <present>
- **Actual:** HTTP 200 [{"id": 11, "campaign_id": 1, "piece_id": 4, "user_id": "bb700d6a-e988-4ce8-9240-c036af15fb98", "user_name": "Bob Creator", "action": "generated", "version_no": 1, "detail": {"platform": "instagram", "job_id": 1}, "created_at": "2026-11-27T18:52:15.826383"}, {"id": 10, "campaign_id": 1, "piece_id": 3, "user_id": "bb700d6a-e988-4ce8-9240-c036af15fb98", "user_name": "Bob Creator", "action": "generated", "version_no": 1 ...(truncated)

### TC-008 - Admin asking for a campaign that does not exist gets 404  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/activity`  |  **User story:** US13
- **Input:** as Eve Outsider (eve); path /api/v1/campaigns/9999/activity
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Campaign not found.", "code": "NOT_FOUND"}

### TC-009 - There is no way to modify or delete log entries  `PASS`
- **API:** `DELETE /api/v1/content/1/activity`  |  **User story:** US13
- **Input:** as Alice Owner (alice); path /api/v1/content/1/activity
- **Expected:** HTTP 405; code = "METHOD_NOT_ALLOWED"
- **Actual:** HTTP 405 {"detail": "Method Not Allowed", "code": "METHOD_NOT_ALLOWED"}

### TC-010 - There is no way to modify or delete log entries  `PASS`
- **API:** `POST /api/v1/content/1/activity`  |  **User story:** US13
- **Input:** as Alice Owner (alice); path /api/v1/content/1/activity; body {"action": "x"}
- **Expected:** HTTP 405; code = "METHOD_NOT_ALLOWED"
- **Actual:** HTTP 405 {"detail": "Method Not Allowed", "code": "METHOD_NOT_ALLOWED"}

### TC-011 - Request without a bearer token is rejected  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as no token; path /api/v1/me
- **Expected:** HTTP 401; code = "UNAUTHORIZED"; detail = "Missing bearer token."
- **Actual:** HTTP 401 {"detail": "Missing bearer token.", "code": "UNAUTHORIZED"}

### TC-012 - Malformed token is rejected  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as custom token; path /api/v1/me
- **Expected:** HTTP 401; code = "UNAUTHORIZED"; detail = "Invalid token."
- **Actual:** HTTP 401 {"detail": "Invalid token.", "code": "UNAUTHORIZED"}

### TC-013 - Expired token is rejected  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as custom token; path /api/v1/me
- **Expected:** HTTP 401; code = "UNAUTHORIZED"; detail = "Token has expired."
- **Actual:** HTTP 401 {"detail": "Token has expired.", "code": "UNAUTHORIZED"}

### TC-014 - Token signed with a different secret (forged) is rejected  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as custom token; path /api/v1/me
- **Expected:** HTTP 401; code = "UNAUTHORIZED"; detail = "Invalid token."
- **Actual:** HTTP 401 {"detail": "Invalid token.", "code": "UNAUTHORIZED"}

### TC-015 - Token for a different audience is rejected  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as custom token; path /api/v1/me
- **Expected:** HTTP 401; code = "UNAUTHORIZED"
- **Actual:** HTTP 401 {"detail": "Invalid token.", "code": "UNAUTHORIZED"}

### TC-016 - Unsigned token (alg=none) is rejected  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as custom token; path /api/v1/me
- **Expected:** HTTP 401; code = "UNAUTHORIZED"; detail = "Token algorithm not accepted."
- **Actual:** HTTP 401 {"detail": "Token algorithm not accepted.", "code": "UNAUTHORIZED"}

### TC-017 - First authenticated call creates the profile from the token claims  `PASS`
- **API:** `GET /api/v1/me`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/me
- **Expected:** HTTP 200; name = "Alice Owner"; email = "alice@example.com"; role = "user"; id = "d43a8338-4040-4c96-8f77-565816ff1a6c"
- **Actual:** HTTP 200 {"id": "d43a8338-4040-4c96-8f77-565816ff1a6c", "name": "Alice Owner", "email": "alice@example.com", "role": "user"}

### TC-018 - Name falls back to the email prefix when the token has no name  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as custom token; path /api/v1/me
- **Expected:** HTTP 200; name = "bob"; email = "bob@example.com"
- **Actual:** HTTP 200 {"id": "b835ea1e-cfc6-41d8-9666-1ef111610463", "name": "bob", "email": "bob@example.com", "role": "user"}

### TC-019 - Token of an unknown user without an email claim is rejected  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as custom token; path /api/v1/me
- **Expected:** HTTP 401; code = "UNAUTHORIZED"; detail = "Token has no email claim."
- **Actual:** HTTP 401 {"detail": "Token has no email claim.", "code": "UNAUTHORIZED"}

### TC-020 - Disabled account gets 403  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as Alice Owner (alice); path /api/v1/me
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This account is disabled.", "code": "FORBIDDEN"}

### TC-021 - Health check works without a token and reports the database  `PASS`
- **API:** `GET /api/v1/health`
- **Input:** as no token; path /api/v1/health
- **Expected:** HTTP 200; status = "ok"; database = true
- **Actual:** HTTP 200 {"status": "ok", "database": true}

### TC-022 - Unknown URL returns the standard error body  `PASS`
- **API:** `GET /api/v1/nope`
- **Input:** as Alice Owner (alice); path /api/v1/nope
- **Expected:** HTTP 404; code = "NOT_FOUND"; detail = <present>
- **Actual:** HTTP 404 {"detail": "Not Found", "code": "NOT_FOUND"}

### TC-023 - Wrong HTTP method returns 405 in the standard error body  `PASS`
- **API:** `PUT /api/v1/me`
- **Input:** as Alice Owner (alice); path /api/v1/me
- **Expected:** HTTP 405; code = "METHOD_NOT_ALLOWED"
- **Actual:** HTTP 405 {"detail": "Method Not Allowed", "code": "METHOD_NOT_ALLOWED"}

### TC-024 - ES256 token signed with the project's signing key is accepted (JWKS verification)  `FAIL`
- **API:** `GET /api/v1/me`
- **Input:** as custom token; path /api/v1/me
- **Expected:** HTTP 200; email = "alice@example.com"
- **Actual:** HTTP 401 {"detail": "Invalid token.", "code": "UNAUTHORIZED"}

### TC-025 - ES256 token signed with a different key (same key id) is rejected  `PASS`
- **API:** `GET /api/v1/me`
- **Input:** as custom token; path /api/v1/me
- **Expected:** HTTP 401; code = "UNAUTHORIZED"
- **Actual:** HTTP 401 {"detail": "Invalid token.", "code": "UNAUTHORIZED"}

### TC-026 - Create a brand with tone, preferred and avoided terms  `PASS`
- **API:** `POST /api/v1/brands`  |  **User story:** US5
- **Input:** as Alice Owner (alice); path /api/v1/brands; body {"name": "Acme Tea", "tone": "friendly and calm", "preferred_terms": ["handpicked"], "avoided_terms": ["cheap"]}
- **Expected:** HTTP 201; name = "Acme Tea"; tone = "friendly and calm"; preferred_terms = ["handpicked"]; avoided_terms = ["cheap"]; owner_id = "e9ee6a91-0753-47a3-accb-840f87937e72"
- **Actual:** HTTP 201 {"id": 1, "owner_id": "e9ee6a91-0753-47a3-accb-840f87937e72", "name": "Acme Tea", "tone": "friendly and calm", "preferred_terms": ["handpicked"], "avoided_terms": ["cheap"], "updated_by": "e9ee6a91-0753-47a3-accb-840f87937e72", "created_at": "2026-11-27T18:52:17.229407Z", "updated_at": "2026-11-27T18:52:17.229410Z"}

### TC-027 - Brand without tone is rejected  `PASS`
- **API:** `POST /api/v1/brands`  |  **User story:** US5
- **Input:** as Alice Owner (alice); path /api/v1/brands; body {"name": "No Tone"}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "tone"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "tone", "message": "Field required"}]}

### TC-028 - Brand with a whitespace-only name is rejected  `PASS`
- **API:** `POST /api/v1/brands`  |  **User story:** US5
- **Input:** as Alice Owner (alice); path /api/v1/brands; body {"name": "   ", "tone": "calm"}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "name"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "name", "message": "String should have at least 1 character"}]}

### TC-029 - Same owner cannot create two brands with one name  `PASS`
- **API:** `POST /api/v1/brands`  |  **User story:** US5
- **Input:** as Alice Owner (alice); path /api/v1/brands; body {"name": "Acme Tea", "tone": "friendly and calm", "preferred_terms": ["handpicked"], "avoided_terms": ["cheap"]}
- **Expected:** HTTP 409; code = "DUPLICATE"
- **Actual:** HTTP 409 {"detail": "You already have a brand with this name.", "code": "DUPLICATE"}

### TC-030 - Blank and repeated terms are dropped from the term lists  `PASS`
- **API:** `POST /api/v1/brands`  |  **User story:** US5
- **Input:** as Alice Owner (alice); path /api/v1/brands; body {"name": "Acme Tea", "tone": "friendly and calm", "preferred_terms": [" organic ", "", "organic", "local"], "avoided_terms": ["cheap"]}
- **Expected:** HTTP 201; preferred_terms = ["organic", "local"]
- **Actual:** HTTP 201 {"id": 1, "owner_id": "54dbc042-54e7-4ce3-a749-12372ab02815", "name": "Acme Tea", "tone": "friendly and calm", "preferred_terms": ["organic", "local"], "avoided_terms": ["cheap"], "updated_by": "54dbc042-54e7-4ce3-a749-12372ab02815", "created_at": "2026-11-27T18:52:17.312086Z", "updated_at": "2026-11-27T18:52:17.312087Z"}

### TC-031 - Owner and campaign members see the brand; an outsider sees none  `PASS`
- **API:** `GET /api/v1/brands`  |  **User story:** US5, US11
- **Input:** as Bob Creator (bob); path /api/v1/brands
- **Expected:** HTTP 200; 0.name = "GreenLeaf Organics"
- **Actual:** HTTP 200 [{"id": 1, "owner_id": "c71727ed-8dc6-4da7-955f-210fef78a383", "name": "GreenLeaf Organics", "tone": "warm, practical, no jargon", "preferred_terms": ["organic", "sustainable"], "avoided_terms": ["cheap", "chemical"], "updated_by": "c71727ed-8dc6-4da7-955f-210fef78a383", "created_at": "2026-11-27T18:52:17.345863", "updated_at": "2026-11-27T18:52:17.345865"}]

### TC-032 - Owner and campaign members see the brand; an outsider sees none  `PASS`
- **API:** `GET /api/v1/brands`  |  **User story:** US5, US11
- **Input:** as Eve Outsider (eve); path /api/v1/brands
- **Expected:** HTTP 200; response body == []
- **Actual:** HTTP 200 []

### TC-033 - Outsider gets 404 for someone else's brand  `PASS`
- **API:** `GET /api/v1/brands/{brand_id}`  |  **User story:** US5
- **Input:** as Eve Outsider (eve); path /api/v1/brands/1
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Brand not found.", "code": "NOT_FOUND"}

### TC-034 - Campaign member can read the brand guidelines  `PASS`
- **API:** `GET /api/v1/brands/{brand_id}`  |  **User story:** US5
- **Input:** as Carol Reviewer (carol); path /api/v1/brands/1
- **Expected:** HTTP 200; name = "GreenLeaf Organics"
- **Actual:** HTTP 200 {"id": 1, "owner_id": "87998511-cb00-43ae-a992-b5a757464731", "name": "GreenLeaf Organics", "tone": "warm, practical, no jargon", "preferred_terms": ["organic", "sustainable"], "avoided_terms": ["cheap", "chemical"], "updated_by": "87998511-cb00-43ae-a992-b5a757464731", "created_at": "2026-11-27T18:52:17.470288", "updated_at": "2026-11-27T18:52:17.470291"}

### TC-035 - Brand manager of a campaign can edit the brand tone  `PASS`
- **API:** `PATCH /api/v1/brands/{brand_id}`  |  **User story:** US5
- **Input:** as Dave BrandManager (dave); path /api/v1/brands/1; body {"tone": "bold and playful"}
- **Expected:** HTTP 200; tone = "bold and playful"; updated_by = "fe6f06c9-0c69-4198-97bc-48aab4beee0a"
- **Actual:** HTTP 200 {"id": 1, "owner_id": "08e242a8-aa38-4c8e-a79b-bfb4cb08e79a", "name": "GreenLeaf Organics", "tone": "bold and playful", "preferred_terms": ["organic", "sustainable"], "avoided_terms": ["cheap", "chemical"], "updated_by": "fe6f06c9-0c69-4198-97bc-48aab4beee0a", "created_at": "2026-11-27T18:52:17.552067", "updated_at": "2026-11-27T18:52:17.573891Z"}

### TC-036 - Creator cannot edit brand guidelines  `PASS`
- **API:** `PATCH /api/v1/brands/{brand_id}`  |  **User story:** US5
- **Input:** as Bob Creator (bob); path /api/v1/brands/1; body {"tone": "x"}
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "Only the brand owner or a brand manager can edit a brand.", "code": "FORBIDDEN"}

### TC-037 - Outsider cannot even see the brand to edit it  `PASS`
- **API:** `PATCH /api/v1/brands/{brand_id}`  |  **User story:** US5
- **Input:** as Eve Outsider (eve); path /api/v1/brands/1; body {"tone": "x"}
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Brand not found.", "code": "NOT_FOUND"}

### TC-038 - PATCH with an empty body is rejected  `PASS`
- **API:** `PATCH /api/v1/brands/{brand_id}`  |  **User story:** US5
- **Input:** as Alice Owner (alice); path /api/v1/brands/1; body {}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "", "message": "Value error, Provide at least one field to update."}]}

### TC-039 - Renaming a brand to another brand's name (same owner) is rejected  `PASS`
- **API:** `PATCH /api/v1/brands/{brand_id}`  |  **User story:** US5
- **Input:** as Alice Owner (alice); path /api/v1/brands/1; body {"name": "Acme Tea"}
- **Expected:** HTTP 409; code = "DUPLICATE"
- **Actual:** HTTP 409 {"detail": "A brand with this name already exists.", "code": "DUPLICATE"}

### TC-040 - Brand changes apply only to content generated afterwards  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US5, US3
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1
- **Expected:** HTTP 200; current_version.body = "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made from recycled material\n\n## What to do next\nTone: warm, practical, no jargon. Key terms: organic, sustainable.\n\n## Conclusion\nDrive pre-orders of the compost kit"; current_version.version_no = 1
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "pending_review", "created_by": "4ff3f632-ac53-487a-92fe-bb5ec9d72c34", "created_at": "2026-11-27T18:52:17.900140", "updated_at": "2026-11-27T18:52:17.900783", "current_version": {"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made  ...(truncated)

### TC-041 - Creator submits a brief; the brand tone is used by default  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/briefs; body {"topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": ["blog", "linkedin", "facebook", "instagram"]}
- **Expected:** HTTP 201; topic = "Spring Compost Kit"; status = "draft"; tone = null; effective_tone = "warm, practical, no jargon"; platforms = ["blog", "linkedin", "facebook", "instagram"]; created_by = "0e30cd89-7998-46d0-935f-025af5c0885e"
- **Actual:** HTTP 201 {"id": 1, "campaign_id": 1, "created_by": "0e30cd89-7998-46d0-935f-025af5c0885e", "topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "tone": null, "effective_tone": "warm, practical, no jargon", "platforms": ["blog", "linkedin", "facebook", "instagram"], "status": "draft", "created_at ...(truncated)

### TC-042 - A brief can override the brand tone for itself only  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/briefs; body {"topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": ["blog", "linkedin", "facebook", "instagram"], "tone": "urgent"}
- **Expected:** HTTP 201; tone = "urgent"; effective_tone = "urgent"
- **Actual:** HTTP 201 {"id": 1, "campaign_id": 1, "created_by": "9459cebc-5e32-4fce-8a47-fd2075934862", "topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "tone": "urgent", "effective_tone": "urgent", "platforms": ["blog", "linkedin", "facebook", "instagram"], "status": "draft", "created_at": "2026-11-27T1 ...(truncated)

### TC-043 - Audience and key messages are optional  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/briefs; body {"topic": "T", "objective": "O", "platforms": ["blog"]}
- **Expected:** HTTP 201; target_audience = null; key_messages = null
- **Actual:** HTTP 201 {"id": 1, "campaign_id": 1, "created_by": "88f4184b-371f-467b-8f7e-34d1f56ac1ae", "topic": "T", "objective": "O", "target_audience": null, "key_messages": null, "tone": null, "effective_tone": "warm, practical, no jargon", "platforms": ["blog"], "status": "draft", "created_at": "2026-11-27T18:52:18.088832Z", "updated_at": "2026-11-27T18:52:18.088833Z"}

### TC-044 - Repeated platforms are stored once  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/briefs; body {"topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": ["blog", "blog", "facebook"]}
- **Expected:** HTTP 201; platforms = ["blog", "facebook"]
- **Actual:** HTTP 201 {"id": 1, "campaign_id": 1, "created_by": "678f78c9-26cb-4a80-9e0a-0b7ab18c9e98", "topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "tone": null, "effective_tone": "warm, practical, no jargon", "platforms": ["blog", "facebook"], "status": "draft", "created_at": "2026-11-27T18:52:18.1 ...(truncated)

### TC-045 - Brief without a topic is rejected  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/briefs; body {"objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": ["blog", "linkedin", "facebook", "instagram"]}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "topic"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "topic", "message": "Field required"}]}

### TC-046 - Brief with an empty platform list is rejected  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/briefs; body {"topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": []}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "platforms"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "platforms", "message": "List should have at least 1 item after validation, not 0"}]}

### TC-047 - Only blog, linkedin, facebook and instagram are accepted  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/briefs; body {"topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": ["twitter"]}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "platforms.0", "message": "Input should be 'blog', 'linkedin', 'facebook' or 'instagram'"}]}

### TC-048 - A whitespace-only objective is rejected  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/briefs; body {"topic": "Spring Compost Kit", "objective": "  ", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": ["blog", "linkedin", "facebook", "instagram"]}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "objective"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "objective", "message": "String should have at least 1 character"}]}

### TC-049 - Reviewers cannot create briefs  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Carol Reviewer (carol); path /api/v1/campaigns/1/briefs; body {"topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": ["blog", "linkedin", "facebook", "instagram"]}
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: creator, owner.", "code": "FORBIDDEN"}

### TC-050 - Brand managers cannot create briefs  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1
- **Input:** as Dave BrandManager (dave); path /api/v1/campaigns/1/briefs; body {"topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": ["blog", "linkedin", "facebook", "instagram"]}
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: creator, owner.", "code": "FORBIDDEN"}

### TC-051 - Outsider gets 404 for the campaign  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1, US11
- **Input:** as Eve Outsider (eve); path /api/v1/campaigns/1/briefs; body {"topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "platforms": ["blog", "linkedin", "facebook", "instagram"]}
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Campaign not found.", "code": "NOT_FOUND"}

### TC-052 - A saved brief can be edited until generation starts  `PASS`
- **API:** `PATCH /api/v1/briefs/{brief_id}`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1; body {"topic": "New Topic", "platforms": ["blog"]}
- **Expected:** HTTP 200; topic = "New Topic"; platforms = ["blog"]; status = "draft"
- **Actual:** HTTP 200 {"id": 1, "campaign_id": 1, "created_by": "71be718f-c7ce-4034-a54d-99118894a1e7", "topic": "New Topic", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "tone": null, "effective_tone": "warm, practical, no jargon", "platforms": ["blog"], "status": "draft", "created_at": "2026-11-27T18:52:18.716826", "updated_at": ...(truncated)

### TC-053 - PATCH with no fields is rejected  `PASS`
- **API:** `PATCH /api/v1/briefs/{brief_id}`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1; body {}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "", "message": "Value error, Provide at least one field to update."}]}

### TC-054 - A required field cannot be set to null  `PASS`
- **API:** `PATCH /api/v1/briefs/{brief_id}`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1; body {"topic": null}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "", "message": "Value error, topic cannot be null."}]}

### TC-055 - Briefs cannot be edited once generation has run  `PASS`
- **API:** `PATCH /api/v1/briefs/{brief_id}`  |  **User story:** US1
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1; body {"topic": "Too late"}
- **Expected:** HTTP 409; code = "BRIEF_LOCKED"
- **Actual:** HTTP 409 {"detail": "The brief can no longer be edited because generation has started.", "code": "BRIEF_LOCKED"}

### TC-056 - Reviewers cannot edit briefs  `PASS`
- **API:** `PATCH /api/v1/briefs/{brief_id}`  |  **User story:** US1
- **Input:** as Carol Reviewer (carol); path /api/v1/briefs/1; body {"topic": "x"}
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: creator, owner.", "code": "FORBIDDEN"}

### TC-057 - Reviewer can read the brief next to the content  `PASS`
- **API:** `GET /api/v1/briefs/{brief_id}`  |  **User story:** US6
- **Input:** as Carol Reviewer (carol); path /api/v1/briefs/1
- **Expected:** HTTP 200; topic = "Spring Compost Kit"
- **Actual:** HTTP 200 {"id": 1, "campaign_id": 1, "created_by": "1fba6ad3-90f6-45a8-aaa3-11df0ca33bac", "topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "tone": null, "effective_tone": "warm, practical, no jargon", "platforms": ["blog", "linkedin", "facebook", "instagram"], "status": "draft", "created_at ...(truncated)

### TC-058 - Outsider gets 404 for a brief  `PASS`
- **API:** `GET /api/v1/briefs/{brief_id}`  |  **User story:** US1
- **Input:** as Eve Outsider (eve); path /api/v1/briefs/1
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Brief not found.", "code": "NOT_FOUND"}

### TC-059 - Members list the briefs of a campaign  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/briefs`  |  **User story:** US1, US11
- **Input:** as Carol Reviewer (carol); path /api/v1/campaigns/1/briefs
- **Expected:** HTTP 200; 0.id = 1
- **Actual:** HTTP 200 [{"id": 1, "campaign_id": 1, "created_by": "243f0636-445f-4b2e-b3bc-e9e2b3e04200", "topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "tone": null, "effective_tone": "warm, practical, no jargon", "platforms": ["blog", "linkedin", "facebook", "instagram"], "status": "draft", "created_a ...(truncated)

### TC-060 - Unknown brief id returns 404  `PASS`
- **API:** `GET /api/v1/briefs/{brief_id}`  |  **User story:** US1
- **Input:** as Alice Owner (alice); path /api/v1/briefs/9999
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Brief not found.", "code": "NOT_FOUND"}

### TC-061 - Create a campaign under an own brand; the creator becomes owner  `PASS`
- **API:** `POST /api/v1/campaigns`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns; body {"brand_id": 1, "name": "Autumn Sale"}
- **Expected:** HTTP 201; name = "Autumn Sale"; my_role = "owner"; brand_name = "GreenLeaf Organics"
- **Actual:** HTTP 201 {"id": 2, "brand_id": 1, "brand_name": "GreenLeaf Organics", "name": "Autumn Sale", "description": null, "created_at": "2026-11-27T18:52:19.299233Z", "my_role": "owner"}

### TC-062 - Cannot create a campaign on somebody else's brand  `PASS`
- **API:** `POST /api/v1/campaigns`  |  **User story:** US11
- **Input:** as Eve Outsider (eve); path /api/v1/campaigns; body {"brand_id": 1, "name": "Hijack"}
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Brand not found.", "code": "NOT_FOUND"}

### TC-063 - Campaign without a name is rejected  `PASS`
- **API:** `POST /api/v1/campaigns`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns; body {"brand_id": 1}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "name"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "name", "message": "Field required"}]}

### TC-064 - Members list their campaign with their role; outsiders see nothing  `PASS`
- **API:** `GET /api/v1/campaigns`  |  **User story:** US11
- **Input:** as Carol Reviewer (carol); path /api/v1/campaigns
- **Expected:** HTTP 200; 0.my_role = "reviewer"; 0.id = 1
- **Actual:** HTTP 200 [{"id": 1, "brand_id": 1, "brand_name": "GreenLeaf Organics", "name": "Spring Launch", "description": "Spring product launch", "created_at": "2026-11-27T18:52:19.494222", "my_role": "reviewer"}]

### TC-065 - Members list their campaign with their role; outsiders see nothing  `PASS`
- **API:** `GET /api/v1/campaigns`  |  **User story:** US11
- **Input:** as Eve Outsider (eve); path /api/v1/campaigns
- **Expected:** HTTP 200; response body == []
- **Actual:** HTTP 200 []

### TC-066 - Non-member cannot see that a campaign exists  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}`  |  **User story:** US11
- **Input:** as Eve Outsider (eve); path /api/v1/campaigns/1
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Campaign not found.", "code": "NOT_FOUND"}

### TC-067 - Member can read the campaign  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}`  |  **User story:** US11
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1
- **Expected:** HTTP 200; my_role = "creator"; name = "Spring Launch"
- **Actual:** HTTP 200 {"id": 1, "brand_id": 1, "brand_name": "GreenLeaf Organics", "name": "Spring Launch", "description": "Spring product launch", "created_at": "2026-11-27T18:52:19.629188", "my_role": "creator"}

### TC-068 - Member list contains the owner and all added members with one role each  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/members`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members
- **Expected:** HTTP 200; 0.member_role = "owner"; 0.email = "alice@example.com"
- **Actual:** HTTP 200 [{"user_id": "d2807a47-bc9e-4f3b-ba2a-51cf4cf0c1d1", "name": "Alice Owner", "email": "alice@example.com", "member_role": "owner", "joined_at": "2026-11-27T18:52:19.686429"}, {"user_id": "d0d17686-5f0f-47f7-91c8-75f4a62d44bc", "name": "Bob Creator", "email": "bob@example.com", "member_role": "creator", "joined_at": "2026-11-27T18:52:19.690363"}, {"user_id": "fbab7a5f-2e1a-491e-99d4-ff8358eb5d9a", "name": "Carol Review ...(truncated)

### TC-069 - campaign has 5 members (owner + 4 added)  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/members`
- **Input:** -
- **Expected:** 5
- **Actual:** 5

### TC-070 - Outsider cannot list members  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/members`  |  **User story:** US11
- **Input:** as Eve Outsider (eve); path /api/v1/campaigns/1/members
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Campaign not found.", "code": "NOT_FOUND"}

### TC-071 - Owner adds a registered user as reviewer  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/members`  |  **User story:** US11, US6
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members; body {"email": "EVE@example.com", "member_role": "reviewer"}
- **Expected:** HTTP 201; member_role = "reviewer"; email = "eve@example.com"; name = "Eve Outsider"
- **Actual:** HTTP 201 {"user_id": "da518f45-be72-4dc7-8f50-ebcf088875d1", "name": "Eve Outsider", "email": "eve@example.com", "member_role": "reviewer", "joined_at": "2026-11-27T18:52:19.821067Z"}

### TC-072 - Only owners can add members  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/members`  |  **User story:** US11
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/members; body {"email": "eve@example.com", "member_role": "reviewer"}
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: owner.", "code": "FORBIDDEN"}

### TC-073 - Adding an email that never signed in returns 404 USER_NOT_FOUND  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/members`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members; body {"email": "ghost@example.com", "member_role": "creator"}
- **Expected:** HTTP 404; code = "USER_NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "No user with that email. Ask them to sign in to the app once first.", "code": "USER_NOT_FOUND"}

### TC-074 - A user has only one role per campaign  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/members`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members; body {"email": "bob@example.com", "member_role": "reviewer"}
- **Expected:** HTTP 409; code = "ALREADY_MEMBER"
- **Actual:** HTTP 409 {"detail": "That user is already a member of this campaign.", "code": "ALREADY_MEMBER"}

### TC-075 - Only the four campaign roles are accepted  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/members`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members; body {"email": "eve@example.com", "member_role": "admin"}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "member_role"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "member_role", "message": "Input should be 'owner', 'creator', 'reviewer' or 'brand_manager'"}]}

### TC-076 - Invalid email address is rejected  `PASS`
- **API:** `POST /api/v1/campaigns/{campaign_id}/members`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members; body {"email": "not-an-email", "member_role": "creator"}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "email"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "email", "message": "Value error, Not a valid email address."}]}

### TC-077 - A campaign always keeps at least one owner  `PASS`
- **API:** `DELETE /api/v1/campaigns/{campaign_id}/members/{user_id}`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members/d79bca66-1e0b-4065-bd67-ab2569085dfe
- **Expected:** HTTP 409; code = "LAST_OWNER"
- **Actual:** HTTP 409 {"detail": "A campaign must keep at least one owner.", "code": "LAST_OWNER"}

### TC-078 - Removing a member revokes access immediately  `PASS`
- **API:** `DELETE /api/v1/campaigns/{campaign_id}/members/{user_id}`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members/3acd6621-3365-4c9f-8dfa-75e7a6a83bb5
- **Expected:** HTTP 204
- **Actual:** HTTP 204

### TC-079 - Removing a member revokes access immediately  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}`  |  **User story:** US11
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Campaign not found.", "code": "NOT_FOUND"}

### TC-080 - Creator cannot remove members  `PASS`
- **API:** `DELETE /api/v1/campaigns/{campaign_id}/members/{user_id}`  |  **User story:** US11
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/members/f31d410f-e635-421d-b84d-3a33a608def4
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: owner.", "code": "FORBIDDEN"}

### TC-081 - Removing a user who is not a member returns 404  `PASS`
- **API:** `DELETE /api/v1/campaigns/{campaign_id}/members/{user_id}`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members/e39401dd-e13a-4337-8432-a6c22894b547
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Member not found.", "code": "NOT_FOUND"}

### TC-082 - Malformed member id returns 404, not a server error  `PASS`
- **API:** `DELETE /api/v1/campaigns/{campaign_id}/members/{user_id}`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/1/members/not-a-uuid
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Member not found.", "code": "NOT_FOUND"}

### TC-083 - Non-numeric path id is a validation error  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}`  |  **User story:** US11
- **Input:** as Alice Owner (alice); path /api/v1/campaigns/abc
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "campaign_id", "message": "Input should be a valid integer, unable to parse string as an integer"}]}

### TC-084 - Filter a campaign's content by status  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`  |  **User story:** US10
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/content; query {"status": "approved"}
- **Expected:** HTTP 200; 0.platform = "blog"
- **Actual:** HTTP 200 [{"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "approved", "created_by": "2572cb7f-9422-4be4-97ac-d8da7bc7fd79", "created_at": "2026-11-27T18:52:20.509051", "updated_at": "2026-11-27T18:52:20.518653", "current_version": {"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made from  ...(truncated)

### TC-085 - one approved piece  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`
- **Input:** -
- **Expected:** 1
- **Actual:** 1

### TC-086 - Filter a campaign's content by status  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`  |  **User story:** US10
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/content; query {"status": "rejected"}
- **Expected:** HTTP 200; 0.platform = "linkedin"; 0.rejection_reason = "Wording is off-brand."
- **Actual:** HTTP 200 [{"id": 2, "brief_id": 1, "campaign_id": 1, "platform": "linkedin", "status": "rejected", "created_by": "2572cb7f-9422-4be4-97ac-d8da7bc7fd79", "created_at": "2026-11-27T18:52:20.509883", "updated_at": "2026-11-27T18:52:20.524394", "current_version": {"id": 2, "version_no": 1, "body": "Spring Compost Kit: what urban gardeners should know.\n\nEasy, odour-free, made from recycled material\n\nKey terms: organic, sustain ...(truncated)

### TC-087 - two pending pieces  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`
- **Input:** -
- **Expected:** 2
- **Actual:** 2

### TC-088 - Filter a campaign's content by platform  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`  |  **User story:** US10
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/content; query {"platform": "instagram"}
- **Expected:** HTTP 200; 0.platform = "instagram"
- **Actual:** HTTP 200 [{"id": 4, "brief_id": 1, "campaign_id": 1, "platform": "instagram", "status": "pending_review", "created_by": "1e9208b0-505b-49bf-90b5-32f5a5d2a135", "created_at": "2026-11-27T18:52:20.612711", "updated_at": "2026-11-27T18:52:20.613350", "current_version": {"id": 4, "version_no": 1, "body": "Spring Compost Kit | Easy, odour-free, made from recycled material\n\n#spring #brand #campaign", "creative_suggestion": "Brigh ...(truncated)

### TC-089 - one instagram piece  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`
- **Input:** -
- **Expected:** 1
- **Actual:** 1

### TC-090 - Unknown status value is a validation error  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`  |  **User story:** US10
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/content; query {"status": "published"}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "status", "message": "Input should be 'draft', 'pending_review', 'approved' or 'rejected'"}]}

### TC-091 - Outsider gets 404 when listing a campaign's content  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`  |  **User story:** US10, US11
- **Input:** as Eve Outsider (eve); path /api/v1/campaigns/1/content
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Campaign not found.", "code": "NOT_FOUND"}

### TC-092 - Reviewer opens a piece next to its brief  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US6
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1
- **Expected:** HTTP 200; brief.topic = "Spring Compost Kit"; brief.key_messages = <present>; versions.0.version_no = 1; current_version.version_no = 1
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "pending_review", "created_by": "92ae8aa7-28f4-405e-831b-8e4d4bdc2aff", "created_at": "2026-11-27T18:52:20.878451", "updated_at": "2026-11-27T18:52:20.879061", "current_version": {"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made  ...(truncated)

### TC-093 - Outsider gets 404 for a piece  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US6
- **Input:** as Eve Outsider (eve); path /api/v1/content/1
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Content piece not found.", "code": "NOT_FOUND"}

### TC-094 - Versions come back oldest first  `PASS`
- **API:** `GET /api/v1/content/{piece_id}/versions`  |  **User story:** US9
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1/versions
- **Expected:** HTTP 200; 0.version_no = 1; 0.origin = "ai_generated"; 1.version_no = 2; 1.origin = "human_edit"
- **Actual:** HTTP 200 [{"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made from recycled material\n\n## What to do next\nTone: warm, practical, no jargon. Key terms: organic, sustainable.\n\n## Conclusion\nDrive pre-orders of the compost kit", "creative_suggestion": null, "origin": "ai_generated", "model_name": "fake-llm-v1" ...(truncated)

### TC-095 - An edit is saved as a new human_edit version  `PASS`
- **API:** `PATCH /api/v1/content/{piece_id}`  |  **User story:** US6, US13
- **Input:** as Bob Creator (bob); path /api/v1/content/1; body {"body": "My improved blog text"}
- **Expected:** HTTP 200; status = "pending_review"; current_version.version_no = 2; current_version.origin = "human_edit"; current_version.body = "My improved blog text"; current_version.created_by = "91205c8d-99ee-4694-97eb-2f748c4b74d7"
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "pending_review", "created_by": "91205c8d-99ee-4694-97eb-2f748c4b74d7", "created_at": "2026-11-27T18:52:21.090790", "updated_at": "2026-11-27T18:52:21.099258", "current_version": {"id": 5, "version_no": 2, "body": "My improved blog text", "creative_suggestion": null, "origin": "human_edit", "model_name": null, "flags": null, "attempt_no": 1, "ch ...(truncated)

### TC-096 - Editing an approved piece sends it back to pending review  `PASS`
- **API:** `PATCH /api/v1/content/{piece_id}`  |  **User story:** US6
- **Input:** as Bob Creator (bob); path /api/v1/content/1; body {"body": "Changed after approval"}
- **Expected:** HTTP 200; status = "pending_review"; current_version.version_no = 2
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "pending_review", "created_by": "c0c75fa9-9e66-4a11-8c30-4b562a187880", "created_at": "2026-11-27T18:52:21.169739", "updated_at": "2026-11-27T18:52:21.183095", "current_version": {"id": 5, "version_no": 2, "body": "Changed after approval", "creative_suggestion": null, "origin": "human_edit", "model_name": null, "flags": null, "attempt_no": 1, "c ...(truncated)

### TC-097 - Edit with an empty body is refused  `PASS`
- **API:** `PATCH /api/v1/content/{piece_id}`  |  **User story:** US6
- **Input:** as Bob Creator (bob); path /api/v1/content/1; body {"body": "  "}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "body"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "body", "message": "String should have at least 1 character"}]}

### TC-098 - Brand managers cannot edit content  `PASS`
- **API:** `PATCH /api/v1/content/{piece_id}`  |  **User story:** US6
- **Input:** as Dave BrandManager (dave); path /api/v1/content/1; body {"body": "x"}
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: creator, owner, reviewer.", "code": "FORBIDDEN"}

### TC-099 - Deleting without the confirmation flag is refused  `PASS`
- **API:** `DELETE /api/v1/content/{piece_id}`  |  **User story:** US11
- **Input:** as Bob Creator (bob); path /api/v1/content/1
- **Expected:** HTTP 400; code = "CONFIRMATION_REQUIRED"
- **Actual:** HTTP 400 {"detail": "Deleting content needs confirmation: repeat the request with ?confirm=true.", "code": "CONFIRMATION_REQUIRED"}

### TC-100 - Deleting without the confirmation flag is refused  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US11
- **Input:** as Bob Creator (bob); path /api/v1/content/1
- **Expected:** HTTP 200; status = "pending_review"
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "pending_review", "created_by": "76fb9d44-e4bf-4ed9-a1b6-0028924bc60b", "created_at": "2026-11-27T18:52:21.391093", "updated_at": "2026-11-27T18:52:21.391702", "current_version": {"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made  ...(truncated)

### TC-101 - Confirmed delete hides the piece; versions and log are kept  `PASS`
- **API:** `DELETE /api/v1/content/{piece_id}`  |  **User story:** US11, US13
- **Input:** as Bob Creator (bob); path /api/v1/content/1; query {"confirm": "true"}
- **Expected:** HTTP 204
- **Actual:** HTTP 204

### TC-102 - Confirmed delete hides the piece; versions and log are kept  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US11, US13
- **Input:** as Bob Creator (bob); path /api/v1/content/1
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Content piece not found.", "code": "NOT_FOUND"}

### TC-103 - deleted piece is not listed  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`
- **Input:** -
- **Expected:** false
- **Actual:** false

### TC-104 - version rows are kept  `PASS`
- **API:** `database check`
- **Input:** -
- **Expected:** 1
- **Actual:** 1

### TC-105 - deletion is logged  `PASS`
- **API:** `database check`
- **Input:** -
- **Expected:** 1
- **Actual:** 1

### TC-106 - Reviewers cannot delete content  `PASS`
- **API:** `DELETE /api/v1/content/{piece_id}`  |  **User story:** US11
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1; query {"confirm": "true"}
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: creator, owner.", "code": "FORBIDDEN"}

### TC-107 - Any member can comment on a piece  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/comments`  |  **User story:** US6, US8
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1/comments; body {"body": "Please cite the source."}
- **Expected:** HTTP 201; body = "Please cite the source."; author_name = "Carol Reviewer"; user_id = "6a085d2f-1181-4822-916b-2e739383f286"
- **Actual:** HTTP 201 {"id": 1, "piece_id": 1, "user_id": "6a085d2f-1181-4822-916b-2e739383f286", "author_name": "Carol Reviewer", "body": "Please cite the source.", "created_at": "2026-11-27T18:52:21.617623Z"}

### TC-108 - Any member can comment on a piece  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/comments`  |  **User story:** US6, US8
- **Input:** as Bob Creator (bob); path /api/v1/content/1/comments; body {"body": "Added in the next draft."}
- **Expected:** HTTP 201
- **Actual:** HTTP 201 {"id": 2, "piece_id": 1, "user_id": "a8d26ff7-c44a-4133-8f17-c3b65242fc4b", "author_name": "Bob Creator", "body": "Added in the next draft.", "created_at": "2026-11-27T18:52:21.622294Z"}

### TC-109 - Any member can comment on a piece  `PASS`
- **API:** `GET /api/v1/content/{piece_id}/comments`  |  **User story:** US6, US8
- **Input:** as Dave BrandManager (dave); path /api/v1/content/1/comments
- **Expected:** HTTP 200; 0.author_name = "Carol Reviewer"; 1.author_name = "Bob Creator"
- **Actual:** HTTP 200 [{"id": 1, "piece_id": 1, "user_id": "6a085d2f-1181-4822-916b-2e739383f286", "author_name": "Carol Reviewer", "body": "Please cite the source.", "created_at": "2026-11-27T18:52:21.617623"}, {"id": 2, "piece_id": 1, "user_id": "a8d26ff7-c44a-4133-8f17-c3b65242fc4b", "author_name": "Bob Creator", "body": "Added in the next draft.", "created_at": "2026-11-27T18:52:21.622294"}]

### TC-110 - Blank comment is refused  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/comments`  |  **User story:** US6
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1/comments; body {"body": "   "}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "body"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "body", "message": "String should have at least 1 character"}]}

### TC-111 - Outsider cannot comment or read comments  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/comments`  |  **User story:** US6
- **Input:** as Eve Outsider (eve); path /api/v1/content/1/comments; body {"body": "hi"}
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Content piece not found.", "code": "NOT_FOUND"}

### TC-112 - Outsider cannot comment or read comments  `PASS`
- **API:** `GET /api/v1/content/{piece_id}/comments`  |  **User story:** US6
- **Input:** as Eve Outsider (eve); path /api/v1/content/1/comments
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Content piece not found.", "code": "NOT_FOUND"}

### TC-113 - Dashboard counts pieces per status, in total and per campaign  `PASS`
- **API:** `GET /api/v1/dashboard`  |  **User story:** US10
- **Input:** as Bob Creator (bob); path /api/v1/dashboard
- **Expected:** HTTP 200; totals.approved = 1; totals.rejected = 1; totals.pending_review = 2; campaigns.0.counts.approved = 1; campaigns.0.campaign_id = 1
- **Actual:** HTTP 200 {"totals": {"draft": 0, "pending_review": 2, "approved": 1, "rejected": 1}, "campaigns": [{"campaign_id": 1, "name": "Spring Launch", "counts": {"draft": 0, "pending_review": 2, "approved": 1, "rejected": 1}}]}

### TC-114 - A user without campaigns gets an empty dashboard  `PASS`
- **API:** `GET /api/v1/dashboard`  |  **User story:** US10
- **Input:** as Eve Outsider (eve); path /api/v1/dashboard
- **Expected:** HTTP 200; totals.pending_review = 0; campaigns = []
- **Actual:** HTTP 200 {"totals": {"draft": 0, "pending_review": 0, "approved": 0, "rejected": 0}, "campaigns": []}

### TC-115 - One brief generates a pending-review piece for every selected platform  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`  |  **User story:** US3
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1/generate
- **Expected:** HTTP 201; job.status = "done"; job.error_message = null; pieces.0.platform = "blog"; pieces.0.status = "pending_review"; pieces.0.current_version.version_no = 1; pieces.0.current_version.origin = "ai_generated"; pieces.3.platform = "instagram"
- **Actual:** HTTP 201 {"job": {"id": 1, "brief_id": 1, "platform": null, "status": "done", "error_message": null, "feedback_note": null, "input_tokens": null, "output_tokens": null, "cost_usd": null, "created_at": "2026-11-27T18:52:21.943171Z", "finished_at": "2026-11-27T18:52:21.945780Z"}, "pieces": [{"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "pending_review", "created_by": "329e16f6-5330-414e-96ad-8fc285045 ...(truncated)

### TC-116 - four pieces created  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`
- **Input:** -
- **Expected:** 4
- **Actual:** 4

### TC-117 - Instagram content comes with a creative suggestion  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US3
- **Input:** as Carol Reviewer (carol); path /api/v1/content/4
- **Expected:** HTTP 200; current_version.creative_suggestion = <present>; platform = "instagram"
- **Actual:** HTTP 200 {"id": 4, "brief_id": 1, "campaign_id": 1, "platform": "instagram", "status": "pending_review", "created_by": "3d0a27cc-7e7f-4fa5-b226-97dab18bf447", "created_at": "2026-11-27T18:52:22.010683", "updated_at": "2026-11-27T18:52:22.011365", "current_version": {"id": 4, "version_no": 1, "body": "Spring Compost Kit | Easy, odour-free, made from recycled material\n\n#spring #brand #campaign", "creative_suggestion": "Bright ...(truncated)

### TC-118 - Generation is fed the brand's preferred terms  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US3, US5
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1
- **Expected:** HTTP 200; current_version.body = contains 'organic'
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "pending_review", "created_by": "1cdc87b5-fe27-47bf-b806-6620d3f734bf", "created_at": "2026-11-27T18:52:22.080349", "updated_at": "2026-11-27T18:52:22.081008", "current_version": {"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made  ...(truncated)

### TC-119 - Only the platforms in the brief are generated  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`  |  **User story:** US3, US1
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1/generate
- **Expected:** HTTP 201; pieces.0.platform = "facebook"
- **Actual:** HTTP 201 {"job": {"id": 1, "brief_id": 1, "platform": null, "status": "done", "error_message": null, "feedback_note": null, "input_tokens": null, "output_tokens": null, "cost_usd": null, "created_at": "2026-11-27T18:52:22.152524Z", "finished_at": "2026-11-27T18:52:22.154039Z"}, "pieces": [{"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "facebook", "status": "pending_review", "created_by": "09959588-95f1-46db-a4fb-0c8d2 ...(truncated)

### TC-120 - exactly one piece  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`
- **Input:** -
- **Expected:** 1
- **Actual:** 1

### TC-121 - After generation nothing is approved: all four pieces await review  `PASS`
- **API:** `GET /api/v1/dashboard`  |  **User story:** US3, US6
- **Input:** as Alice Owner (alice); path /api/v1/dashboard
- **Expected:** HTTP 200; totals.pending_review = 4; totals.approved = 0; totals.rejected = 0
- **Actual:** HTTP 200 {"totals": {"draft": 0, "pending_review": 4, "approved": 0, "rejected": 0}, "campaigns": [{"campaign_id": 1, "name": "Spring Launch", "counts": {"draft": 0, "pending_review": 4, "approved": 0, "rejected": 0}}]}

### TC-122 - A brief can only be generated once  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`  |  **User story:** US3
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1/generate
- **Expected:** HTTP 409; code = "BRIEF_ALREADY_GENERATED"
- **Actual:** HTTP 409 {"detail": "Content was already generated for this brief (status: generated).", "code": "BRIEF_ALREADY_GENERATED"}

### TC-123 - Reviewers cannot trigger generation  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`  |  **User story:** US3
- **Input:** as Carol Reviewer (carol); path /api/v1/briefs/1/generate
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: creator, owner.", "code": "FORBIDDEN"}

### TC-124 - Outsider gets 404 for the brief  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`  |  **User story:** US3
- **Input:** as Eve Outsider (eve); path /api/v1/briefs/1/generate
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Brief not found.", "code": "NOT_FOUND"}

### TC-125 - Generating an unknown brief returns 404  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`  |  **User story:** US3
- **Input:** as Alice Owner (alice); path /api/v1/briefs/9999/generate
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Brief not found.", "code": "NOT_FOUND"}

### TC-126 - AI failure returns 502, saves no piece, keeps the brief editable and allows a retry  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`  |  **User story:** US3
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1/generate
- **Expected:** HTTP 502; code = "GENERATION_FAILED"; job_id = <present>
- **Actual:** HTTP 502 {"detail": "The AI provider failed; nothing was saved. You can retry.", "code": "GENERATION_FAILED", "job_id": 1}

### TC-127 - AI failure returns 502, saves no piece, keeps the brief editable and allows a retry  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`  |  **User story:** US3
- **Input:** as Bob Creator (bob); path /api/v1/campaigns/1/content
- **Expected:** HTTP 200; response body == []
- **Actual:** HTTP 200 []

### TC-128 - AI failure returns 502, saves no piece, keeps the brief editable and allows a retry  `PASS`
- **API:** `GET /api/v1/briefs/{brief_id}`  |  **User story:** US3
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1
- **Expected:** HTTP 200; status = "draft"
- **Actual:** HTTP 200 {"id": 1, "campaign_id": 1, "created_by": "f78e3386-319c-4c3a-bb27-cad6123f9d94", "topic": "Spring Compost Kit", "objective": "Drive pre-orders of the compost kit", "target_audience": "urban gardeners", "key_messages": "Easy, odour-free, made from recycled material", "tone": null, "effective_tone": "warm, practical, no jargon", "platforms": ["blog", "linkedin", "facebook", "instagram"], "status": "draft", "created_at ...(truncated)

### TC-129 - AI failure returns 502, saves no piece, keeps the brief editable and allows a retry  `PASS`
- **API:** `POST /api/v1/briefs/{brief_id}/generate`  |  **User story:** US3
- **Input:** as Bob Creator (bob); path /api/v1/briefs/1/generate
- **Expected:** HTTP 201; job.status = "done"
- **Actual:** HTTP 201 {"job": {"id": 2, "brief_id": 1, "platform": null, "status": "done", "error_message": null, "feedback_note": null, "input_tokens": null, "output_tokens": null, "cost_usd": null, "created_at": "2026-11-27T18:52:22.561333Z", "finished_at": "2026-11-27T18:52:22.563945Z"}, "pieces": [{"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "pending_review", "created_by": "f78e3386-319c-4c3a-bb27-cad6123f9 ...(truncated)

### TC-130 - log contains generation_failed  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/activity`
- **Input:** -
- **Expected:** true
- **Actual:** true

### TC-131 - When a campaign has no content, all KPI counts are 0 and rates are null.  `PASS`
- **API:** `GET /api/v1/metrics/summary`  |  **User story:** US-METRICS-1
- **Input:** as Alice Owner (alice); path /api/v1/metrics/summary; query {"scope": "campaign", "campaign_id": 1}
- **Expected:** HTTP 200; kpis.posts_generated = 0; kpis.posts_approved = 0; kpis.approved_without_changes_rate = null; kpis.avg_revision_requests_per_approved_post = null; kpis.median_hours_to_approval = null
- **Actual:** HTTP 200 {"scope": {"scope": "campaign", "campaign_id": 1, "brand_id": null, "from_date": "2026-10-28", "to_date": "2026-11-27"}, "generated_at": "2026-11-27T18:52:22.693379Z", "kpis": {"posts_generated": 0, "posts_approved": 0, "approved_without_changes_rate": null, "avg_revision_requests_per_approved_post": null, "median_hours_to_approval": null, "avg_hours_to_approval": null, "generation_success_rate": null, "avg_generatio ...(truncated)

### TC-132 - When all posts are pending, posts_approved=0 and approval-dependent KPIs are null.  `PASS`
- **API:** `GET /api/v1/metrics/summary`  |  **User story:** US-METRICS-2
- **Input:** as Alice Owner (alice); path /api/v1/metrics/summary; query {"scope": "campaign", "campaign_id": 1}
- **Expected:** HTTP 200; kpis.posts_generated = 2; kpis.posts_approved = 0; kpis.approved_without_changes_rate = null; kpis.median_hours_to_approval = null
- **Actual:** HTTP 200 {"scope": {"scope": "campaign", "campaign_id": 1, "brand_id": null, "from_date": "2026-10-28", "to_date": "2026-11-27"}, "generated_at": "2026-11-27T18:52:22.757418Z", "kpis": {"posts_generated": 2, "posts_approved": 0, "approved_without_changes_rate": null, "avg_revision_requests_per_approved_post": null, "median_hours_to_approval": null, "avg_hours_to_approval": null, "generation_success_rate": 1.0, "avg_generation ...(truncated)

### TC-133 - Soft-deleted content pieces must not appear in the metrics count.  `PASS`
- **API:** `GET /api/v1/metrics/summary`  |  **User story:** US-METRICS-5
- **Input:** as Alice Owner (alice); path /api/v1/metrics/summary; query {"scope": "campaign", "campaign_id": 1}
- **Expected:** HTTP 200; kpis.posts_generated = 1
- **Actual:** HTTP 200 {"scope": {"scope": "campaign", "campaign_id": 1, "brand_id": null, "from_date": "2026-10-28", "to_date": "2026-11-27"}, "generated_at": "2026-11-27T18:52:22.989289Z", "kpis": {"posts_generated": 1, "posts_approved": 0, "approved_without_changes_rate": null, "avg_revision_requests_per_approved_post": null, "median_hours_to_approval": null, "avg_hours_to_approval": null, "generation_success_rate": 1.0, "avg_generation ...(truncated)

### TC-134 - Overview must only include campaigns the requesting user is part of.  `PASS`
- **API:** `GET /api/v1/metrics/summary`  |  **User story:** US-METRICS-7
- **Input:** as Alice Owner (alice); path /api/v1/metrics/summary; query {"scope": "overview"}
- **Expected:** HTTP 200; kpis.posts_generated = 0
- **Actual:** HTTP 200 {"scope": {"scope": "overview", "campaign_id": null, "brand_id": null, "from_date": "2026-10-28", "to_date": "2026-11-27"}, "generated_at": "2026-11-27T18:52:23.111525Z", "kpis": {"posts_generated": 0, "posts_approved": 0, "approved_without_changes_rate": null, "avg_revision_requests_per_approved_post": null, "median_hours_to_approval": null, "avg_hours_to_approval": null, "generation_success_rate": null, "avg_genera ...(truncated)

### TC-135 - Tier 2 block must have available=false when METRICS_TIER2_ENABLED is not set.  `PASS`
- **API:** `GET /api/v1/metrics/summary`  |  **User story:** US-METRICS-9
- **Input:** as Alice Owner (alice); path /api/v1/metrics/summary; query {"scope": "campaign", "campaign_id": 1}
- **Expected:** HTTP 200; tier2.available = false
- **Actual:** HTTP 200 {"scope": {"scope": "campaign", "campaign_id": 1, "brand_id": null, "from_date": "2026-10-28", "to_date": "2026-11-27"}, "generated_at": "2026-11-27T18:52:23.232863Z", "kpis": {"posts_generated": 0, "posts_approved": 0, "approved_without_changes_rate": null, "avg_revision_requests_per_approved_post": null, "median_hours_to_approval": null, "avg_hours_to_approval": null, "generation_success_rate": null, "avg_generatio ...(truncated)

### TC-136 - When no from/to is provided the endpoint still returns a valid response.  `PASS`
- **API:** `GET /api/v1/metrics/summary`  |  **User story:** US-METRICS-10
- **Input:** as Alice Owner (alice); path /api/v1/metrics/summary; query {"scope": "campaign", "campaign_id": 1}
- **Expected:** HTTP 200; kpis = <present>; funnel = <present>; by_platform = <present>; revisions_over_time = <present>; tier2 = <present>
- **Actual:** HTTP 200 {"scope": {"scope": "campaign", "campaign_id": 1, "brand_id": null, "from_date": "2026-10-28", "to_date": "2026-11-27"}, "generated_at": "2026-11-27T18:52:23.294683Z", "kpis": {"posts_generated": 2, "posts_approved": 0, "approved_without_changes_rate": null, "avg_revision_requests_per_approved_post": null, "median_hours_to_approval": null, "avg_hours_to_approval": null, "generation_success_rate": 1.0, "avg_generation ...(truncated)

### TC-137 - Reviewer lists the pieces pending review in a campaign  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`  |  **User story:** US6
- **Input:** as Carol Reviewer (carol); path /api/v1/campaigns/1/content; query {"status": "pending_review"}
- **Expected:** HTTP 200; 0.status = "pending_review"
- **Actual:** HTTP 200 [{"id": 4, "brief_id": 1, "campaign_id": 1, "platform": "instagram", "status": "pending_review", "created_by": "0ebd346f-17f7-4a8a-a44b-23b1a00a873d", "created_at": "2026-11-27T18:52:23.366760", "updated_at": "2026-11-27T18:52:23.367342", "current_version": {"id": 4, "version_no": 1, "body": "Spring Compost Kit | Easy, odour-free, made from recycled material\n\n#spring #brand #campaign", "creative_suggestion": "Brigh ...(truncated)

### TC-138 - four pending pieces  `PASS`
- **API:** `GET /api/v1/campaigns/{campaign_id}/content`
- **Input:** -
- **Expected:** 4
- **Actual:** 4

### TC-139 - Reviewer approves a pending piece  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1/approve
- **Expected:** HTTP 200; status = "approved"
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "approved", "created_by": "35703883-7a6b-4f62-b099-a2fba274cf30", "created_at": "2026-11-27T18:52:23.434409", "updated_at": "2026-11-27T18:52:23.442277", "current_version": {"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made from r ...(truncated)

### TC-140 - Reviewer approves a pending piece  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US7
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1
- **Expected:** HTTP 200; reviews.0.decision = "approved"; reviews.0.reviewer_id = "d6daf44b-244d-49e8-bbfb-3d5ce99c88e9"; reviews.0.created_at = <present>; reviews.0.version_no = 1
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "approved", "created_by": "35703883-7a6b-4f62-b099-a2fba274cf30", "created_at": "2026-11-27T18:52:23.434409", "updated_at": "2026-11-27T18:52:23.442277", "current_version": {"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made from r ...(truncated)

### TC-141 - A non-reviewer (creator) trying to approve gets 403  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Bob Creator (bob); path /api/v1/content/1/approve
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: reviewer.", "code": "FORBIDDEN"}

### TC-142 - The campaign owner has no review rights (reviewer role only)  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Alice Owner (alice); path /api/v1/content/1/approve
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: reviewer.", "code": "FORBIDDEN"}

### TC-143 - Outsider gets 404 and cannot approve  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Eve Outsider (eve); path /api/v1/content/1/approve
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Content piece not found.", "code": "NOT_FOUND"}

### TC-144 - Approving an already approved piece is a conflict  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Frank Reviewer (frank); path /api/v1/content/1/approve
- **Expected:** HTTP 409; code = "INVALID_STATE"
- **Actual:** HTTP 409 {"detail": "Only pieces in pending_review can be reviewed (current status: approved).", "code": "INVALID_STATE"}

### TC-145 - A reviewer cannot approve a version they wrote themselves  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1/approve
- **Expected:** HTTP 403; code = "SELF_REVIEW_FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "You cannot review content you created or edited.", "code": "SELF_REVIEW_FORBIDDEN"}

### TC-146 - A reviewer cannot approve a version they wrote themselves  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Frank Reviewer (frank); path /api/v1/content/1/approve
- **Expected:** HTTP 200; status = "approved"
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "approved", "created_by": "cd66b460-abd3-4dd9-9577-ae7eb5047538", "created_at": "2026-11-27T18:52:23.795315", "updated_at": "2026-11-27T18:52:23.811517", "current_version": {"id": 5, "version_no": 2, "body": "Carol's rewrite of the blog", "creative_suggestion": null, "origin": "human_edit", "model_name": null, "flags": null, "attempt_no": 1, "ch ...(truncated)

### TC-147 - Approving version 1 after it was superseded by version 2 is refused  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1/approve; body {"version_no": 1}
- **Expected:** HTTP 409; code = "STALE_VERSION"
- **Actual:** HTTP 409 {"detail": "You reviewed version 1, but the current version is 2.", "code": "STALE_VERSION"}

### TC-148 - Approving with the right version_no works  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1/approve; body {"version_no": 1}
- **Expected:** HTTP 200; status = "approved"
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "approved", "created_by": "d323185f-c821-4148-9f1b-2b4a023cc443", "created_at": "2026-11-27T18:52:23.949071", "updated_at": "2026-11-27T18:52:23.956992", "current_version": {"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made from r ...(truncated)

### TC-149 - Approving an unknown piece returns 404  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US7
- **Input:** as Carol Reviewer (carol); path /api/v1/content/9999/approve
- **Expected:** HTTP 404; code = "NOT_FOUND"
- **Actual:** HTTP 404 {"detail": "Content piece not found.", "code": "NOT_FOUND"}

### TC-150 - Reviewer rejects a piece with a reason; the creator can read it  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/reject`  |  **User story:** US8
- **Input:** as Carol Reviewer (carol); path /api/v1/content/2/reject; body {"reason": "Claims about odour are not supported by the source."}
- **Expected:** HTTP 200; status = "rejected"; rejection_reason = "Claims about odour are not supported by the source."
- **Actual:** HTTP 200 {"id": 2, "brief_id": 1, "campaign_id": 1, "platform": "linkedin", "status": "rejected", "created_by": "b0329504-9030-432e-a2aa-d18ae855d11a", "created_at": "2026-11-27T18:52:24.091226", "updated_at": "2026-11-27T18:52:24.098176", "current_version": {"id": 2, "version_no": 1, "body": "Spring Compost Kit: what urban gardeners should know.\n\nEasy, odour-free, made from recycled material\n\nKey terms: organic, sustaina ...(truncated)

### TC-151 - Reviewer rejects a piece with a reason; the creator can read it  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US8
- **Input:** as Bob Creator (bob); path /api/v1/content/2
- **Expected:** HTTP 200; status = "rejected"; rejection_reason = "Claims about odour are not supported by the source."
- **Actual:** HTTP 200 {"id": 2, "brief_id": 1, "campaign_id": 1, "platform": "linkedin", "status": "rejected", "created_by": "b0329504-9030-432e-a2aa-d18ae855d11a", "created_at": "2026-11-27T18:52:24.091226", "updated_at": "2026-11-27T18:52:24.098176", "current_version": {"id": 2, "version_no": 1, "body": "Spring Compost Kit: what urban gardeners should know.\n\nEasy, odour-free, made from recycled material\n\nKey terms: organic, sustaina ...(truncated)

### TC-152 - Rejection without a reason is refused  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/reject`  |  **User story:** US8
- **Input:** as Carol Reviewer (carol); path /api/v1/content/2/reject; body {}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "reason"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "reason", "message": "Field required"}]}

### TC-153 - A reason shorter than 10 characters is refused  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/reject`  |  **User story:** US8
- **Input:** as Carol Reviewer (carol); path /api/v1/content/2/reject; body {"reason": "too short"}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "reason"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "reason", "message": "String should have at least 10 characters"}]}

### TC-154 - Creators cannot reject  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/reject`  |  **User story:** US8
- **Input:** as Bob Creator (bob); path /api/v1/content/2/reject; body {"reason": "I do not like this one."}
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: reviewer.", "code": "FORBIDDEN"}

### TC-155 - A rejected piece cannot be approved afterwards  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US8
- **Input:** as Frank Reviewer (frank); path /api/v1/content/2/approve
- **Expected:** HTTP 409; code = "INVALID_STATE"; detail = "Rejected content is final."
- **Actual:** HTTP 409 {"detail": "Rejected content is final.", "code": "INVALID_STATE"}

### TC-156 - A rejected piece cannot be edited  `PASS`
- **API:** `PATCH /api/v1/content/{piece_id}`  |  **User story:** US8
- **Input:** as Bob Creator (bob); path /api/v1/content/2; body {"body": "fixed"}
- **Expected:** HTTP 409; code = "INVALID_STATE"
- **Actual:** HTTP 409 {"detail": "Rejected content is final and cannot be edited.", "code": "INVALID_STATE"}

### TC-157 - A rejected piece cannot be regenerated  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/request-changes`  |  **User story:** US8
- **Input:** as Frank Reviewer (frank); path /api/v1/content/2/request-changes; body {"feedback": "try again please"}
- **Expected:** HTTP 409; code = "INVALID_STATE"
- **Actual:** HTTP 409 {"detail": "Rejected content is final.", "code": "INVALID_STATE"}

### TC-158 - Rejected content is kept, with its version and review  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US8
- **Input:** as Bob Creator (bob); path /api/v1/content/2
- **Expected:** HTTP 200; versions.0.version_no = 1; reviews.0.decision = "rejected"
- **Actual:** HTTP 200 {"id": 2, "brief_id": 1, "campaign_id": 1, "platform": "linkedin", "status": "rejected", "created_by": "302b5f43-5be8-463c-8d74-00f90d2a9219", "created_at": "2026-11-27T18:52:24.694243", "updated_at": "2026-11-27T18:52:24.700869", "current_version": {"id": 2, "version_no": 1, "body": "Spring Compost Kit: what urban gardeners should know.\n\nEasy, odour-free, made from recycled material\n\nKey terms: organic, sustaina ...(truncated)

### TC-159 - Request changes yields one revised version and returns the piece to pending review  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/request-changes`  |  **User story:** US9
- **Input:** as Carol Reviewer (carol); path /api/v1/content/3/request-changes; body {"feedback": "Make the call to action stronger."}
- **Expected:** HTTP 200; status = "pending_review"; current_version.version_no = 2; current_version.origin = "regeneration"; current_version.body = contains 'stronger'
- **Actual:** HTTP 200 {"id": 3, "brief_id": 1, "campaign_id": 1, "platform": "facebook", "status": "pending_review", "created_by": "136aecd2-7a49-42e2-9c3f-4bbc12772180", "created_at": "2026-11-27T18:52:24.769362", "updated_at": "2026-11-27T18:52:24.778000", "current_version": {"id": 5, "version_no": 2, "body": "Spring Compost Kit - Easy, odour-free, made from recycled material Key terms: organic, sustainable.\n\nLearn more today!\n\n[Rev ...(truncated)

### TC-160 - Version 1 and the feedback review are kept  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US9
- **Input:** as Bob Creator (bob); path /api/v1/content/3
- **Expected:** HTTP 200; versions.0.version_no = 1; versions.1.version_no = 2; reviews.0.decision = "changes_requested"; reviews.0.feedback = "Make the call to action stronger."
- **Actual:** HTTP 200 {"id": 3, "brief_id": 1, "campaign_id": 1, "platform": "facebook", "status": "pending_review", "created_by": "a1d895b3-6a00-4aa7-a1d6-a3d164d3803c", "created_at": "2026-11-27T18:52:24.842096", "updated_at": "2026-11-27T18:52:24.850174", "current_version": {"id": 5, "version_no": 2, "body": "Spring Compost Kit - Easy, odour-free, made from recycled material Key terms: organic, sustainable.\n\nLearn more today!\n\n[Rev ...(truncated)

### TC-161 - two versions exist  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`
- **Input:** -
- **Expected:** 2
- **Actual:** 2

### TC-162 - Other pieces of the same brief stay on version 1  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US9
- **Input:** as Carol Reviewer (carol); path /api/v1/content/1
- **Expected:** HTTP 200; current_version.version_no = 1; status = "pending_review"
- **Actual:** HTTP 200 {"id": 1, "brief_id": 1, "campaign_id": 1, "platform": "blog", "status": "pending_review", "created_by": "f5baeabe-dabf-4a70-977c-a55fd39d8bf7", "created_at": "2026-11-27T18:52:24.917362", "updated_at": "2026-11-27T18:52:24.917956", "current_version": {"id": 1, "version_no": 1, "body": "# Spring Compost Kit\n\nIntro: Drive pre-orders of the compost kit\n\n## Why it matters for urban gardeners\nEasy, odour-free, made  ...(truncated)

### TC-163 - Request changes without feedback is refused  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/request-changes`  |  **User story:** US9
- **Input:** as Carol Reviewer (carol); path /api/v1/content/3/request-changes; body {}
- **Expected:** HTTP 422; code = "VALIDATION_ERROR"; errors.0.field = "feedback"
- **Actual:** HTTP 422 {"detail": "Validation failed.", "code": "VALIDATION_ERROR", "errors": [{"field": "feedback", "message": "Field required"}]}

### TC-164 - Creators cannot request changes (reviewer action)  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/request-changes`  |  **User story:** US9
- **Input:** as Bob Creator (bob); path /api/v1/content/3/request-changes; body {"feedback": "Make it shorter please"}
- **Expected:** HTTP 403; code = "FORBIDDEN"
- **Actual:** HTTP 403 {"detail": "This action requires one of these campaign roles: reviewer.", "code": "FORBIDDEN"}

### TC-165 - AI failure on regeneration returns 502 and leaves the piece untouched  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/request-changes`  |  **User story:** US9
- **Input:** as Carol Reviewer (carol); path /api/v1/content/3/request-changes; body {"feedback": "Make the call to action stronger."}
- **Expected:** HTTP 502; code = "GENERATION_FAILED"
- **Actual:** HTTP 502 {"detail": "The AI provider failed; no changes were saved. (simulated provider outage)", "code": "GENERATION_FAILED"}

### TC-166 - AI failure on regeneration returns 502 and leaves the piece untouched  `PASS`
- **API:** `GET /api/v1/content/{piece_id}`  |  **User story:** US9
- **Input:** as Carol Reviewer (carol); path /api/v1/content/3
- **Expected:** HTTP 200; status = "pending_review"; current_version.version_no = 1; reviews = []
- **Actual:** HTTP 200 {"id": 3, "brief_id": 1, "campaign_id": 1, "platform": "facebook", "status": "pending_review", "created_by": "402c828b-ecab-4b7d-9427-c23d735d0ed7", "created_at": "2026-11-27T18:52:25.155155", "updated_at": "2026-11-27T18:52:25.155693", "current_version": {"id": 3, "version_no": 1, "body": "Spring Compost Kit - Easy, odour-free, made from recycled material Key terms: organic, sustainable.\n\nLearn more today!", "crea ...(truncated)

### TC-167 - Feedback on an outdated version is refused  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/request-changes`  |  **User story:** US9
- **Input:** as Carol Reviewer (carol); path /api/v1/content/3/request-changes; body {"feedback": "Stronger CTA please.", "version_no": 1}
- **Expected:** HTTP 409; code = "STALE_VERSION"
- **Actual:** HTTP 409 {"detail": "You reviewed version 1, but the current version is 2.", "code": "STALE_VERSION"}

### TC-168 - Request changes, then approve the revised version  `PASS`
- **API:** `POST /api/v1/content/{piece_id}/approve`  |  **User story:** US9, US7
- **Input:** as Carol Reviewer (carol); path /api/v1/content/3/approve; body {"version_no": 2}
- **Expected:** HTTP 200; status = "approved"; current_version.version_no = 2
- **Actual:** HTTP 200 {"id": 3, "brief_id": 1, "campaign_id": 1, "platform": "facebook", "status": "approved", "created_by": "2a081266-8d67-4cb2-86f7-30877fa8a008", "created_at": "2026-11-27T18:52:25.371402", "updated_at": "2026-11-27T18:52:25.389767", "current_version": {"id": 5, "version_no": 2, "body": "Spring Compost Kit - Easy, odour-free, made from recycled material Key terms: organic, sustainable.\n\nLearn more today!\n\n[Revised a ...(truncated)
