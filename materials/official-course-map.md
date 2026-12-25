# learn-aws-serverless-with-phoebe - course map (source notes, never linked from a page)

Status: outline approved 2026-12-25 (TypeScript page in session 4 stays). All six sessions, lab guide and landing page built 2026-12-25, not published.
Exam: DVA-C03, in use since 2026-12-01: 65 questions, 130 min, $150, pass 720. Weights 30 / 26 / 22 / 22.
Case: Brackenhall Clinics (constructed). Clinics: Harbour Street, Mill Lane, Orchard Road, Station View. Palette clinic blue + mint.
Shape: single track. Sessions 1 to 5 are 45 min (15 / 25 / 5). Session 6 is longer, with a 60-minute live build. Then one AWS lab.

## Session 1 facts (AWS pages read 2026-12-25)
- Handler takes two arguments; with one, Lambda raises an error (python-handler).
- HTTP API payload 2.0: routeKey, rawPath, requestContext.http.method, body as string, isBase64Encoded. Reply statusCode, headers,
  body, cookies. Valid JSON without statusCode is treated as 200 (http-api-develop-integrations-lambda).
- HTTP API maximum integration timeout 30 s, not adjustable (http-api-quotas).
- Function error or badly formed reply: 502 on services-apigateway-errors; rejected invocation 500; no retry. The page does not separate
  REST and HTTP APIs, so the session says "500 or 502". Client sees "Internal Server Error" (http-api-troubleshooting-lambda).
- Timeout default 3 s, maximum 1,800 s. Memory 128 to 10,240 MB, default 128; one vCPU at 1,769 MB.
- Cold starts "typically under 1%" of invocations; init time is charged (lambda-runtime-environment).
- $0.0000166667 per GB-second, $0.20 per million requests, x86, US East (N. Virginia).
- NOT confirmed on a page: billing step of 1 ms for standard functions, and what a caller receives at a timeout. Neither is on the page.

## Session 1 canon (computed; working time constructed: 300 ms computing at one vCPU + 120 ms waiting)
Need: 128 MB 4.27 s, 1,024 MB 0.64 s, 1,769 MB and above 0.42 s. Defaults (128 MB, 3 s) stop it before it answers.
Drill: ten sample requests, answers 200 200 400x6 409 404. It checks and answers, and does not save.
Drills: edit solution.py, then run make_drills.py. drill.py is generated.

## Session 2 facts (task 1.3)
- PutItem replaces an item with the same key unless a condition stops it; failure is ConditionalCheckFailedException; conditions use
  the latest version. Query needs one partition key value. Scan reads all. Filters run after reading and do not lower the cost.
- Global secondary indexes: eventually consistent only. Default reads eventually consistent. TTL deletes within a few days.
- TransactWriteItems: up to 100 actions, all or nothing.
Canon: exercise double-books at 0, 50 and 100 ms, not at 200 ms, never with a condition. Drill reads 1 of 73 rows.

## Session 3 facts (tasks 1.1, 1.2, 4.3)
- Event source mappings: at least once, batch 10 by default, an exception fails the batch, ReportBatchItemFailures. Visibility timeout
  at least 6x the function timeout. maxReceiveCount at least 5. Maximum concurrency 2 to 1,000. FIFO window 5 minutes.
- EventBridge: 24 hours and up to 185 tries, then dropped unless there is a dead-letter queue.
- NOT confirmed: the words "at least once" for EventBridge. The page does not say it.
Canon: 600 texts; 6 workers, 3 tries, check: 1 lost, 0 double. 12 workers, 3 tries: 38 lost. Drill: 9 delivered, 6 sent, m-04 for a person.

## Session 4 facts (tasks 2.1, 2.2; 2.3 is only introduced)
- HTTP API JWT authorizer: signature, iss, aud or client_id, exp, nbf, iat, scope; RSA only. Access token 5 minutes to 1 day; sub.
- Presigned URLs: up to 7 days from code, limited by the signer's permissions and credentials. API Gateway answers CORS itself.
- NOT confirmed: status code for a refused token (the lab guide says only "refuse"), default token lifetime.
Canon: drill gives 200, 404, then eight 401.

## Session 5 facts (tasks 3.2, 3.3, 4.1, 4.2)
- SAM: validate, deploy, delete; failed changes roll back; AutoPublishAlias and DeploymentPreference with alarms. Versions never change;
  an alias shares between two at most. Logs are kept forever by default. X-Ray SDK in maintenance mode since 2026-02-25.
Canon: version 7: 52 handled, 0 failed. Version 8: 8 handled, 8 failed. Request r-034.

## Session 6 facts (task 1.1)
- Step Functions: Retry defaults 1 s, 3 tries, rate 2; Catch; task tokens in Standard only. Standard 1 year exactly once; Express
  5 minutes at least once. Saga pattern: AWS Prescriptive Guidance.
Canon: done, done, undone, needs a person (deposit still active).

## Lab
- Free plan: $100 credits, 6 months, not for anyone who has or had an account. Budgets warn, may be late, and do not stop spending.
- Template passes cfn-lint. Functions tested with moto, page tested with pretend answers. NOT deployed to a real account.
- To check on lab day: aws login with export-credentials for SAM, the refusal status, and the time to reach the dead-letter queue.

## Seams
Queues for load and the choice of database: Architect for Failure. Risky policies: AWS and AI Launchpad. No-code repeats: Automation.
Not covered: containers, Kinesis, KMS and certificates, caching services, CodePipeline, AI service security in depth.
