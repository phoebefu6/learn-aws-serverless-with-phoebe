<!-- learn-with-phoebe hub banner -->
> ### 📚 Part of [**Learn with Phoebe**](https://phoebefu6.github.io/learn-with-phoebe/)
> The shelf of 257 free, hands-on courses on AI, data, and the craft around them. **[Browse every course ↗](https://phoebefu6.github.io/learn-with-phoebe/)**
<!-- /learn-with-phoebe hub banner -->

# Learn Serverless and Event-Driven Apps with Phoebe

Six sessions and one AWS lab. You build an online booking app from small functions, a table and queues, with a timed
Python drill in each session. Helps you prepare for AWS Developer - Associate (DVA-C03). By Phoebe Fu.

- `index.html` - landing page and knowledge map
- `courses/01..06` - the sessions; session 6 ends in a 60-minute live build
- `courses/aws-lab.html` - the lab guide
- `starter/session-01..06` - the drills: `drill.py` to fill in, `test_drill.py`, `solution.py` and data. Standard library only
- `starter/session-04/book.ts` - a small TypeScript build, tested with Node 22.6 or later
- `lab/` - the booking app for AWS: a SAM template, two functions and a page

Run a drill: `cd starter/session-01 && python3 -m unittest -v`. Run the tests against the worked answer:
`DRILL=solution python3 -m unittest -v`.

If you change `lab/web/app.ts`, compile it again: `npx -p typescript tsc -p lab/web`.

Brackenhall Clinics and all its data are constructed for teaching. AWS facts were read on AWS's own pages in December
2026 and change often. The lab creates resources in your AWS account: read `lab/template.yaml` first, and remove them
when you finish. This is not an AWS product.
