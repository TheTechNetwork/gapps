# Gapps

Gapps is an Security compliance platform that makes it easy to track your progress against various security frameworks.

:snowflake: View the [Gapps site](https://web-gapps.pages.dev/)  
🏠 Interested in contacting me? Please join our [discord](https://discord.gg/9unhWAqadg)

### Table of Contents
1. [Getting Started](#getting-started)
2. [FAQ](#faq)

### New Features :snowflake:
- SOC2, NIST CSF, NIST-800-53, CMMC, HIPAA, ASVS, ISO27001, CSC CIS18, PCI DSS and SSF have been added! That makes 10 total frameworks
- Multi-tenancy, OIDC (SSO)
- Collaboration with auditors
- Risk Register
- S3/GCS for file storage

### Next big features :snowflake:  
- Integrations!

#### Captures from the platform

Control Dashboard          |
:-------------------------:|
![](img/gapps_2.PNG)  |


Project Overview          |
:-------------------------:|
![](img/gapps_1.PNG)  |

Track Progress of Controls          |
:-------------------------:|
![](img/gapps_3.PNG)  |

### Getting Started

Follow the documentation [documentation](https://web-gapps.pages.dev/docs)

With Docker Compose, create a `.env` file next to `docker-compose.yml` first. The key signs the sessions and API tokens, so keep it secret.
```
echo "SECRET_KEY=$(openssl rand -hex 32)" >> .env
docker compose up -d --build
```
Open http://localhost:8000 and sign in as `admin@example.com` with the password `admin1234567`. Gapps then asks for a new password. To start with another account, set `DEFAULT_EMAIL` and `DEFAULT_PASSWORD` in `.env` before the first start.

The database and the uploaded evidence are kept in Docker volumes. Older versions of the compose file kept both inside the containers. Before you update such an installation, save them:
```
docker exec postgres pg_dump -U db1 -d db1 -Fc > gapps.dump
docker cp app:/app/app/files/evidence ./evidence
```
If the old installation used other values than `db1`, use those in the commands here. Postgres 18 can't read the data folder of an older version, so the dump is the only way to move the data. Then restore them into the new containers:
```
docker compose up -d postgres
docker exec -i postgres pg_restore -U db1 -d db1 < gapps.dump
docker compose up -d --build
docker cp ./evidence/. app:/app/app/files/evidence
```

Also when you update:
- The old default for `SECRET_KEY` was public. With a new key, everyone has to sign in again and create new API tokens.
- Postgres only accepts connections from the same machine now.
- `MIGRATE=yes` now really changes the database. It used to mark the migrations as done without running them.
- `manage.py` no longer has `import`, `runserver` and `shell`.


### FAQ

##### If you get a database connection error trying to start Gapps, you need to update (or remove) your env variables
```
[INFO] Checking if we can connect to the database server: postgresql://db1:db1@localhost/db1
[ERROR] could not connect to server: Connection refused
        Is the server running on host "localhost" (127.0.0.1) and accepting
        TCP/IP connections on port 5432?
could not connect to server: Cannot assign requested address
        Is the server running on host "localhost" (::1) and accepting
        TCP/IP connections on port 5432?
```

Can usually be fixed by unsetting two variables if running within docker. If you want to use a external database, see the next FAQ
```
unset SQLALCHEMY_DATABASE_URI
unset POSTGRES_HOST
```

##### Set env variables for the database connection

The value `db1` is the default value for the username, database and password. If you would like to change it, update `db1` with the respective values and `postgres` for the host.
```
export POSTGRES_HOST=${POSTGRES_HOST:-postgres}
export POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-db1}
export POSTGRES_USER=${POSTGRES_USER:-db1}
export POSTGRES_DB=${POSTGRES_DB:-db1}
export SQLALCHEMY_DATABASE_URI="postgresql://db1:db1@postgres/db1"
```

##### Other settings, such as mail and file storage

[config.py](config.py) lists all settings. Docker Compose only passes on the ones in `docker-compose.yml`. To use others, such as `MAIL_USERNAME` or `STORAGE_METHOD`, put them in `.env` and uncomment the two `env_file` lines of the `app` service.

Mail over STARTTLS now checks the certificate of the mail server. If yours is self-signed, set `SSL_CERT_FILE` to a file inside the container that holds its certificate.

##### Resetting the database
When starting Gapps for the first time, it will automatically create the database models. If you want to reset the data (e.g. delete all data), you can set the `RESET_DB` env variable such as `export RESET_DB=yes`.

##### Running Gapps for development
Sometimes you may want to run Gapps outside of Docker. You can do this by starting the Postgres container and then starting Gapps in the foreground.

Use Python 3.14, like the Docker image.

1. Install the packages: `pip install -r requirements.txt`
2. Start the postgres container: `docker compose up -d postgres`
3. Set the following env variables:
```
export POSTGRES_HOST=${POSTGRES_HOST:-localhost}
export POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-db1}
export POSTGRES_USER=${POSTGRES_USER:-db1}
export POSTGRES_DB=${POSTGRES_DB:-db1}
export SQLALCHEMY_DATABASE_URI="postgresql://db1:db1@localhost/db1"
```
4. Run `export FLASK_CONFIG=development;bash run.sh`
5. Gapps should be running and connected to the database. You can now make changes to the code.

##### Running the tests
The tests need an empty Postgres database, and they delete everything in it.
```
pip install -r requirements-dev.txt
export TEST_DATABASE_URI="postgresql://db1:db1@localhost/gapps_test"
pytest
```

##### Running with Docker Desktop
1. Download or clone this repository. The image is built from it, so the compose file alone is not enough
2. Open a command prompt in that folder
3. Set `SECRET_KEY` as described under Getting Started
4. Run `docker compose up --build`

##### View env variables for debugging
```
docker exec app env
```

##### Perform database migration
```
docker exec -e INIT_MIGRATE=yes -e MIGRATE=yes -e ONESHOT=yes app bash run.sh
```
**OR**
```
docker compose up -d
docker exec -it app bash
python3 manage.py db init
python3 manage.py db migrate
python3 manage.py db upgrade
exit
```

##### Creating database manually

Warning - this will delete all data in the database!  
```
docker exec -it app bash
python3 tools/check_db_connection.py
python3 tools/check_db_models.py
python3 manage.py init_db
```

##### Upgrading versions
1. Save the database and the evidence, as described under [Getting Started](#getting-started)
2. `git pull`
3. `docker compose up -d --build`
4. [Perform database migration](#perform-database-migration) if necessary

##### Loading new frameworks into Gapps

You can always create a new Framework and controls within the UI - but this would take a long time. Instead, you can load a JSON file into Gapps. 

The format consists of controls and subcontrols. The snippet below shows an example of a control having one (1) subcontrol however you can add as many as you like. It is not a requirement to have subcontrols for a control (you can have zero). However it may make sense if you want to break down a control into specific actions that are trackable. Let's take the CIS 18 framework as an example. You could place all 18 "domains" as controls and the controls within each domain would be a subcontrol within Gapps.

```
[
    {
        "name": "Limit information system access to authorized users, processes acting on behalf of authorized users or",       
        "description": "Maintain list of authorized users defining their identity and associated role and sync with sys",       
        "guidance": "List approved users, services, and devices, and have logical controls in place to prevent unauthor",
        "ref_code": "AC.L1-3.1.1",
        "system_level": false,
        "subcategory": "Identity & Access Management (IAM)",
        "category": "Access Control",
        "dti": "easy",
        "dtc": "easy",
        "meta": {},
        "subcontrols": [
            {
                "ref_code": "3.1.1.a",
                "name": "Authorized users are identified.",
                "description": "Authorized users are identified.",
                "meta": {},
                "tasks": [
                    {
                        "title": "title of the task",
                        "description": "description of the task"
                    }
                ]
            }
        ]
    }
}
```

Next, save the above JSON format into a file (such as `my_framework.json` but it must end with `.json`). The name of your framework will be taken from the filename when Gapps loads it (`my_framework` in this case). Save the file in the `app/files/base_controls/` directory. You can also change the load directory by setting the `FRAMEWORK_FOLDER` env variable. Once your new framework is saved to a file and sitting in the framework directory, you can go ahead and create a new Tenant within the UI. Gapps will load your framework automatically. If you want to add a framework to a existing Tenant, go to the "Tenants" page, edit the Tenant and click the "Reload Frameworks" button.

##### Building and pushing
```
docker build -t <registry>/gapps:<version> .
docker push <registry>/gapps:<version>
```

##### API Authentication

You can generate an API token by viewing the following route in your browsers
```
# Create token that expires in 10 minutes
<gapps-host>/api/v1/token

# Create token that expires in 30 seconds
<gapps-host>/api/v1/token?expiration=30

# Create token that never expires
<gapps-host>/api/v1/token?expiration=0
```

And here is how you use the token to authenticate (curl as an example)

```
TOKEN="TOKEN HERE"
curl <gapps-host>/api/v1/tenants -H "token: $TOKEN"
```
