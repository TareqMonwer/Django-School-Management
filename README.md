# Django-School-Management
A fullstack school management project in django, bootstrap-4 and javascript.

# Screenshots
![Admin dashboard](assets/screenshots/06-dashboard.png)

See [screenshots.md](screenshots.md) for more: the setup wizard, admissions, students, results, user approvals, payments, blog and notices.

# Required setup components:
- PostgreSQL Database
- Redis instance up and running

# Installation:
1. go to the project folder
2. run `pip install -r requirements.txt`
3. create `.env` under `envs` folder and give credentials following `.env.example` template
4. See additional resources section to setup/get more info.
5. run `python manage.py migrate`
6. then `python manage.py runserver`
for testing, create a superuser too.

# Celery-redis setup:
1. Celery is installed, install redis as well. <br>
2. for linux users: 
- run redis server with `redis-server` command.
3. for windows users:
- Download redis (https://github.com/microsoftarchive/redis/releases/tag/win-3.0.504)
- Run redis-server.exe and redis-cli.exe.

And finally, while django server is running, run this command on another terminal <br>
`celery -A config worker -l INFO`

# Additional Resources:
+ Create braintree sandbox account from: https://sandbox.braintreegateway.com/login

# Load demo data
To try the project with realistic data, load the demo school used in the [screenshots](screenshots.md). Run this on a fresh database, after `python manage.py migrate`:

```
python manage.py load_demo_data
```

This loads **Greenfield Model School**, a fictional school with:
- 3 groups (Science, Business Studies, Humanities), classes 6–10 and SSC subjects
- 12 teachers, 72 applicants and 36 enrolled students with final exam results
- 8 notices, 6 blog articles and 24 online payments
- 11 user accounts with different roles, 5 of them waiting for approval

Sign in at `/accounts/login/` with any of these accounts. They all use the password `demo@123`:

| Email | Role |
|---|---|
| `demosuperuser@example.com` | Admin (superuser) |
| `nasrin.akter@example.com` | Academic officer |
| `kamrul.islam@example.com` | Teacher |
| `editor.tanvir@example.com` | Editor |
| `rafi.hossain@example.com` | Student |

Notes:
- The command stops if the database already has an institute, so it won't overwrite your data. Use `--force` to load it anyway; rows with the same IDs will be replaced.
- It copies the demo images to `media/demo/` and then loads `django_school_management/institute/fixtures/demo_school.json`.
- These are public demo passwords. Don't load this data on a site that's reachable from the internet.

# Usage/testing
Use provided [fixtures](https://docs.djangoproject.com/en/3.1/howto/initial-data/) for each applications. <br>
*Provided Fixtures:*
- teachers/teacher_fixtures.json
*How to load fixtures?* <br>
*For example, you want to load `teachers/teacher_fixtures.json` <br>
you have to simply run this management command on your terminal:*
`python manage.py loaddata teachers/teacher_fixtures.json`
<br>
this command will load initial data for teachers app.
Follow the same pattern to install initial data for other applications.

### Fixture Load Order:
+ `python manage.py loaddata teachers/teacher_fixtures.json`
+ `python manage.py loaddata academics/academic_fixtures.json`
+ `python manage.py loaddata students\fixtures\offline_applications.json`
+ `python manage.py loaddata students\fixtures\online_admitted.json`
+ `python manage.py loaddata students\fixtures\online_paid.json`
+ `python manage.py loaddata students\fixtures\online_rejected.json`
+ `python manage.py loaddata students\fixtures\online_unpaid.json`


* APPLY CARD INFO AT `admission` link
`card number: 5555555555554444`
`expiracy: any valid future date` 

# Working Components:
* Create application for admission manually (it will save candidate as offline admission candidate)
* Online application for admission (payment and admission process handled automatically)
* Handle payment, admission, rejection, update candidate's status after communication
* Assign student to an academic batch, class
* Manage counseling (admission) dashboard with data visualization (download/view pdf reports)
* CRUD departments, subjects, teachers, academic session, semester; import subjects from csv file
* Teacher list view, students list view, designation CRUD
* Create users, users list, view user groups and permissions


<br>

# Performance test stack (Grafana + Prometheus + Locust)

This folder contains config for the **self-contained perf stack** in `docker-compose.perf-test.yml`.

## What runs

- **Locust** – load test (autostart, 200 users, 10 min); web UI on port 8089.
- **locust-exporter** – scrapes Locust stats and exposes Prometheus metrics on 9646.
- **Prometheus** – scrapes the exporter (and optionally Django `/metrics`) on 9091.
- **Grafana** – pre-provisioned with Prometheus and the Locust dashboard on **3010**.

## How to run

From the project root:

```bash
docker compose -f docker-compose.perf-test.yml up --build
```

- **Grafana**: http://localhost:3010 (admin / admin)
- **Locust UI**: http://localhost:8089 (optional; test auto-starts)
- **Prometheus**: http://localhost:9091

In Grafana, open **Performance → Locust** to view the load test (status, users, RPS, response times, failures, etc.).


# Contact me:
- [Facebook](https://www.facebook.com/tareqmonwer1/)
- [Linkedin](linkedin.com/in/tareqmonwer)
- [Twitter](https://twitter.com/TareqMonwerDPI)
- [Github](https://github.com/TareqMonwer)
- [Website](https://www.tareqmonwer.com)