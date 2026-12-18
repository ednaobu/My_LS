# Build & Deploy: Learning Roadmap

Learn to build a web app and deploy it, end to end, by doing every step yourself.
The finished project is the Bookmarks app: an API, a website, and a deployment on AWS.
Along the way it prepares you for the **AWS Certified Solutions Architect – Associate** exam.

**How to practise:** open this repo in GitHub Codespaces, type each command yourself,
and paste what you see when something is unclear or breaks. Break things on purpose, then fix them.

Tick a box by changing `[ ]` to `[x]`.

---

## Part 1: Build the backend

### Stage 1: Build the API ✅
- [x] Run the app: `python -m uvicorn app.main:app --reload`
- [x] Open `/docs` and try every endpoint (GET, POST, DELETE)
- [x] Learn status codes: 200, 201, 204, 404, 422, 500

### Stage 2: Test it ✅
- [x] Run the tests: `python -m pytest -v`
- [x] Break the code on purpose and watch the tests catch it
- [ ] Add `PUT /bookmarks/{id}` (update a title) yourself
- [ ] Write 2 tests for it and reach `13 passed`
- [ ] Check your test catches a bug (comment out `db.commit()`)

## Part 2: Package and run it anywhere

### Stage 3: Docker
- [ ] Write a `Dockerfile` and a `.dockerignore`
- [ ] Build an image: `docker build -t bookmarks:1.0 .`
- [ ] Run it as a container and open it in the browser
- [ ] Look inside a running container (`docker exec`), read its logs
- [ ] See your data disappear when the container is deleted (why volumes exist)

### Stage 4: Docker Compose + Postgres
- [ ] Run the app and a Postgres database together with `docker-compose.yml`
- [ ] Point the app at Postgres using the `DATABASE_URL` environment variable
- [ ] Use a volume so the data survives restarts

## Part 3: The website (frontend)

### Stage 5: Build a website for the API
- [ ] HTML: the structure of the page (a list and an "add bookmark" form)
- [ ] CSS: make it look good, and work on a phone
- [ ] JavaScript: call the API with `fetch()` to list, add and delete bookmarks
- [ ] Handle errors on the page (a bad URL, the API being down)
- [ ] Later: rebuild it with React
- [ ] Later: a bigger site for the My_LS contract app (`analyze/`, `finalize/`) Done----

## Part 4: Automate

### Stage 6: CI with GitHub Actions
- [ ] Run the tests automatically on every push
- [ ] Build the Docker image in CI, tagged with the commit
- [ ] Push the image to a registry (GitHub Container Registry, later AWS ECR)

### Stage 7: Kubernetes (local practice)
- [ ] Start a local cluster with `kind`
- [ ] Deploy with a Deployment, a Service and a health probe on `/health`
- [ ] Scale to 3 copies, delete a pod and watch it come back
- [ ] Do a rolling update, then a rollback

## Part 5: Deploy to AWS (and study for the cert)

### Stage 8: AWS
Set a **billing alert before anything else**, and tear resources down after each practice.

| Step | AWS service | Exam topic |
|---|---|---|
| [ ] Account safety: root MFA, an admin user, a billing alert | IAM, Budgets | Security, cost |
| [ ] Store the image | ECR | Containers |
| [ ] Run the API container | ECS on Fargate (or App Runner) | Compute |
| [ ] A real database with backups | RDS for PostgreSQL | Databases, resilience |
| [ ] A private network | VPC, subnets, security groups | Networking, security |
| [ ] Least-privilege permissions | IAM roles and policies | Security |
| [ ] Host the website | S3 + CloudFront | Storage, content delivery |
| [ ] Spread traffic and scale | Application Load Balancer, auto scaling | Performance, resilience |
| [ ] Keep secrets out of code | Secrets Manager / Parameter Store | Security |
| [ ] Watch it run | CloudWatch logs, metrics, alarms | Operations |
| [ ] Deploy from CI | GitHub Actions to AWS | Automation |

### Cert study, alongside stage 8
- [ ] Read the current exam guide on the AWS Certification website
- [ ] Take a full course for the exam
- [ ] For each service above, write one sentence: when would I choose it, and why not an alternative?
- [ ] Do practice exams; review every wrong answer
- [ ] Book the exam
- [ ] Life
