# Hypr platform

Hypr is a prototype runtime for generator events. A GET request to
`/v1/generators.json` returns the current events. Each POST creates four
sample events in the `generators` database.

## Test the Java 25 image

Run these commands from the repository root with a JDK (17 or 25), Docker
and Python 3.8+ installed.

```sh
./gradlew clean build
python3 tests/smoke.py
```

The smoke test builds the image from `build/libs/hypr.jar`, starts it with
an authenticated CouchDB on a private Docker network, and checks the Java
version, HTTP responses and stored records. It restarts the app to check
that the events persist. It publishes no ports and removes its containers,
database volume, network and test image on exit.

For local development, the service listens on port 8080 and uses
`COUCHDB_URL` (default `http://localhost:5984`), `COUCHDB_USER` and
`COUCHDB_PASSWORD`. Use a disposable database. The service creates the
database if needed and exposes unauthenticated test routes.
